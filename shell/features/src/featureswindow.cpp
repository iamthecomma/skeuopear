#include "featureswindow.h"

#include <KConfigGroup>
#include <KConfigWatcher>
#include <QApplication>
#include <QButtonGroup>
#include <QComboBox>
#include <QFile>
#include <QFileInfo>
#include <QFileSystemWatcher>
#include <QFrame>
#include <QGridLayout>
#include <QHBoxLayout>
#include <QLabel>
#include <QListWidget>
#include <QMessageBox>
#include <QPainter>
#include <QPushButton>
#include <QRadioButton>
#include <QSlider>
#include <QStackedWidget>
#include <QStandardPaths>
#include <QTimer>
#include <QVBoxLayout>
#include <QVariantAnimation>

#include <cstdio>

// ---- Switch ------------------------------------------------------------------------------------------------------
Switch::Switch(QWidget *parent)
    : QAbstractButton(parent)
{
    setCheckable(true);
    setCursor(Qt::PointingHandCursor);
    setFocusPolicy(Qt::StrongFocus);
    // the knob slides (120 ms); painted from this value, 0 = off, 1 = on
    auto *anim = new QVariantAnimation(this);
    anim->setDuration(120);
    anim->setEasingCurve(QEasingCurve::OutCubic);
    setProperty("knob", 0.0);
    connect(anim, &QVariantAnimation::valueChanged, this, [this](const QVariant &v) {
        setProperty("knob", v);
        update();
    });
    connect(this, &QAbstractButton::toggled, this, [this, anim](bool on) {
        anim->stop();
        if (!isVisible() || signalsBlocked()) {
            setProperty("knob", on ? 1.0 : 0.0);
            update();
            return;
        }
        anim->setStartValue(property("knob"));
        anim->setEndValue(on ? 1.0 : 0.0);
        anim->start();
    });
}

QSize Switch::sizeHint() const
{
    return {42, 24};
}

void Switch::paintEvent(QPaintEvent *)
{
    // toggled() is not sent while signals are blocked (reload): follow the state here too
    qreal k = property("knob").toReal();
    if (signalsBlocked() || !qFuzzyCompare(k, isChecked() ? 1.0 : 0.0)) {
        bool animating = findChild<QVariantAnimation *>()->state() == QAbstractAnimation::Running;
        if (!animating) k = isChecked() ? 1.0 : 0.0;
    }
    QPainter p(this);
    p.setRenderHint(QPainter::Antialiasing);
    const QRectF track = QRectF(0, 0, 42, 24).translated((width() - 42) / 2.0, (height() - 24) / 2.0).adjusted(1, 1, -1, -1);
    const QPalette &pal = palette();
    // the accent stays on when the window is inactive (as on the Mac; an inactive Highlight is grey here)
    QColor off = pal.color(QPalette::Active, QPalette::Window).darker(170);
    QColor on = pal.color(QPalette::Active, QPalette::Highlight);
    QColor fill = QColor::fromRgbF(off.redF() + (on.redF() - off.redF()) * k, off.greenF() + (on.greenF() - off.greenF()) * k,
                                   off.blueF() + (on.blueF() - off.blueF()) * k);
    if (!isEnabled()) fill.setAlphaF(0.45);
    p.setPen(QPen(QColor(0, 0, 0, 90), 1));
    p.setBrush(fill);
    p.drawRoundedRect(track, track.height() / 2, track.height() / 2);
    const qreal d = track.height() - 4;
    const QRectF knob(track.left() + 2 + (track.width() - 4 - d) * k, track.top() + 2, d, d);
    p.setPen(Qt::NoPen);
    p.setBrush(QColor(0, 0, 0, 60));
    p.drawEllipse(knob.translated(0, 1));
    QLinearGradient g(knob.topLeft(), knob.bottomLeft());
    g.setColorAt(0, QColor(isEnabled() ? 0xfafafa : 0x9a9a9a));
    g.setColorAt(1, QColor(isEnabled() ? 0xdedede : 0x8a8a8a));
    p.setBrush(g);
    p.drawEllipse(knob);
    if (hasFocus()) {
        p.setPen(QPen(pal.color(QPalette::Highlight).lighter(130), 2));
        p.setBrush(Qt::NoBrush);
        p.drawRoundedRect(track.adjusted(-1, -1, 1, 1), track.height() / 2 + 1, track.height() / 2 + 1);
    }
}

// ---- helpers ------------------------------------------------------------------------------------------------------
static QLabel *note(const QString &text, QWidget *parent = nullptr)
{
    auto *l = new QLabel(text, parent);
    l->setWordWrap(true);
    l->setForegroundRole(QPalette::PlaceholderText);
    return l;
}

static QLabel *heading(const QString &text, qreal scale, QWidget *parent = nullptr)
{
    auto *l = new QLabel(text, parent);
    QFont f = l->font();
    f.setBold(true);
    if (f.pointSizeF() > 0) f.setPointSizeF(f.pointSizeF() * scale);
    l->setFont(f);
    return l;
}

// ---- the window ---------------------------------------------------------------------------------------------------
FeaturesWindow::FeaturesWindow(QWidget *parent)
    : QWidget(parent)
    , m_rc(KSharedConfig::openConfig(QStringLiteral("skeuopearrc"), KConfig::NoGlobals))
{
    setWindowTitle(tr("Mac Features"));
    auto *outer = new QHBoxLayout(this);
    outer->setContentsMargins(0, 0, 0, 0);
    outer->setSpacing(0);

    auto *left = new QWidget(this);
    left->setFixedWidth(210);
    auto *lv = new QVBoxLayout(left);
    lv->setContentsMargins(12, 12, 12, 14);
    m_list = new QListWidget(left);
    m_list->setFrameShape(QFrame::NoFrame);
    m_list->setHorizontalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
    m_list->setAutoFillBackground(false);
    m_list->viewport()->setAutoFillBackground(false);
    QFont lf = m_list->font();
    if (lf.pointSizeF() > 0) lf.setPointSizeF(lf.pointSizeF() * 1.1);
    m_list->setFont(lf);
    m_list->setSpacing(2);
    lv->addWidget(m_list, 1);
    // a link, as in layout C (a flat button keeps the style's text colour)
    auto *defaults = new QLabel(QStringLiteral("<a href=\"defaults\" style=\"text-decoration:none\">%1</a>").arg(tr("Back to Defaults")), left);
    defaults->setObjectName(QStringLiteral("defaults"));
    defaults->setTextFormat(Qt::RichText);
    defaults->setTextInteractionFlags(Qt::LinksAccessibleByMouse | Qt::LinksAccessibleByKeyboard);
    defaults->setContentsMargins(8, 0, 0, 0);
    connect(defaults, &QLabel::linkActivated, this, &FeaturesWindow::backToDefaults);
    lv->addWidget(defaults, 0, Qt::AlignLeft);
    outer->addWidget(left);

    auto *line = new QFrame(this);
    line->setFrameShape(QFrame::VLine);
    line->setFrameShadow(QFrame::Sunken);
    outer->addWidget(line);

    m_pages = new QStackedWidget(this);
    outer->addWidget(m_pages, 1);
    connect(m_list, &QListWidget::currentRowChanged, m_pages, &QStackedWidget::setCurrentIndex);
    if (qEnvironmentVariableIsSet("SKEUOPEAR_FEATURES_DUMP"))
        connect(m_pages, &QStackedWidget::currentChanged, this, [this] { QTimer::singleShot(300, this, &FeaturesWindow::dumpPositions); });

    buildStatus();
    buildKeyboard();
    buildScrolling();
    buildTrackpad();
    buildWindows();
    buildDock();
    buildExperiments();
    m_list->setCurrentRow(0);

    // live: KConfig's notify (Mac Features itself, the Dock's menu, kwriteconfig6 --notify) and plain file edits
    m_reload = new QTimer(this);
    m_reload->setSingleShot(true);
    m_reload->setInterval(80);
    connect(m_reload, &QTimer::timeout, this, &FeaturesWindow::reload);
    KConfigWatcher::Ptr watcher = KConfigWatcher::create(m_rc);
    connect(watcher.data(), &KConfigWatcher::configChanged, m_reload, qOverload<>(&QTimer::start));
    m_watcherRef = watcher;
    const QString dir = QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation);
    m_watch = new QFileSystemWatcher(this);
    m_watch->addPath(dir);
    if (QFile::exists(dir + QStringLiteral("/skeuopearrc"))) m_watch->addPath(dir + QStringLiteral("/skeuopearrc"));
    auto changed = [this, dir] {
        const QString f = dir + QStringLiteral("/skeuopearrc");
        const QDateTime m = QFileInfo(f).lastModified();
        if (m == m_seen) return;
        m_seen = m;
        if (QFile::exists(f) && !m_watch->files().contains(f)) m_watch->addPath(f); // KConfig saves by rename
        m_reload->start();
    };
    connect(m_watch, &QFileSystemWatcher::directoryChanged, this, changed);
    connect(m_watch, &QFileSystemWatcher::fileChanged, this, changed);
    m_seen = QFileInfo(dir + QStringLiteral("/skeuopearrc")).lastModified();
    reload();
    resize(820, 560);
    if (qEnvironmentVariableIsSet("SKEUOPEAR_FEATURES_DUMP")) QTimer::singleShot(1200, this, &FeaturesWindow::dumpPositions);
}

void FeaturesWindow::dumpPositions()
{
    auto put = [this](const QString &name, QWidget *w, const QRect &r) {
        const QPoint c = w->mapTo(this, r.center());
        printf("features-pos %s %d %d\n", qPrintable(name), c.x(), c.y());
    };
    for (int i = 0; i < m_list->count(); ++i)
        put(QStringLiteral("section:") + m_ids.value(i), m_list->viewport(), m_list->visualItemRect(m_list->item(i)));
    for (QWidget *w : m_pages->currentWidget()->findChildren<QWidget *>()) {
        if (w->objectName().isEmpty() || !w->isVisible()) continue;
        if (auto *sl = qobject_cast<QSlider *>(w)) { // both ends of the groove too, for drags
            put(w->objectName() + QStringLiteral(":min"), w, QRect(6, 0, 1, sl->height()));
            put(w->objectName() + QStringLiteral(":max"), w, QRect(sl->width() - 7, 0, 1, sl->height()));
        }
        put(w->objectName(), w, w->rect());
    }
    if (auto *defaults = findChild<QLabel *>(QStringLiteral("defaults")))
        put(QStringLiteral("defaults"), defaults, defaults->contentsRect());
    fflush(stdout);
}

bool FeaturesWindow::showSection(const QString &id)
{
    const int i = m_ids.indexOf(id);
    if (i < 0) return false;
    m_list->setCurrentRow(i);
    return true;
}

QWidget *FeaturesWindow::addPage(const QString &id, const QString &title, QVBoxLayout **body)
{
    auto *page = new QWidget(m_pages);
    auto *v = new QVBoxLayout(page);
    v->setContentsMargins(28, 22, 28, 22);
    v->setSpacing(14);
    v->addWidget(heading(title, 1.5, page));
    v->addSpacing(4);
    m_pages->addWidget(page);
    m_ids << id;
    m_list->addItem(title);
    *body = v;
    return page;
}

QWidget *FeaturesWindow::addSwitch(QVBoxLayout *body, const QString &group, const QString &key, bool fallback,
                                   const QString &title, const QString &text)
{
    auto *row = new QWidget;
    auto *h = new QHBoxLayout(row);
    h->setContentsMargins(0, 0, 0, 0);
    h->setSpacing(18);
    auto *t = new QVBoxLayout;
    t->setSpacing(3);
    t->addWidget(heading(title, 1.05));
    if (!text.isEmpty()) t->addWidget(note(text));
    h->addLayout(t, 1);
    auto *sw = new Switch(row);
    sw->setAccessibleName(title);
    sw->setObjectName(group + QLatin1Char('/') + key);
    h->addWidget(sw, 0, Qt::AlignTop | Qt::AlignRight);
    body->addWidget(row);
    m_bools.append({group, key, fallback, title, text, sw, row});
    m_keys.append({group, key});
    connect(sw, &QAbstractButton::toggled, this, [this, group, key](bool on) {
        if (!m_loading) write(group, key, on);
    });
    return row;
}

QWidget *FeaturesWindow::addCorner(QVBoxLayout *body, const QString &key, const QString &title, const QString &text)
{
    // frame plugin: missing key = the recipe's own radius (Skeuopear 4 px), clamp 0-24 (frame/README.md)
    constexpr int RecipeRadius = 4;
    auto *row = new QWidget;
    auto *v = new QVBoxLayout(row);
    v->setContentsMargins(0, 0, 0, 0);
    v->setSpacing(3);
    auto *top = new QHBoxLayout;
    top->addWidget(heading(title, 1.05), 1);
    auto *value = new QLabel(row);
    value->setMinimumWidth(48);
    value->setAlignment(Qt::AlignRight | Qt::AlignVCenter);
    top->addWidget(value);
    v->addLayout(top);
    auto *slider = new QSlider(Qt::Horizontal, row);
    slider->setObjectName(QStringLiteral("Frame/") + key);
    slider->setAccessibleName(title);
    slider->setRange(0, 24);
    slider->setPageStep(2);
    slider->setTickPosition(QSlider::TicksBelow);
    slider->setTickInterval(4);
    v->addWidget(slider);
    v->addWidget(note(text));
    body->addWidget(row);
    m_keys.append({QStringLiteral("Frame"), key});
    auto show = [value](int px) { value->setText(px == 0 ? tr("square") : tr("%1 px").arg(px)); };
    // windows follow while dragging (the frame plugin applies back-to-back writes as one change)
    auto *debounce = new QTimer(row);
    debounce->setSingleShot(true);
    debounce->setInterval(60);
    connect(debounce, &QTimer::timeout, this, [this, slider, key] { write(QStringLiteral("Frame"), key, slider->value()); });
    connect(slider, &QSlider::valueChanged, this, [this, show, debounce](int px) {
        show(px);
        if (!m_loading) debounce->start();
    });
    m_reloaders.append([this, slider, key, show] {
        if (slider->isSliderDown()) return;
        bool ok = false;
        const int px = m_rc->group(QStringLiteral("Frame")).readEntry(key.toUtf8().constData(), QString()).toDouble(&ok);
        const int v = ok ? std::clamp(px, 0, 24) : RecipeRadius;
        slider->setValue(v);
        show(v);
    });
    return row;
}

void FeaturesWindow::buildStatus()
{
    QVBoxLayout *b;
    addPage(QStringLiteral("status"), tr("Status"), &b);
    QString rev;
    QFile f(QStringLiteral("/usr/share/skeuopear/revision"));
    if (f.open(QIODevice::ReadOnly)) rev = QString::fromUtf8(f.readAll()).section(QLatin1Char('='), 1).trimmed();
    b->addWidget(heading(tr("Skeuopear is up to date"), 1.05));
    b->addWidget(note(rev.isEmpty() ? tr("This system was not installed from a Skeuopear image.")
                                    : tr("Running the image built from revision %1.").arg(rev.left(7))));
    // FEAT2 hook: the failure report (~/.local/state/skeuopear/ci-status, written by ci-watch), the red dot on this
    // section and on the icon, and "Use the previous image" go here, above the stretch
    m_statusBody = b;
    b->addStretch(1);
}

void FeaturesWindow::buildKeyboard()
{
    QVBoxLayout *b;
    addPage(QStringLiteral("keyboard"), tr("Keyboard"), &b);
    addSwitch(b, QStringLiteral("Keys"), QStringLiteral("MacKeys"), true, tr("Mac keys"),
              tr("The key beside the space bar is ⌘: ⌘C copies, ⌘Q quits, and menus show ⌘ ⌥ ⇧. "
                 "Off: PC keys, Ctrl copies and menus show Ctrl and Alt."));
    // live sample of an Edit menu with the choice (layout C's right-hand figure)
    auto *sample = new QFrame;
    sample->setFrameShape(QFrame::StyledPanel);
    sample->setMaximumWidth(380);
    auto *g = new QGridLayout(sample);
    g->setContentsMargins(16, 10, 16, 10);
    g->setHorizontalSpacing(30);
    const QStringList items = {tr("Undo"), tr("Copy"), tr("Paste and Match Style")};
    for (int i = 0; i < items.size(); ++i) {
        g->addWidget(new QLabel(items[i]), i, 0);
        auto *k = new QLabel;
        k->setAlignment(Qt::AlignRight | Qt::AlignVCenter);
        g->addWidget(k, i, 1);
        m_sampleKeys << k;
    }
    auto *wrap = new QHBoxLayout;
    wrap->setContentsMargins(20, 6, 0, 0);
    wrap->addWidget(sample);
    wrap->addStretch(1);
    b->addLayout(wrap);
    auto *cap = note(tr("Sample: the Edit menu with this choice"));
    cap->setContentsMargins(24, 0, 0, 0);
    b->addWidget(cap);
    Switch *mac = m_bools.last().control;
    connect(mac, &QAbstractButton::toggled, this, &FeaturesWindow::updateKeySample);
    m_reloaders.append([this, mac] { updateKeySample(mac->isChecked()); });
    b->addStretch(1);
}

void FeaturesWindow::updateKeySample(bool mac)
{
    const QStringList m = {QStringLiteral("⌘Z"), QStringLiteral("⌘C"), QStringLiteral("⌥⇧⌘V")};
    const QStringList pc = {QStringLiteral("Ctrl+Z"), QStringLiteral("Ctrl+C"), QStringLiteral("Ctrl+Alt+Shift+V")};
    for (int i = 0; i < m_sampleKeys.size(); ++i) m_sampleKeys[i]->setText(mac ? m[i] : pc[i]);
}

void FeaturesWindow::buildScrolling()
{
    QVBoxLayout *b;
    addPage(QStringLiteral("scrolling"), tr("Scrolling"), &b);
    addSwitch(b, QStringLiteral("Scrolling"), QStringLiteral("Momentum"), true, tr("Momentum"),
              tr("After a flick on the trackpad the page keeps gliding and slows down by itself."));
    auto *bounce = addSwitch(b, QStringLiteral("Scrolling"), QStringLiteral("Bounce"), true, tr("Bounce at the ends"),
                             tr("A page stretches a little past its top and bottom and springs back. Needs Momentum."));
    Switch *momentum = m_bools[m_bools.size() - 2].control;
    connect(momentum, &QAbstractButton::toggled, bounce, &QWidget::setEnabled);
    m_reloaders.append([momentum, bounce] { bounce->setEnabled(momentum->isChecked()); });
    addSwitch(b, QStringLiteral("Input"), QStringLiteral("WheelNeedsFocus"), true, tr("Wheel changes a control only after a click"),
              tr("Over a slider, number box or pop-up you have not clicked, the mouse wheel scrolls the page under it."));
    b->addWidget(note(tr("Apps opened after a change follow it.")));
    b->addStretch(1);
}

void FeaturesWindow::buildTrackpad()
{
    QVBoxLayout *b;
    addPage(QStringLiteral("trackpad"), tr("Trackpad"), &b);
    // GEST1 (2026-12-18): Mission Control's finger count, a popup like the Mac's Trackpad > More Gestures. Key [Gestures]
    // MissionControlFingers 3|4 (read at every gesture start by kwin/effects/common/skeuopear_gestures.h and the
    // skeuopear-overview-gesture script; absent = the old ThreeFingerOverview switch, false = 4, so no migration).
    // No "Off": KWin's own 4-finger Overview swipe cannot be turned off from skeuopearrc (decided alone, user away).
    {
        auto *row = new QWidget;
        auto *h = new QHBoxLayout(row);
        h->setContentsMargins(0, 0, 0, 0);
        h->setSpacing(18);
        auto *t = new QVBoxLayout;
        t->setSpacing(3);
        t->addWidget(heading(tr("Mission Control"), 1.05));
        t->addWidget(note(tr("Swipe up to show every window and Space; swipe down to go back.")));
        h->addLayout(t, 1);
        auto *combo = new QComboBox(row);
        combo->setObjectName(QStringLiteral("Gestures/MissionControlFingers"));
        combo->setAccessibleName(tr("Mission Control"));
        combo->addItem(tr("Swipe up with three fingers"), 3);
        combo->addItem(tr("Swipe up with four fingers"), 4);
        h->addWidget(combo, 0, Qt::AlignTop | Qt::AlignRight);
        b->addWidget(row);
        m_keys.append({QStringLiteral("Gestures"), QStringLiteral("MissionControlFingers")});
        m_keys.append({QStringLiteral("Gestures"), QStringLiteral("ThreeFingerOverview")});
        connect(combo, &QComboBox::activated, this, [this, combo](int i) {
            if (!m_loading) write(QStringLiteral("Gestures"), QStringLiteral("MissionControlFingers"), combo->itemData(i).toInt());
        });
        m_reloaders.append([this, combo] {
            const KConfigGroup g = m_rc->group(QStringLiteral("Gestures"));
            int n = g.readEntry("ThreeFingerOverview", true) ? 3 : 4;
            if (g.hasKey("MissionControlFingers")) n = g.readEntry("MissionControlFingers", 3) == 4 ? 4 : 3; // 0 (no 3-finger) shows as 4
            combo->setCurrentIndex(combo->findData(n));
        });
    }
    addSwitch(b, QStringLiteral("Gestures"), QStringLiteral("PinchLaunchpad"), true, tr("Pinch to open Launchpad"),
              tr("Pinch with your thumb and three fingers: Launchpad follows your fingers. Spread them to close it."));
    addSwitch(b, QStringLiteral("Gestures"), QStringLiteral("SpacesRubberBand"), true, tr("Stretch at the first and last Space"),
              tr("Swiping past the first or last Space stretches it and springs back."));
    b->addStretch(1);
}

void FeaturesWindow::buildWindows()
{
    QVBoxLayout *b;
    addPage(QStringLiteral("windows"), tr("Windows"), &b);
    addCorner(b, QStringLiteral("TopCornerRadius"), tr("Top corners"), tr("How round the title bar's corners are. Maximised windows stay square."));
    addCorner(b, QStringLiteral("BottomCornerRadius"), tr("Bottom corners"), tr("How round the window's bottom corners are."));
    addSwitch(b, QStringLiteral("Motion"), QStringLiteral("ReduceMotion"), false, tr("Reduce motion"),
              tr("Windows, Spaces and Launchpad fade instead of zooming, sliding or folding."));
    b->addStretch(1);
}

void FeaturesWindow::buildDock()
{
    QVBoxLayout *b;
    addPage(QStringLiteral("dock"), tr("Dock"), &b);
    b->addWidget(heading(tr("Position on screen"), 1.05));
    auto *row = new QHBoxLayout;
    row->setSpacing(24);
    auto *group = new QButtonGroup(this);
    auto *left = new QRadioButton(tr("Left"));
    auto *right = new QRadioButton(tr("Right"));
    left->setObjectName(QStringLiteral("Dock/Position/left"));
    right->setObjectName(QStringLiteral("Dock/Position/right"));
    group->addButton(left);
    group->addButton(right);
    row->addWidget(left);
    row->addWidget(right);
    row->addStretch(1);
    b->addLayout(row);
    b->addWidget(note(tr("Also in the Dock's own menu: right-click the line between the apps and the Trash.")));
    m_keys.append({QStringLiteral("Dock"), QStringLiteral("Position")});
    connect(group, &QButtonGroup::buttonToggled, this, [this, right](QAbstractButton *btn, bool on) {
        if (m_loading || !on) return;
        write(QStringLiteral("Dock"), QStringLiteral("Position"), btn == right ? QStringLiteral("right") : QStringLiteral("left"));
        // an account not migrated yet: the old macdockrc key must not win over this choice (Dock configuredEdge)
        KConfig old(QStringLiteral("macdockrc"), KConfig::SimpleConfig);
        KConfigGroup og = old.group(QStringLiteral("General"));
        if (og.hasKey("edge")) {
            og.deleteEntry("edge");
            old.sync();
        }
    });
    m_reloaders.append([this, left, right] {
        const bool r = m_rc->group(QStringLiteral("Dock")).readEntry("Position", QStringLiteral("left")) == QLatin1String("right");
        (r ? right : left)->setChecked(true);
    });
    b->addStretch(1);
}

void FeaturesWindow::buildExperiments()
{
    QVBoxLayout *b;
    addPage(QStringLiteral("experiments"), tr("Experiments"), &b);
    b->addWidget(note(tr("Still being tried out: off unless you turn them on.")));
    addSwitch(b, QStringLiteral("Experiments"), QStringLiteral("FoldClose"), false, tr("Close by folding"),
              tr("A closing window folds in half like a card, then drops away."));
    addSwitch(b, QStringLiteral("Experiments"), QStringLiteral("SheetDialogs"), false, tr("Sheet dialogs"),
              tr("Dialogs slide down from under their window's title bar, as on the Mac; new windows rise into place."));
    b->addStretch(1);
}

void FeaturesWindow::reload()
{
    m_rc->reparseConfiguration();
    m_loading = true;
    for (const BoolSetting &s : std::as_const(m_bools)) {
        const bool v = m_rc->group(s.group).readEntry(s.key.toUtf8().constData(), s.fallback);
        s.control->setChecked(v); // toggled(): dependants (Bounce row, key sample) follow; m_loading stops the write
    }
    for (const auto &f : std::as_const(m_reloaders)) f();
    m_loading = false;
}

void FeaturesWindow::write(const QString &group, const QString &key, const QVariant &value)
{
    KConfigGroup g = m_rc->group(group);
    g.writeEntry(key.toUtf8().constData(), value, KConfig::Notify);
    m_rc->sync();
    qInfo().noquote() << QStringLiteral("skeuopear-features: skeuopearrc [%1] %2=%3").arg(group, key, value.toString());
}

void FeaturesWindow::backToDefaults()
{
    if (QMessageBox::question(this, tr("Back to Defaults"),
                              tr("Put every switch in Mac Features back to Skeuopear's defaults?"),
                              QMessageBox::Yes | QMessageBox::Cancel, QMessageBox::Cancel)
        != QMessageBox::Yes)
        return;
    // the user's lines go; Skeuopear's defaults (/etc/xdg/skeuopearrc, the recipe's corners) apply again, also the
    // ones a later image changes
    for (const auto &[group, key] : std::as_const(m_keys)) {
        KConfigGroup g = m_rc->group(group);
        g.revertToDefault(key.toUtf8().constData(), KConfig::Notify);
    }
    m_rc->sync();
    qInfo() << "skeuopear-features: back to defaults";
    reload();
}
