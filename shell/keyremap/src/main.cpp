// SPDX-License-Identifier: GPL-3.0-or-later
// skeuopear-keys: the device layer. Grabs every matching keyboard (libevdev_grab), runs its key events through
// skk::Engine (src/rules.h, pure logic) and writes the result to ONE uinput clone. The focused app comes from a KWin
// script (data/focus.js) that calls our D-Bus method org.skeuopear.Keys.setFocus on every window activation.
// The switch is `enabled` in skeuopear/keys.conf (read live). Keystrokes are never logged.
#include "rules.h"

#include <QCommandLineParser>
#include <QCoreApplication>
#include <QDBusConnection>
#include <QDBusMessage>
#include <QDBusServiceWatcher>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QFileSystemWatcher>
#include <QObject>
#include <QRegularExpression>
#include <QSaveFile>
#include <QSettings>
#include <QSocketNotifier>
#include <QStandardPaths>
#include <QTimer>

#include <libevdev/libevdev-uinput.h>
#include <libevdev/libevdev.h>

#include <cerrno>
#include <csignal>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <linux/input.h>
#include <map>
#include <optional>
#include <set>
#include <sys/signalfd.h>
#include <unistd.h>

namespace {

const QString kService = QStringLiteral("org.skeuopear.Keys");
const QString kObjectPath = QStringLiteral("/Keys");
const QString kScriptName = QStringLiteral("skeuopear-keys-focus");
const QString kConfigRel = QStringLiteral("skeuopear/keys.conf");
constexpr const char* kVirtualName = "skeuopear-keys virtual keyboard";

bool debug()
{
    static const bool on = qEnvironmentVariableIsSet("SKEUOPEAR_KEYS_DEBUG");
    return on;
}

// rules.json / focus.js: $SKEUOPEAR_KEYS_DATA, then /usr/share/skeuopear/keys (XDG data dirs), then the source tree.
QString dataFile(const QString& name)
{
    if (const QString env = qEnvironmentVariable("SKEUOPEAR_KEYS_DATA"); !env.isEmpty()) return env + u'/' + name;
    if (const QString p = QStandardPaths::locate(QStandardPaths::GenericDataLocation, "skeuopear/keys/" + name);
        !p.isEmpty())
        return p;
    return QStringLiteral(SKK_SOURCE_DATA "/") + name;
}

struct Config {
    bool enabled = true;
    QString devices;  // regex on the device name; empty = every keyboard
    QString rules;    // rules.json path; empty = the shipped one
};

// THE switch ("Mac keys" in Mac Features, KEYS1): skeuopearrc [Keys] MacKeys, user file first, then /etc/xdg. The style
// does not read it: it follows the label file we write only while remapping, so menus never promise a ⌘ that does nothing.
const QString kSwitchRel = QStringLiteral("skeuopearrc");
std::optional<bool> macKeysSwitch()
{
    for (const QString& path : QStandardPaths::locateAll(QStandardPaths::GenericConfigLocation, kSwitchRel)) {
        QSettings s(path, QSettings::IniFormat);
        const QVariant v = s.value(QStringLiteral("Keys/MacKeys"));
        if (v.isValid()) return v.toString().trimmed().compare(u"false", Qt::CaseInsensitive) != 0
                                && v.toString().trimmed() != u"0";
    }
    return std::nullopt;
}

// ~/.config/skeuopear/keys.conf wins over /etc/xdg/skeuopear/keys.conf. A fresh QSettings each time = read live.
// Its `enabled` is the old switch: honoured only while skeuopearrc has no [Keys] MacKeys.
Config readConfig()
{
    Config c;
    const std::optional<bool> sw = macKeysSwitch();
    const QString path = QStandardPaths::locate(QStandardPaths::GenericConfigLocation, kConfigRel);
    if (path.isEmpty()) {
        c.enabled = sw.value_or(true);
        return c;
    }
    QSettings s(path, QSettings::IniFormat);
    c.enabled = sw ? *sw : s.value(QStringLiteral("enabled"), true).toBool();
    const QVariant dev = s.value(QStringLiteral("devices"));  // unquoted commas make QSettings return a list
    c.devices = dev.typeId() == QMetaType::QStringList ? dev.toStringList().join(u',') : dev.toString();
    c.rules = s.value(QStringLiteral("rules")).toString();
    return c;
}

bool isKeyboard(const libevdev* d)
{
    // Pure keyboards only: a combined keyboard+touchpad/mouse node would lose its pointer events under our grab.
    return libevdev_has_event_type(d, EV_KEY) && libevdev_has_event_code(d, EV_KEY, KEY_A)
        && !libevdev_has_event_type(d, EV_REL) && !libevdev_has_event_type(d, EV_ABS);
}

bool anyKeyDown(const libevdev* d)
{
    for (unsigned c = 0; c <= KEY_MAX; ++c)
        if (libevdev_has_event_code(d, EV_KEY, c) && libevdev_get_event_value(d, EV_KEY, c)) return true;
    return false;
}

QDBusMessage callKWin(const QString& path, const QString& iface, const QString& method, const QVariantList& args = {})
{
    QDBusMessage m = QDBusMessage::createMethodCall(QStringLiteral("org.kde.KWin"), path, iface, method);
    m.setArguments(args);
    return QDBusConnection::sessionBus().call(m, QDBus::Block, 3000);
}

struct Device {
    QString name;
    int fd = -1;
    libevdev* dev = nullptr;
    QSocketNotifier* notifier = nullptr;
};

}  // namespace

// Outside the anonymous namespace so moc's generated code (main.moc) can name it.
class Daemon : public QObject {
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.skeuopear.Keys")

public:
    Daemon()
        : kwinWatcher_(QStringLiteral("org.kde.KWin"), QDBusConnection::sessionBus(),
                       QDBusServiceWatcher::WatchForRegistration)
    {
        scanTimer_.setSingleShot(true);
        scanTimer_.setInterval(300);  // let udev finish permissions on a new node
        connect(&scanTimer_, &QTimer::timeout, this, &Daemon::scan);
        connect(&inputWatcher_, &QFileSystemWatcher::directoryChanged, this, [this] { scanTimer_.start(); });
        connect(&configWatcher_, &QFileSystemWatcher::fileChanged, this, &Daemon::configTouched);
        connect(&configWatcher_, &QFileSystemWatcher::directoryChanged, this, &Daemon::configTouched);
        connect(&kwinWatcher_, &QDBusServiceWatcher::serviceRegistered, this, &Daemon::loadKWinScript);
    }
    ~Daemon() override { stop(); }

    bool start()
    {
        QDBusConnection bus = QDBusConnection::sessionBus();
        if (!bus.isConnected()) {
            qCritical("no session bus");
            return false;
        }
        if (!bus.registerService(kService)) {
            qCritical("%s is taken: is skeuopear-keys already running?", qPrintable(kService));
            return false;
        }
        bus.registerObject(kObjectPath, this, QDBusConnection::ExportScriptableSlots);
        if (!createUinput()) return false;
        reload();
        inputWatcher_.addPath(QStringLiteral("/dev/input"));
        scan();
        loadKWinScript();
        return true;
    }

    void stop()
    {
        if (stopped_) return;
        stopped_ = true;
        closeAll();
        QFile::remove(labelsPath());
        unloadKWinScript();
        delete ledNotifier_;
        ledNotifier_ = nullptr;
        if (uinput_) libevdev_uinput_destroy(uinput_);
        uinput_ = nullptr;
    }

public Q_SLOTS:
    // Called by data/focus.js inside KWin. "" = no window / no desktop file: default rules.
    Q_SCRIPTABLE void setFocus(const QString& appId)
    {
        engine_.setFocus(appId.toStdString());
        if (debug()) qInfo("focus: %s", engine_.focus().c_str());
    }

    // Re-read keys.conf and the rules file (also on SIGHUP and whenever either file changes).
    Q_SCRIPTABLE void reload()
    {
        const Config next = readConfig();
        const bool devicesChanged = next.devices != config_.devices;
        config_ = next;
        loadRules();
        emitEvents(engine_.setEnabled(config_.enabled && rulesOk_));
        if (devicesChanged && !devices_.empty()) {
            closeAll();
            rejected_.clear();
            scan();
        }
        watchConfig();
        publishLabels();
    }

    Q_SCRIPTABLE bool isEnabled() const { return engine_.enabled(); }
    Q_SCRIPTABLE QString focus() const { return QString::fromStdString(engine_.focus()); }
    Q_SCRIPTABLE QStringList devices() const
    {
        QStringList l;
        for (const auto& [node, d] : devices_) l << node + QStringLiteral(" ") + d.name;
        return l;
    }

private:
    // $XDG_RUNTIME_DIR/skeuopear-keys/labels exists only while ⌘ is really remapped (switch on, rules loaded, at least one
    // keyboard grabbed). The widget style draws ⌘ ⌥ ⌃ ⇧ only then, per app (labels v1, rules.h). P = our pid, so a
    // file left by a crash is ignored once we are gone (ExecStopPost also removes it).
    static QString labelsPath()
    {
        return QStandardPaths::writableLocation(QStandardPaths::RuntimeLocation) + QStringLiteral("/skeuopear-keys/labels");
    }

    void publishLabels()
    {
        if (stopped_) return;
        const QString path = labelsPath();
        if (!(engine_.enabled() && rulesOk_ && !devices_.empty())) {
            if (QFile::exists(path)) QFile::remove(path);
            labelsText_.clear();
            return;
        }
        const QByteArray text = QByteArray::fromStdString(labels_) + "P\t" + QByteArray::number(qint64(::getpid())) + '\n';
        if (text == labelsText_ && QFile::exists(path)) return;
        QDir().mkpath(QFileInfo(path).path());
        QSaveFile f(path);
        if (f.open(QIODevice::WriteOnly) && f.write(text) == text.size() && f.commit()) labelsText_ = text;
        else qWarning("cannot write %s", qPrintable(path));
    }

    void configTouched()
    {
        // Editors replace files (watch is lost) and write in steps: settle, then reload and re-watch.
        QTimer::singleShot(150, this, &Daemon::reload);
    }

    void watchConfig()
    {
        const QString userDir =
            QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + QStringLiteral("/skeuopear");
        QDir().mkpath(userDir);
        QStringList want{userDir};
        want += QStandardPaths::locateAll(QStandardPaths::GenericConfigLocation, kConfigRel);
        // The switch file: watched itself (KConfig replaces it: the watch is re-added on each reload); while the user has
        // none yet, ~/.config is watched instead so the first save of a Mac Features switch is seen too.
        const QString userRc =
            QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + u'/' + kSwitchRel;
        want += QStandardPaths::locateAll(QStandardPaths::GenericConfigLocation, kSwitchRel);
        const QString configHome = QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation);
        if (!QFileInfo::exists(userRc)) want << configHome;
        else if (configWatcher_.directories().contains(configHome)) configWatcher_.removePath(configHome);
        if (!rulesPath_.isEmpty()) want << rulesPath_;
        for (const QString& p : want)
            if (QFileInfo::exists(p) && !configWatcher_.files().contains(p) && !configWatcher_.directories().contains(p))
                configWatcher_.addPath(p);
    }

    void loadRules()
    {
        const QString path = config_.rules.isEmpty() ? dataFile(QStringLiteral("rules.json")) : config_.rules;
        QFile f(path);
        std::string err = "cannot read the file";
        std::optional<skk::RuleSet> rs;
        if (f.open(QIODevice::ReadOnly)) rs = skk::parseRules(f.readAll(), &err);
        if (!rs) {
            // A broken rules file must never turn ⌘C into a Ctrl+C interrupt in a terminal: keep the last good rules,
            // or pass every key through if there are none.
            qWarning("rules %s: %s; %s", qPrintable(path), err.c_str(),
                     rulesOk_ ? "keeping the previous rules" : "passing every key through");
            return;
        }
        labels_ = skk::labelRules(*rs);
        engine_.setRules(std::move(*rs));
        rulesOk_ = true;
        rulesPath_ = path;
    }

    bool createUinput()
    {
        libevdev* t = libevdev_new();
        libevdev_set_name(t, kVirtualName);
        libevdev_set_id_bustype(t, BUS_VIRTUAL);
        libevdev_enable_event_type(t, EV_KEY);
        // Keyboard keys only. No BTN_* codes (0x100-0x15f, 0x220-0x22f, 0x2c0+): libinput would also treat the clone
        // as a pointer or joystick.
        auto enable = [t](unsigned from, unsigned to) {
            for (unsigned c = from; c <= to; ++c) libevdev_enable_event_code(t, EV_KEY, c, nullptr);
        };
        enable(KEY_ESC, 0xff);
        enable(KEY_OK, KEY_LIGHTS_TOGGLE);
        enable(KEY_ALS_TOGGLE, BTN_TRIGGER_HAPPY - 1);
        // Caps/Num/Scroll Lock LEDs: the compositor sets them on the clone; readLeds() mirrors them to the keyboards.
        libevdev_enable_event_type(t, EV_LED);
        for (unsigned led : {LED_NUML, LED_CAPSL, LED_SCROLLL}) libevdev_enable_event_code(t, EV_LED, led, nullptr);
        const int rc = libevdev_uinput_create_from_device(t, LIBEVDEV_UINPUT_OPEN_MANAGED, &uinput_);
        libevdev_free(t);
        if (rc < 0) {
            uinput_ = nullptr;
            qCritical("cannot create the virtual keyboard (/dev/uinput: %s); see data/70-skeuopear-keys.rules",
                      strerror(-rc));
            return false;
        }
        const int fd = libevdev_uinput_get_fd(uinput_);
        fcntl(fd, F_SETFL, fcntl(fd, F_GETFL) | O_NONBLOCK);
        ledNotifier_ = new QSocketNotifier(fd, QSocketNotifier::Read, this);
        connect(ledNotifier_, &QSocketNotifier::activated, this, &Daemon::readLeds);
        return true;
    }

    void readLeds()
    {
        input_event ev;
        while (::read(libevdev_uinput_get_fd(uinput_), &ev, sizeof ev) == ssize_t(sizeof ev)) {
            if (ev.type != EV_LED) continue;
            for (auto& [node, d] : devices_) {
                if (!libevdev_has_event_code(d.dev, EV_LED, ev.code)) continue;
                input_event out[2] = {};
                out[0].type = EV_LED;
                out[0].code = ev.code;
                out[0].value = ev.value;
                out[1].type = EV_SYN;
                out[1].code = SYN_REPORT;
                if (::write(d.fd, out, sizeof out) < 0 && debug()) qInfo("LED to %s failed", qPrintable(node));
            }
        }
    }

    void scan()
    {
        const QDir dir(QStringLiteral("/dev/input"));
        std::set<QString> present;
        for (const QString& entry : dir.entryList({QStringLiteral("event*")}, QDir::System)) {
            const QString node = dir.filePath(entry);
            present.insert(node);
            if (!devices_.count(node) && !rejected_.count(node)) tryOpen(node);
        }
        std::erase_if(rejected_, [&](const QString& n) { return !present.count(n); });  // node numbers are reused
    }

    void tryOpen(const QString& node)
    {
        const int fd = ::open(QFile::encodeName(node).constData(), O_RDWR | O_NONBLOCK | O_CLOEXEC);
        if (fd < 0) {
            if ((errno == EACCES || errno == EPERM) && !warnedAccess_) {
                warnedAccess_ = true;
                qWarning("no access to %s: the user must be in group 'input' (see DESIGN.md)", qPrintable(node));
            }
            return;  // retried on the next scan (udev may not have set the permissions yet)
        }
        libevdev* dev = nullptr;
        if (libevdev_new_from_fd(fd, &dev) < 0) {
            ::close(fd);
            rejected_.insert(node);
            return;
        }
        const QString name = QString::fromUtf8(libevdev_get_name(dev));
        bool wanted = isKeyboard(dev) && name != QLatin1String(kVirtualName);
        if (wanted && !config_.devices.isEmpty()) wanted = QRegularExpression(config_.devices).match(name).hasMatch();
        if (!wanted) {
            libevdev_free(dev);
            ::close(fd);
            rejected_.insert(node);
            return;
        }
        if (anyKeyDown(dev)) {
            // Grabbing now would steal the release of a held key (e.g. the Return that started us) and leave it stuck
            // down in the compositor: wait until every key on this keyboard is up.
            libevdev_free(dev);
            ::close(fd);
            QTimer::singleShot(100, this, &Daemon::scan);
            return;
        }
        if (libevdev_grab(dev, LIBEVDEV_GRAB) < 0) {
            qWarning("cannot grab %s (%s): another program holds it", qPrintable(node), qPrintable(name));
            libevdev_free(dev);
            ::close(fd);
            rejected_.insert(node);
            return;
        }
        Device d{name, fd, dev, new QSocketNotifier(fd, QSocketNotifier::Read, this)};
        connect(d.notifier, &QSocketNotifier::activated, this, [this, node] { readDevice(node); });
        devices_.emplace(node, d);
        qInfo("grabbed %s (%s)", qPrintable(node), qPrintable(name));
        publishLabels();
    }

    void readDevice(const QString& node)
    {
        const auto it = devices_.find(node);
        if (it == devices_.end()) return;
        libevdev* dev = it->second.dev;
        unsigned flags = LIBEVDEV_READ_FLAG_NORMAL;
        input_event ev;
        for (;;) {
            const int rc = libevdev_next_event(dev, flags, &ev);
            if (rc == LIBEVDEV_READ_STATUS_SUCCESS || rc == LIBEVDEV_READ_STATUS_SYNC) {
                // SYNC: the kernel buffer overflowed; libevdev replays the state difference (first event: SYN_DROPPED).
                if (rc == LIBEVDEV_READ_STATUS_SYNC) flags = LIBEVDEV_READ_FLAG_SYNC;
                if (ev.type == EV_KEY) emitEvents(engine_.feed(ev.code, ev.value));
                continue;
            }
            if (rc == -EAGAIN) {
                if (flags == LIBEVDEV_READ_FLAG_SYNC) {
                    flags = LIBEVDEV_READ_FLAG_NORMAL;
                    continue;
                }
                return;
            }
            qInfo("%s went away", qPrintable(node));
            closeDevice(QString(node));
            emitEvents(engine_.releaseAll());  // nothing may stay pressed from an unplugged keyboard
            return;
        }
    }

    void closeDevice(const QString& node)
    {
        const auto it = devices_.find(node);
        if (it == devices_.end()) return;
        Device& d = it->second;
        d.notifier->setEnabled(false);
        d.notifier->deleteLater();
        libevdev_grab(d.dev, LIBEVDEV_UNGRAB);
        libevdev_free(d.dev);
        ::close(d.fd);
        devices_.erase(it);
        publishLabels();
    }

    void closeAll()
    {
        emitEvents(engine_.releaseAll());
        while (!devices_.empty()) closeDevice(QString(devices_.begin()->first));
    }

    void emitEvents(const skk::Events& events)
    {
        if (!uinput_) return;
        for (const skk::KeyEvent& e : events) {
            libevdev_uinput_write_event(uinput_, EV_KEY, e.code, e.value);
            libevdev_uinput_write_event(uinput_, EV_SYN, SYN_REPORT, 0);  // one frame per key keeps the order explicit
        }
    }

    void loadKWinScript()
    {
        const QString path = dataFile(QStringLiteral("focus.js"));
        const QString scripting = QStringLiteral("org.kde.kwin.Scripting");
        callKWin(QStringLiteral("/Scripting"), scripting, QStringLiteral("unloadScript"), {kScriptName});
        const QDBusMessage reply =
            callKWin(QStringLiteral("/Scripting"), scripting, QStringLiteral("loadScript"), {path, kScriptName});
        const int id = reply.type() == QDBusMessage::ReplyMessage && !reply.arguments().isEmpty()
            ? reply.arguments().constFirst().toInt()
            : -1;
        if (id < 0) {
            qWarning("KWin did not load %s (%s): focus stays unknown, default rules apply everywhere",
                     qPrintable(path), qPrintable(reply.errorMessage()));
            return;
        }
        callKWin(QStringLiteral("/Scripting/Script%1").arg(id), QStringLiteral("org.kde.kwin.Script"),
                 QStringLiteral("run"));
    }

    void unloadKWinScript()
    {
        if (!QDBusConnection::sessionBus().isConnected()) return;
        callKWin(QStringLiteral("/Scripting"), QStringLiteral("org.kde.kwin.Scripting"), QStringLiteral("unloadScript"),
                 {kScriptName});
    }

    skk::Engine engine_;
    Config config_;
    bool rulesOk_ = false;
    bool stopped_ = false;
    std::string labels_;     // labelRules() of the loaded rule set
    QByteArray labelsText_;  // what the label file holds now ("" = none)
    bool warnedAccess_ = false;
    QString rulesPath_;
    libevdev_uinput* uinput_ = nullptr;
    QSocketNotifier* ledNotifier_ = nullptr;
    std::map<QString, Device> devices_;
    std::set<QString> rejected_;
    QFileSystemWatcher inputWatcher_;
    QFileSystemWatcher configWatcher_;
    QDBusServiceWatcher kwinWatcher_;
    QTimer scanTimer_;
};

namespace {

// --list-devices: what would be grabbed, without grabbing (opens the nodes read-only).
int listDevices()
{
    const Config c = readConfig();
    const QDir dir(QStringLiteral("/dev/input"));
    for (const QString& entry : dir.entryList({QStringLiteral("event*")}, QDir::System)) {
        const QString node = dir.filePath(entry);
        const int fd = ::open(QFile::encodeName(node).constData(), O_RDONLY | O_NONBLOCK | O_CLOEXEC);
        if (fd < 0) {
            std::printf("%-22s (no access: %s)\n", qPrintable(node), strerror(errno));
            continue;
        }
        libevdev* dev = nullptr;
        if (libevdev_new_from_fd(fd, &dev) == 0) {
            const QString name = QString::fromUtf8(libevdev_get_name(dev));
            bool grab = isKeyboard(dev) && name != QLatin1String(kVirtualName);
            if (grab && !c.devices.isEmpty()) grab = QRegularExpression(c.devices).match(name).hasMatch();
            std::printf("%-22s %-5s %s\n", qPrintable(node), grab ? "GRAB" : "-", qPrintable(name));
            libevdev_free(dev);
        }
        ::close(fd);
    }
    return 0;
}

}  // namespace

int main(int argc, char** argv)
{
    // Block the stop signals before Qt starts its threads; they are read through a signalfd in the event loop so the
    // daemon can release every key and ungrab before it exits.
    sigset_t mask;
    sigemptyset(&mask);
    sigaddset(&mask, SIGINT);
    sigaddset(&mask, SIGTERM);
    sigaddset(&mask, SIGHUP);
    pthread_sigmask(SIG_BLOCK, &mask, nullptr);

    QCoreApplication app(argc, argv);
    QCoreApplication::setApplicationName(QStringLiteral("skeuopear-keys"));
    QCoreApplication::setApplicationVersion(QStringLiteral(SKK_VERSION));

    QCommandLineParser parser;
    parser.setApplicationDescription(QStringLiteral("Mac-style ⌘ shortcuts on Plasma: context-aware key remapper"));
    parser.addHelpOption();
    parser.addVersionOption();
    const QCommandLineOption list(QStringLiteral("list-devices"), QStringLiteral("Show which keyboards would be grabbed."));
    parser.addOption(list);
    parser.process(app);
    if (parser.isSet(list)) return listDevices();

    Daemon daemon;
    const int sfd = signalfd(-1, &mask, SFD_NONBLOCK | SFD_CLOEXEC);
    QSocketNotifier stopSignals(sfd, QSocketNotifier::Read);
    QObject::connect(&stopSignals, &QSocketNotifier::activated, &app, [&] {
        signalfd_siginfo si;
        while (::read(sfd, &si, sizeof si) == ssize_t(sizeof si)) {
            if (si.ssi_signo == SIGHUP) {
                daemon.reload();
            } else {
                daemon.stop();
                QCoreApplication::quit();
            }
        }
    });

    if (!daemon.start()) {
        daemon.stop();
        return 1;
    }
    const int rc = app.exec();
    daemon.stop();
    return rc;
}

#include "main.moc"
