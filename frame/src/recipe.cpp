// SPDX-License-Identifier: GPL-3.0-or-later
#include "recipe.h"

#include <QDateTime>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QJsonArray>
#include <QJsonDocument>
#include <QLoggingCategory>
#include <KConfigGroup>
#include <KConfigWatcher>
#include <KSharedConfig>
#include <QStandardPaths>
#include <algorithm>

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
    const QJsonObject b = m.value(QStringLiteral("border")).toObject();
    r->border = QMarginsF(b.value(QStringLiteral("left")).toDouble(0), 0, b.value(QStringLiteral("right")).toDouble(0),
                          b.value(QStringLiteral("bottom")).toDouble(0));
    const QJsonObject c = o.value(QStringLiteral("corners")).toObject();
    const Corner all = corner(c.value(QStringLiteral("all")), Corner{});
    const char *names[4] = {"top_left", "top_right", "bottom_right", "bottom_left"};
    for (int i = 0; i < 4; ++i)
        r->corners[i] = corner(c.value(QLatin1String(names[i])), all);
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

static UserCorners userCorners()
{
    // a plain edit (no KConfig notify) is picked up by the file's mtime
    static QDateTime seen;
    const QDateTime m = QFileInfo(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + QStringLiteral("/skeuopearrc")).lastModified();
    if (m != seen) {
        seen = m;
        userConfig()->reparseConfiguration();
    }
    const KConfigGroup g(userConfig(), QStringLiteral("Frame"));
    auto read = [&g](const char *key) {
        bool ok = false;
        const qreal v = g.readEntry(key, QString()).toDouble(&ok);
        return ok ? std::clamp<qreal>(v, 0, 24) : -1;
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

UserSettings::UserSettings()
{
    m_watcher = KConfigWatcher::create(userConfig());
    connect(m_watcher.data(), &KConfigWatcher::configChanged, this, [this](const KConfigGroup &group) {
        if (group.name() == QLatin1String("Frame"))
            Q_EMIT changed();
    });
}

std::shared_ptr<const Recipe> currentRecipe()
{
    static std::shared_ptr<const Recipe> cached;
    static QString cachedPath;
    static QDateTime cachedTime;
    static UserCorners cachedUser;

    QString want = qEnvironmentVariable("SKEUOPEAR_FRAME_RECIPE");
    if (want.isEmpty()) {
        QFile cfg(QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + QStringLiteral("/skeuopear/frame.json"));
        if (cfg.open(QIODevice::ReadOnly))
            want = QJsonDocument::fromJson(cfg.readAll()).object().value(QStringLiteral("recipe")).toString();
    }
    if (want.isEmpty())
        want = QStringLiteral("skeuopear");
    const QString path = findRecipe(want);
    const QDateTime mtime = QFileInfo(path).lastModified();
    const UserCorners user = userCorners();
    if (cached && path == cachedPath && mtime == cachedTime && user == cachedUser)
        return cached;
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
    cached = std::move(fresh);
    cachedPath = path;
    cachedTime = mtime;
    cachedUser = user;
    qCInfo(SKF) << "recipe" << cached->id << "from" << path;
    return cached;
}

} // namespace Skeuopear
