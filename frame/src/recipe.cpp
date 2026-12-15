// SPDX-License-Identifier: GPL-3.0-or-later
#include "recipe.h"

#include <QDateTime>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QHash>
#include <QJsonArray>
#include <QJsonDocument>
#include <QLoggingCategory>
#include <KConfigGroup>
#include <KConfigWatcher>
#include <KDirWatch>
#include <KSharedConfig>
#include <QStandardPaths>
#include <QTimer>
#include <algorithm>
#include <cmath>

Q_LOGGING_CATEGORY(SKF, "skeuopear.frame", QtInfoMsg)

namespace Skeuopear
{
using KDecoration3::DecorationButtonType;

static QString s_error;
QString recipeError()
{
    return s_error;
}

QPainterPath framePath(const QRectF &r, const std::array<Corner, 4> &c)
{
    QPainterPath p;
    auto rr = [&](int i) {
        return std::min({c[i].r, r.width() / 2, r.height() / 2});
    };
    const qreal tl = rr(0), tr = rr(1), br = rr(2), bl = rr(3);
    // top-left
    if (c[0].shape == Corner::Round && tl > 0) {
        p.moveTo(r.left(), r.top() + tl);
        p.arcTo(QRectF(r.left(), r.top(), 2 * tl, 2 * tl), 180, -90);
    } else if (c[0].shape == Corner::Chamfer && tl > 0) {
        p.moveTo(r.left(), r.top() + tl);
        p.lineTo(r.left() + tl, r.top());
    } else {
        p.moveTo(r.topLeft());
    }
    // top-right
    if (c[1].shape == Corner::Round && tr > 0) {
        p.lineTo(r.right() - tr, r.top());
        p.arcTo(QRectF(r.right() - 2 * tr, r.top(), 2 * tr, 2 * tr), 90, -90);
    } else if (c[1].shape == Corner::Chamfer && tr > 0) {
        p.lineTo(r.right() - tr, r.top());
        p.lineTo(r.right(), r.top() + tr);
    } else {
        p.lineTo(r.topRight());
    }
    // bottom-right
    if (c[2].shape == Corner::Round && br > 0) {
        p.lineTo(r.right(), r.bottom() - br);
        p.arcTo(QRectF(r.right() - 2 * br, r.bottom() - 2 * br, 2 * br, 2 * br), 0, -90);
    } else if (c[2].shape == Corner::Chamfer && br > 0) {
        p.lineTo(r.right(), r.bottom() - br);
        p.lineTo(r.right() - br, r.bottom());
    } else {
        p.lineTo(r.bottomRight());
    }
    // bottom-left
    if (c[3].shape == Corner::Round && bl > 0) {
        p.lineTo(r.left() + bl, r.bottom());
        p.arcTo(QRectF(r.left(), r.bottom() - 2 * bl, 2 * bl, 2 * bl), 270, -90);
    } else if (c[3].shape == Corner::Chamfer && bl > 0) {
        p.lineTo(r.left() + bl, r.bottom());
        p.lineTo(r.left(), r.bottom() - bl);
    } else {
        p.lineTo(r.bottomLeft());
    }
    p.closeSubpath();
    return p;
}

static QStringList recipeDirs()
{
    QStringList dirs;
    const QString env = qEnvironmentVariable("SKEUOPEAR_FRAME_RECIPES_DIR");
    if (!env.isEmpty())
        dirs << env.split(QLatin1Char(':'), Qt::SkipEmptyParts);
    dirs << QStandardPaths::locateAll(QStandardPaths::GenericDataLocation, QStringLiteral("skeuopear/frame/recipes"),
                                      QStandardPaths::LocateDirectory);
    return dirs;
}

static QString findRecipe(const QString &nameOrPath, const QString &besideDir = QString())
{
    if (nameOrPath.contains(QLatin1Char('/')))
        return QFileInfo::exists(nameOrPath) ? nameOrPath : QString();
    QStringList dirs = recipeDirs();
    if (!besideDir.isEmpty())
        dirs.prepend(besideDir);
    for (const QString &d : dirs) {
        const QString f = d + QLatin1Char('/') + nameOrPath + QStringLiteral(".json");
        if (QFileInfo::exists(f))
            return f;
    }
    return QString();
}

static QJsonObject merge(QJsonObject base, const QJsonObject &over)
{
    for (auto it = over.begin(); it != over.end(); ++it) {
        if (it.value().isObject() && base.value(it.key()).isObject())
            base[it.key()] = merge(base.value(it.key()).toObject(), it.value().toObject());
        else
            base[it.key()] = it.value();
    }
    return base;
}

static QJsonObject loadJson(const QString &path, int depth = 0)
{
    QFile f(path);
    if (depth > 8 || !f.open(QIODevice::ReadOnly)) {
        s_error = QStringLiteral("cannot read %1").arg(path);
        return {};
    }
    QJsonParseError err;
    QJsonObject o = QJsonDocument::fromJson(f.readAll(), &err).object();
    if (err.error != QJsonParseError::NoError) {
        s_error = QStringLiteral("%1: %2 at %3").arg(path, err.errorString()).arg(err.offset);
        qCWarning(SKF) << s_error;
        return {};
    }
    const QString parent = o.value(QStringLiteral("extends")).toString();
    if (!parent.isEmpty()) {
        const QString pf = findRecipe(parent, QFileInfo(path).absolutePath());
        if (pf.isEmpty())
            qCWarning(SKF) << path << "extends unknown recipe" << parent;
        else
            o = merge(loadJson(pf, depth + 1), o);
    }
    o[QStringLiteral("_file")] = path;
    return o;
}

static QColor col(const QJsonValue &v, const QColor &fallback = QColor())
{
    if (v.isString()) {
        // #rrggbb or #rrggbbaa (CSS order: alpha last)
        QString s = v.toString();
        if (s.size() == 9 && s.startsWith(QLatin1Char('#'))) {
            QColor c(s.left(7));
            c.setAlpha(s.mid(7, 2).toInt(nullptr, 16));
            return c;
        }
        return QColor(s);
    }
    if (v.isObject()) { // {"color": "#...", "alpha": 0.5}
        QColor c = col(v.toObject().value(QStringLiteral("color")), fallback);
        if (v.toObject().contains(QStringLiteral("alpha")))
            c.setAlphaF(v.toObject().value(QStringLiteral("alpha")).toDouble());
        return c;
    }
    return fallback;
}

static Corner corner(const QJsonValue &v, const Corner &d)
{
    Corner c = d;
    if (v.isDouble()) {
        c.r = v.toDouble();
        c.shape = c.r > 0 ? Corner::Round : Corner::Square;
    } else if (v.isObject()) {
        const QString s = v.toObject().value(QStringLiteral("shape")).toString(QStringLiteral("round"));
        c.shape = s == QLatin1String("square") ? Corner::Square : s == QLatin1String("chamfer") ? Corner::Chamfer : Corner::Round;
        c.r = v.toObject().value(QStringLiteral("r")).toDouble(d.r);
    }
    return c;
}

static QList<ShadowLayer> shadowLayers(const QJsonValue &v)
{
    QList<ShadowLayer> out;
    const QJsonArray arr = v.isArray() ? v.toArray() : QJsonArray{v};
    for (const QJsonValue &e : arr) {
        const QJsonObject o = e.toObject();
        if (o.isEmpty())
            continue;
        ShadowLayer l;
        l.blur = o.value(QStringLiteral("blur")).toDouble(l.blur);
        const double a = o.value(QStringLiteral("alpha")).toDouble(150);
        l.alpha = a > 1.0 ? a / 255.0 : a; // tokens use 0..255; 0..1 accepted too
        l.dx = o.value(QStringLiteral("dx")).toDouble(0);
        l.dy = o.value(QStringLiteral("dy")).toDouble(l.dy);
        l.spread = o.value(QStringLiteral("spread")).toDouble(0);
        l.color = col(o.value(QStringLiteral("color")), Qt::black);
        out << l;
    }
    return out;
}

static StateSpec stateSpec(const QJsonObject &r, const QString &st)
{
    auto pick = [&](const QString &section) {
        return r.value(section).toObject().value(st);
    };
    StateSpec s;
    const QJsonObject bar = pick(QStringLiteral("bar")).toObject();
    s.barFill = bar.value(QStringLiteral("fill"));
    s.highlight = col(bar.value(QStringLiteral("highlight")));
    s.line = col(bar.value(QStringLiteral("line")));
    s.barAlpha = bar.value(QStringLiteral("alpha")).toDouble(1.0);
    s.hairline = col(pick(QStringLiteral("hairline")));
    s.title = col(r.value(QStringLiteral("title")).toObject().value(QStringLiteral("color")).toObject().value(st), Qt::white);
    s.body = col(pick(QStringLiteral("body")), QColor(0x32, 0x32, 0x32));
    s.shadow = shadowLayers(pick(QStringLiteral("shadow")));
    return s;
}

static DecorationButtonType buttonType(const QString &n)
{
    if (n == QLatin1String("close"))
        return DecorationButtonType::Close;
    if (n == QLatin1String("minimize"))
        return DecorationButtonType::Minimize;
    if (n == QLatin1String("maximize"))
        return DecorationButtonType::Maximize;
    if (n == QLatin1String("menu"))
        return DecorationButtonType::Menu;
    if (n == QLatin1String("above"))
        return DecorationButtonType::KeepAbove;
    if (n == QLatin1String("shade"))
        return DecorationButtonType::Shade;
    return DecorationButtonType::Custom;
}

static std::shared_ptr<Recipe> parse(const QJsonObject &o)
{
    auto r = std::make_shared<Recipe>();
    r->raw = o;
    r->file = o.value(QStringLiteral("_file")).toString();
    r->id = o.value(QStringLiteral("id")).toString();
    r->name = o.value(QStringLiteral("name")).toString(r->id);
    const QJsonObject m = o.value(QStringLiteral("metrics")).toObject();
    r->titlebar = m.value(QStringLiteral("titlebar")).toDouble(r->titlebar);
    r->resizeOnly = m.value(QStringLiteral("resize_only")).toDouble(r->resizeOnly);
    r->hairline = m.value(QStringLiteral("hairline")).toDouble(r->hairline);
    r->bezel = m.value(QStringLiteral("bezel")).toDouble(0);
    r->keepMaximized = m.value(QStringLiteral("maximized")).toString() == QLatin1String("keep");
    const QJsonObject b = m.value(QStringLiteral("border")).toObject();
    r->border = QMarginsF(b.value(QStringLiteral("left")).toDouble(0), 0, b.value(QStringLiteral("right")).toDouble(0),
                          b.value(QStringLiteral("bottom")).toDouble(0));
    const QJsonObject c = o.value(QStringLiteral("corners")).toObject();
    const Corner all = corner(c.value(QStringLiteral("all")), Corner{});
    const char *names[4] = {"top_left", "top_right", "bottom_right", "bottom_left"};
    for (int i = 0; i < 4; ++i)
        r->corners[i] = corner(c.value(QLatin1String(names[i])), all);
    r->userCorners = c.value(QStringLiteral("user")).toBool(true);
    r->active = stateSpec(o, QStringLiteral("active"));
    r->inactive = stateSpec(o, QStringLiteral("inactive"));
    const QJsonObject t = o.value(QStringLiteral("title")).toObject();
    r->titlePx = t.value(QStringLiteral("px")).toDouble(r->titlePx);
    r->titleWeight = t.value(QStringLiteral("weight")).toInt(r->titleWeight);
    r->titleAlign = t.value(QStringLiteral("align")).toString(r->titleAlign);
    r->titleFamily = t.value(QStringLiteral("family")).toString();
    const QJsonObject ts = t.value(QStringLiteral("shadow")).toObject();
    r->titleShadowDy = ts.value(QStringLiteral("dy")).toDouble(r->titleShadowDy);
    r->titleShadow = col(ts, r->titleShadow);
    const QJsonObject bt = o.value(QStringLiteral("buttons")).toObject();
    r->buttonStyle = bt.value(QStringLiteral("style")).toString(r->buttonStyle);
    r->diameter = bt.value(QStringLiteral("diameter")).toDouble(r->diameter);
    r->gap = bt.value(QStringLiteral("gap")).toDouble(r->gap);
    r->inset = bt.value(QStringLiteral("inset")).toDouble(r->inset);
    r->recipeLayout = bt.value(QStringLiteral("layout")).toString(QStringLiteral("recipe")) == QLatin1String("recipe");
    for (const QJsonValue &v : bt.value(QStringLiteral("left")).toArray())
        r->left << buttonType(v.toString());
    for (const QJsonValue &v : bt.value(QStringLiteral("right")).toArray())
        r->right << buttonType(v.toString());
    r->hoverGroup = bt.value(QStringLiteral("hover")).toString(QStringLiteral("group")) == QLatin1String("group");
    r->maximizeGlyph = bt.value(QStringLiteral("maximize_glyph")).toString(r->maximizeGlyph);
    const QJsonObject beads = bt.value(QStringLiteral("beads")).toObject();
    for (auto it = beads.begin(); it != beads.end(); ++it) {
        const QJsonArray a = it.value().toArray();
        if (a.size() == 3)
            r->beads[it.key()] = {col(a[0]), col(a[1]), col(a[2])};
    }
    const QJsonObject gl = bt.value(QStringLiteral("glyph")).toObject();
    for (auto it = gl.begin(); it != gl.end(); ++it)
        r->glyph[it.key()] = col(it.value());
    r->blur = o.value(QStringLiteral("translucency")).toObject().value(QStringLiteral("blur")).toBool(false);
    for (const QJsonValue &v : o.value(QStringLiteral("ornaments")).toArray()) {
        const QJsonObject oo = v.toObject();
        r->ornaments << Ornament{oo.value(QStringLiteral("kind")).toString(), oo};
    }
    const QJsonObject crt = o.value(QStringLiteral("crt")).toObject();
    if (!crt.isEmpty()) {
        Crt &k = r->crt;
        k.on = true;
        auto stops = [](const QJsonValue &v) {
            // ["#a", "#b", ...] evenly spread, or [[pos, "#a"], ...]
            QList<QPair<qreal, QColor>> out;
            const QJsonArray a = v.toArray();
            for (int i = 0; i < a.size(); ++i) {
                if (a[i].isArray())
                    out.append({a[i].toArray().at(0).toDouble(), col(a[i].toArray().at(1))});
                else
                    out.append({a.size() > 1 ? qreal(i) / (a.size() - 1) : 0.0, col(a[i])});
            }
            return out;
        };
        k.caseStops = stops(crt.value(QStringLiteral("case")));
        k.bezelStops = stops(crt.value(QStringLiteral("bezel")));
        k.edge = col(crt.value(QStringLiteral("edge")), QColor(0x4f, 0x47, 0x36));
        k.edgeWidth = crt.value(QStringLiteral("edge_width")).toDouble(k.edgeWidth);
        k.shine = col(crt.value(QStringLiteral("shine")), QColor(255, 255, 255, 150));
        k.bezelEdge = col(crt.value(QStringLiteral("bezel_edge")), QColor(0x5d, 0x54, 0x42));
        k.screenEdge = col(crt.value(QStringLiteral("screen_edge")), QColor(0x3a, 0x34, 0x28));
        k.bezelRadius = crt.value(QStringLiteral("bezel_radius")).toDouble(k.bezelRadius);
        const QJsonObject v = crt.value(QStringLiteral("vents")).toObject();
        k.vents = v.value(QStringLiteral("count")).toInt(k.vents);
        k.ventX = v.value(QStringLiteral("x")).toDouble(k.ventX);
        k.ventW = v.value(QStringLiteral("width")).toDouble(k.ventW);
        k.ventH = v.value(QStringLiteral("height")).toDouble(k.ventH);
        k.ventGap = v.value(QStringLiteral("pitch")).toDouble(k.ventGap);
        k.vent = col(v.value(QStringLiteral("color")), QColor(0x6e, 0x65, 0x52));
        k.ventShine = col(v.value(QStringLiteral("shine")), QColor(255, 255, 255, 120));
        const QJsonObject l = crt.value(QStringLiteral("led")).toObject();
        k.ledX = l.value(QStringLiteral("x")).toDouble(k.ledX);
        k.ledR = l.value(QStringLiteral("r")).toDouble(k.ledR);
        const QJsonArray lc = l.value(QStringLiteral("colors")).toArray();
        k.ledHi = col(lc.at(0), QColor(0xd9, 0xff, 0xc8));
        k.led = col(lc.at(1), QColor(0x5f, 0xd3, 0x5a));
        k.ledLo = col(lc.at(2), QColor(0x1f, 0x7a, 0x24));
        k.ledOff = col(l.value(QStringLiteral("off")), QColor(0x4b, 0x55, 0x45));
        const QJsonObject in = crt.value(QStringLiteral("inactive")).toObject();
        k.inactiveDesaturate = in.value(QStringLiteral("desaturate")).toDouble(k.inactiveDesaturate);
        k.inactiveDarken = in.value(QStringLiteral("darken")).toDouble(k.inactiveDarken);
    }
    return r;
}

// User corner radii: skeuopearrc [Frame] TopCornerRadius / BottomCornerRadius (px, 0 = square; /etc/xdg defaults, then
// ~/.config). A missing key keeps the recipe's own radius (Skeuopear: 4/4). Applies to every recipe.
struct UserCorners {
    qreal top = -1, bottom = -1;
    bool operator==(const UserCorners &o) const { return top == o.top && bottom == o.bottom; }
};

static KSharedConfig::Ptr userConfig()
{
    static KSharedConfig::Ptr cfg = KSharedConfig::openConfig(QStringLiteral("skeuopearrc"), KConfig::NoGlobals);
    return cfg;
}

static QString userConfigPath()
{
    return QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + QStringLiteral("/skeuopearrc");
}

static UserCorners userCorners()
{
    // a plain edit (no KConfig notify) is picked up by the file's mtime
    static QDateTime seen;
    const QDateTime m = QFileInfo(userConfigPath()).lastModified();
    if (m != seen) {
        seen = m;
        userConfig()->reparseConfiguration();
    }
    const KConfigGroup g(userConfig(), QStringLiteral("Frame"));
    auto read = [&g](const char *key) {
        bool ok = false;
        const qreal v = g.readEntry(key, QString()).toDouble(&ok);
        return ok && std::isfinite(v) ? std::clamp<qreal>(v, 0, 24) : -1; // junk, nan, empty → the recipe's own
    };
    return {read("TopCornerRadius"), read("BottomCornerRadius")};
}

static void applyUserCorners(Recipe &r, const UserCorners &u)
{
    auto set = [](Corner &c, qreal v) {
        if (v < 0)
            return;
        c.r = v;
        if (v == 0)
            c.shape = Corner::Square;
        else if (c.shape == Corner::Square)
            c.shape = Corner::Round;
    };
    if (!r.userCorners)
        return;
    set(r.corners[0], u.top);
    set(r.corners[1], u.top);
    set(r.corners[2], u.bottom);
    set(r.corners[3], u.bottom);
}

UserSettings *UserSettings::self()
{
    static UserSettings *s = new UserSettings;
    return s;
}

// Two routes, one check: KConfig's notify (kwriteconfig6 --notify, Settings) and the file itself. The notify alone was
// not enough (RVD, R2F: 4 of 25 live changes never reached open windows): a kwriteconfig6 that exits right after its
// D-Bus signal can lose it, and two writes (Top, then Bottom) each notify. Both routes restart one short timer; the
// check then re-reads the file and emits changed() only when the radii really differ from the last ones seen. A plain
// file edit (no notify) now reaches open windows too.
UserSettings::UserSettings()
{
    const UserCorners u = userCorners();
    m_top = u.top;
    m_bottom = u.bottom;
    m_settle = new QTimer(this);
    m_settle->setSingleShot(true);
    m_settle->setInterval(60); // coalesces back-to-back writes (Top + Bottom) into one change
    connect(m_settle, &QTimer::timeout, this, &UserSettings::check);
    m_watcher = KConfigWatcher::create(userConfig());
    connect(m_watcher.data(), &KConfigWatcher::configChanged, this, [this](const KConfigGroup &group) {
        if (group.name() == QLatin1String("Frame"))
            m_settle->start();
    });
    auto *files = new KDirWatch(this); // KConfig saves by rename: KDirWatch follows the path, not the old inode
    files->addFile(userConfigPath());
    connect(files, &KDirWatch::dirty, m_settle, qOverload<>(&QTimer::start));
    connect(files, &KDirWatch::created, m_settle, qOverload<>(&QTimer::start));
    connect(files, &KDirWatch::deleted, m_settle, qOverload<>(&QTimer::start));
}

void UserSettings::check()
{
    userConfig()->reparseConfiguration();
    const UserCorners u = userCorners();
    if (u.top == m_top && u.bottom == m_bottom)
        return;
    qCInfo(SKF) << "user corner radii" << u.top << u.bottom << "(-1 = the recipe's own)";
    m_top = u.top;
    m_bottom = u.bottom;
    Q_EMIT changed();
}

// skeuopear/frame.json along the config cascade (ARCHITECTURE principle 3): $XDG_CONFIG_DIRS (/etc/xdg) first,
// ~/.config last, so the user's keys win; the "apps" maps merge app by app.
static QJsonObject frameJson()
{
    const QStringList files = QStandardPaths::locateAll(QStandardPaths::GenericConfigLocation, QStringLiteral("skeuopear/frame.json"));
    QJsonObject out;
    for (auto f = files.crbegin(); f != files.crend(); ++f) { // locateAll: user's file first
        QFile cfg(*f);
        if (!cfg.open(QIODevice::ReadOnly))
            continue;
        const QJsonObject o = QJsonDocument::fromJson(cfg.readAll()).object();
        for (auto it = o.begin(); it != o.end(); ++it) {
            if (it.key() == QLatin1String("apps") && it.value().isObject() && out.value(it.key()).isObject()) {
                QJsonObject apps = out.value(it.key()).toObject();
                const QJsonObject mine = it.value().toObject();
                for (auto a = mine.begin(); a != mine.end(); ++a)
                    apps[a.key()] = a.value();
                out[it.key()] = apps;
            } else {
                out[it.key()] = it.value();
            }
        }
    }
    return out;
}

// One cached recipe per file: reloaded when the file or the user corner radii change.
static std::shared_ptr<const Recipe> loadRecipe(const QString &want)
{
    struct Entry {
        std::shared_ptr<const Recipe> recipe;
        QDateTime time;
        UserCorners user;
    };
    static QHash<QString, Entry> cache;

    const QString path = findRecipe(want);
    const QDateTime mtime = QFileInfo(path).lastModified();
    const UserCorners user = userCorners();
    const auto it = cache.constFind(path);
    if (it != cache.constEnd() && it->time == mtime && it->user == user)
        return it->recipe;
    s_error.clear();
    QJsonObject o;
    if (path.isEmpty())
        s_error = QStringLiteral("recipe '%1' not found in %2").arg(want, recipeDirs().join(QLatin1Char(':')));
    else
        o = loadJson(path);
    if (!s_error.isEmpty())
        qCWarning(SKF) << s_error << "- using built-in defaults";
    auto fresh = parse(o);
    applyUserCorners(*fresh, user);
    std::shared_ptr<const Recipe> r = std::move(fresh);
    cache.insert(path, Entry{r, mtime, user});
    qCInfo(SKF) << "recipe" << r->id << "from" << path;
    return r;
}

std::shared_ptr<const Recipe> currentRecipe()
{
    QString want = qEnvironmentVariable("SKEUOPEAR_FRAME_RECIPE");
    if (want.isEmpty())
        want = frameJson().value(QStringLiteral("recipe")).toString();
    if (want.isEmpty())
        want = QStringLiteral("skeuopear");
    return loadRecipe(want);
}

std::shared_ptr<const Recipe> recipeFor(const QString &windowClass)
{
    if (qEnvironmentVariable("SKEUOPEAR_FRAME_APPS") == QLatin1String("off") || windowClass.trimmed().isEmpty())
        return currentRecipe();
    QJsonObject apps;
    const QString shipped = findRecipe(QStringLiteral("per-app"));
    if (!shipped.isEmpty()) {
        QFile f(shipped);
        if (f.open(QIODevice::ReadOnly))
            apps = QJsonDocument::fromJson(f.readAll()).object().value(QStringLiteral("apps")).toObject();
    }
    const QJsonObject mine = frameJson().value(QStringLiteral("apps")).toObject();
    for (auto it = mine.begin(); it != mine.end(); ++it)
        apps[it.key()] = it.value(); // the user's map wins; "" = this app keeps the main recipe
    for (const QString &word : windowClass.split(QLatin1Char(' '), Qt::SkipEmptyParts)) {
        const auto it = apps.constFind(word.toLower());
        if (it == apps.constEnd())
            continue;
        const QString name = it.value().toString();
        if (name.isEmpty())
            break;
        qCInfo(SKF) << "window class" << windowClass << "-> recipe" << name;
        return loadRecipe(name);
    }
    return currentRecipe();
}

} // namespace Skeuopear
