// SPDX-License-Identifier: GPL-3.0-or-later
#include "skeuopearmackeys.h"

#include <QCoreApplication>
#include <QDateTime>
#include <QElapsedTimer>
#include <QFile>
#include <QFileInfo>
#include <QGuiApplication>
#include <QKeySequence>
#include <QStandardPaths>
#include <QStringList>

#include <algorithm>
#include <vector>

namespace Skeuopear::MacKeys
{
namespace
{
struct Block {
    QStringList ids; // lower-case desktop-file ids; "*" = default; trailing '*' = prefix
    bool raw = false;
    Qt::KeyboardModifiers cmdAs;
    std::vector<std::pair<QKeyCombination, QKeyCombination>> map; // sent → pressed (Meta = ⌘ key, Ctrl = ⌃ key)
};

struct State {
    QString testPath;
    QString path;
    QDateTime mtime;
    qint64 size = -1;
    bool active = false;
    QString pid; // the writer; a crash leaves the file behind (the unit's ExecStopPost normally removes it)
    std::vector<Block> blocks;
    QElapsedTimer checked;
};

State &state()
{
    static State s;
    return s;
}

Qt::KeyboardModifiers parseMods(const QString &text)
{
    Qt::KeyboardModifiers m;
    for (const QString &w : text.split(QLatin1Char('+'), Qt::SkipEmptyParts)) {
        if (w == QLatin1String("Ctrl")) m |= Qt::ControlModifier;
        else if (w == QLatin1String("Shift")) m |= Qt::ShiftModifier;
        else if (w == QLatin1String("Alt")) m |= Qt::AltModifier;
        else if (w == QLatin1String("Meta")) m |= Qt::MetaModifier;
    }
    return m;
}

QKeyCombination parseCombo(const QString &text)
{
    const QKeySequence seq = QKeySequence::fromString(text, QKeySequence::PortableText);
    return seq.count() == 1 ? seq[0] : QKeyCombination();
}

// Re-reads the file only when it changed; checks at most every 500 ms (menus paint many items at once).
void refresh()
{
    State &s = state();
    if (s.checked.isValid() && s.checked.elapsed() < 500) return;
    s.checked.start();
    if (s.path.isEmpty() || !s.testPath.isEmpty()) {
        s.path = !s.testPath.isEmpty() ? s.testPath
                                       : QStandardPaths::writableLocation(QStandardPaths::RuntimeLocation)
                                             + QStringLiteral("/skeuopear-keys/labels");
    }
    const QFileInfo fi(s.path);
    if (!fi.exists()) {
        s.active = false;
        s.blocks.clear();
        s.size = -1;
        return;
    }
    auto writerAlive = [&s] { return !s.testPath.isEmpty() || (!s.pid.isEmpty() && QFileInfo::exists(QStringLiteral("/proc/") + s.pid)); };
    if (fi.lastModified() == s.mtime && fi.size() == s.size) {
        s.active = !s.blocks.empty() && writerAlive();
        return;
    }
    s.mtime = fi.lastModified();
    s.size = fi.size();
    s.blocks.clear();
    s.active = false;
    s.pid.clear();
    QFile f(s.path);
    if (!f.open(QIODevice::ReadOnly)) return;
    for (const QByteArray &raw : f.readAll().split('\n')) {
        const QStringList cols = QString::fromUtf8(raw).split(QLatin1Char('\t'));
        if (cols.size() == 3 && cols[0] == QLatin1String("A")) {
            Block b;
            b.ids = cols[1].toLower().split(QLatin1Char(' '), Qt::SkipEmptyParts);
            b.raw = cols[2] == QLatin1String("raw");
            b.cmdAs = parseMods(cols[2]);
            s.blocks.push_back(b);
        } else if (cols.size() == 3 && cols[0] == QLatin1String("M") && !s.blocks.empty()) {
            const QKeyCombination sent = parseCombo(cols[1]);
            const QKeyCombination pressed = parseCombo(cols[2]);
            if (sent.key() != Qt::Key_unknown && pressed.key() != Qt::Key_unknown) s.blocks.back().map.emplace_back(sent, pressed);
        } else if (cols.size() == 2 && cols[0] == QLatin1String("P")) {
            s.pid = cols[1].trimmed();
        }
    }
    s.active = !s.blocks.empty() && writerAlive();
}

bool idMatches(const QString &pattern, const QString &id)
{
    if (pattern.endsWith(QLatin1Char('*'))) return id.startsWith(QStringView(pattern).chopped(1));
    return pattern == id;
}

QString normalizedAppId(QString id)
{
    if (id.isEmpty()) id = QGuiApplication::desktopFileName();
    if (id.isEmpty()) id = QCoreApplication::applicationName();
    id = id.toLower();
    if (id.endsWith(QLatin1String(".desktop"))) id.chop(8);
    return id;
}

// The pressed combo (Meta = ⌘, Ctrl = ⌃) for a sent one, or an invalid combination when ⌘ can't type it here.
QKeyCombination pressedFor(QKeyCombination sent, const Block *app, const Block *def)
{
    const Qt::KeyboardModifiers sm = sent.keyboardModifiers();
    // 1. a rule's target, exact or with extra held modifiers (⌘⇧← = Shift+Home): fewest extras wins, the app first
    const Qt::KeyboardModifiers extraMask = Qt::ShiftModifier | Qt::AltModifier | Qt::ControlModifier;
    for (const Block *b : {app, def}) {
        if (!b) continue;
        const QKeyCombination *best = nullptr;
        Qt::KeyboardModifiers bestExtra;
        int bestCount = 99;
        for (const auto &[to, from] : b->map) {
            const Qt::KeyboardModifiers tm = to.keyboardModifiers();
            if (to.key() != sent.key() || (sm & tm) != tm) continue;
            const Qt::KeyboardModifiers extra = sm & ~tm;
            if (extra & ~extraMask) continue;
            const int n = int(bool(extra & Qt::ShiftModifier)) + int(bool(extra & Qt::AltModifier)) + int(bool(extra & Qt::ControlModifier));
            if (n < bestCount) {
                best = &from;
                bestExtra = extra;
                bestCount = n;
            }
        }
        if (best) return QKeyCombination(best->keyboardModifiers() | bestExtra, best->key());
    }
    // 2. the generic rule: ⌘ + key = cmdAs + key (Ctrl; Ctrl+Shift in terminals); other held modifiers carry over
    const Qt::KeyboardModifiers cmdAs = app ? app->cmdAs : (def ? def->cmdAs : Qt::ControlModifier);
    if (cmdAs && (sm & cmdAs) == cmdAs) return QKeyCombination((sm & ~cmdAs) | Qt::MetaModifier, sent.key());
    // 3. no ⌘ involved: Ctrl here is the ⌃ key, Alt ⌥, Shift ⇧. A sent Meta can't be typed (⌘ is always remapped).
    if (sm & Qt::MetaModifier) return QKeyCombination();
    return sent;
}

QString keyGlyph(Qt::Key key)
{
    switch (key) {
    case Qt::Key_Backspace: return QString(QChar(0x232B));
    case Qt::Key_Delete: return QString(QChar(0x2326));
    case Qt::Key_Return:
    case Qt::Key_Enter: return QString(QChar(0x21A9));
    case Qt::Key_Escape: return QString(QChar(0x238B));
    case Qt::Key_Tab: return QString(QChar(0x21E5));
    case Qt::Key_Left: return QString(QChar(0x2190));
    case Qt::Key_Right: return QString(QChar(0x2192));
    case Qt::Key_Up: return QString(QChar(0x2191));
    case Qt::Key_Down: return QString(QChar(0x2193));
    case Qt::Key_PageUp: return QString(QChar(0x21DE));
    case Qt::Key_PageDown: return QString(QChar(0x21DF));
    case Qt::Key_Home: return QString(QChar(0x2196));
    case Qt::Key_End: return QString(QChar(0x2198));
    case Qt::Key_Space: return QStringLiteral("Space");
    default: return QKeySequence(key).toString(QKeySequence::NativeText);
    }
}

// Mac order: ⌃ ⌥ ⇧ ⌘ + key. Here Meta is the ⌘ key and Ctrl the ⌃ key.
QString macText(QKeyCombination pressed)
{
    const Qt::KeyboardModifiers m = pressed.keyboardModifiers();
    QString out;
    if (m & Qt::ControlModifier) out += QChar(0x2303);
    if (m & Qt::AltModifier) out += QChar(0x2325);
    if (m & Qt::ShiftModifier) out += QChar(0x21E7);
    if (m & Qt::MetaModifier) out += QChar(0x2318);
    return out + keyGlyph(pressed.key());
}
} // namespace

void setLabelsPathForTest(const QString &path)
{
    State &s = state();
    s.testPath = path;
    s.path.clear();
    s.mtime = QDateTime();
    s.size = -1;
    s.checked.invalidate();
}

QString shortcutLabel(const QString &text, const QString &appId)
{
    refresh();
    const State &s = state();
    if (!s.active) return text;
    const QString id = normalizedAppId(appId);
    const Block *def = nullptr;
    const Block *app = nullptr;
    for (const Block &b : s.blocks) {
        if (b.ids == QStringList{QStringLiteral("*")}) {
            if (!def) def = &b;
            continue;
        }
        if (!app && std::any_of(b.ids.cbegin(), b.ids.cend(), [&](const QString &p) { return idMatches(p, id); })) app = &b;
    }
    if (app && app->raw) return text; // games, VMs, remote desktops: ⌘ is plain Meta there
    const QKeySequence seq = QKeySequence::fromString(text, QKeySequence::NativeText);
    if (seq.isEmpty()) return text;
    QStringList parts;
    for (int i = 0; i < seq.count(); ++i) {
        const QKeyCombination pressed = pressedFor(seq[i], app, def);
        if (pressed.key() == Qt::Key_unknown) return text; // one part can't be typed with ⌘: keep the app's own text
        parts << macText(pressed);
    }
    return parts.join(QLatin1Char(' '));
}
} // namespace Skeuopear::MacKeys
