// SPDX-License-Identifier: GPL-3.0-or-later
#include "rules.h"

#include <QByteArray>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QJsonValue>
#include <QString>

#include <linux/input-event-codes.h>

#include <algorithm>
#include <utility>

namespace skk {
namespace {

struct Name {
    std::string_view name;
    uint16_t code;
};

// The first name listed for a code is its canonical spelling (keyName(), test output).
constexpr Name kNames[] = {
    {"a", KEY_A}, {"b", KEY_B}, {"c", KEY_C}, {"d", KEY_D}, {"e", KEY_E}, {"f", KEY_F}, {"g", KEY_G},
    {"h", KEY_H}, {"i", KEY_I}, {"j", KEY_J}, {"k", KEY_K}, {"l", KEY_L}, {"m", KEY_M}, {"n", KEY_N},
    {"o", KEY_O}, {"p", KEY_P}, {"q", KEY_Q}, {"r", KEY_R}, {"s", KEY_S}, {"t", KEY_T}, {"u", KEY_U},
    {"v", KEY_V}, {"w", KEY_W}, {"x", KEY_X}, {"y", KEY_Y}, {"z", KEY_Z},
    {"0", KEY_0}, {"1", KEY_1}, {"2", KEY_2}, {"3", KEY_3}, {"4", KEY_4}, {"5", KEY_5}, {"6", KEY_6},
    {"7", KEY_7}, {"8", KEY_8}, {"9", KEY_9},
    {"f1", KEY_F1}, {"f2", KEY_F2}, {"f3", KEY_F3}, {"f4", KEY_F4}, {"f5", KEY_F5}, {"f6", KEY_F6},
    {"f7", KEY_F7}, {"f8", KEY_F8}, {"f9", KEY_F9}, {"f10", KEY_F10}, {"f11", KEY_F11}, {"f12", KEY_F12},
    {"space", KEY_SPACE}, {"tab", KEY_TAB}, {"return", KEY_ENTER}, {"enter", KEY_ENTER},
    {"backspace", KEY_BACKSPACE}, {"delete", KEY_DELETE}, {"escape", KEY_ESC}, {"esc", KEY_ESC},
    {"insert", KEY_INSERT}, {"home", KEY_HOME}, {"end", KEY_END},
    {"pageup", KEY_PAGEUP}, {"pgup", KEY_PAGEUP}, {"pagedown", KEY_PAGEDOWN}, {"pgdown", KEY_PAGEDOWN},
    {"left", KEY_LEFT}, {"right", KEY_RIGHT}, {"up", KEY_UP}, {"down", KEY_DOWN},
    {"grave", KEY_GRAVE}, {"backquote", KEY_GRAVE}, {"minus", KEY_MINUS}, {"equal", KEY_EQUAL},
    {"leftbrace", KEY_LEFTBRACE}, {"rightbrace", KEY_RIGHTBRACE}, {"semicolon", KEY_SEMICOLON},
    {"apostrophe", KEY_APOSTROPHE}, {"backslash", KEY_BACKSLASH}, {"comma", KEY_COMMA},
    {"dot", KEY_DOT}, {"period", KEY_DOT}, {"slash", KEY_SLASH},
    {"print", KEY_SYSRQ}, {"sysrq", KEY_SYSRQ}, {"capslock", KEY_CAPSLOCK},
    {"leftctrl", KEY_LEFTCTRL}, {"rightctrl", KEY_RIGHTCTRL}, {"leftshift", KEY_LEFTSHIFT},
    {"rightshift", KEY_RIGHTSHIFT}, {"leftalt", KEY_LEFTALT}, {"rightalt", KEY_RIGHTALT},
    {"leftmeta", KEY_LEFTMETA}, {"rightmeta", KEY_RIGHTMETA},
};

constexpr uint8_t kKinds[] = {Ctrl, Shift, Alt, Super};

std::pair<uint16_t, uint16_t> codesOf(uint8_t kind)
{
    switch (kind) {
    case Ctrl: return {KEY_LEFTCTRL, KEY_RIGHTCTRL};
    case Shift: return {KEY_LEFTSHIFT, KEY_RIGHTSHIFT};
    case Alt: return {KEY_LEFTALT, KEY_RIGHTALT};
    default: return {KEY_LEFTMETA, KEY_RIGHTMETA};
    }
}

uint8_t kindOf(uint16_t code)
{
    switch (code) {
    case KEY_LEFTCTRL: case KEY_RIGHTCTRL: return Ctrl;
    case KEY_LEFTSHIFT: case KEY_RIGHTSHIFT: return Shift;
    case KEY_LEFTALT: case KEY_RIGHTALT: return Alt;
    case KEY_LEFTMETA: case KEY_RIGHTMETA: return Super;
    default: return 0;
    }
}

bool isCmd(uint16_t code) { return code == KEY_LEFTMETA || code == KEY_RIGHTMETA; }

std::string lower(std::string_view s)
{
    std::string r(s);
    for (char& c : r)
        if (c >= 'A' && c <= 'Z') c = char(c - 'A' + 'a');
    return r;
}

std::string_view trim(std::string_view s)
{
    while (!s.empty() && (s.front() == ' ' || s.front() == '\t')) s.remove_prefix(1);
    while (!s.empty() && (s.back() == ' ' || s.back() == '\t')) s.remove_suffix(1);
    return s;
}

std::vector<std::string_view> splitPlus(std::string_view s)
{
    std::vector<std::string_view> parts;
    size_t start = 0;
    for (;;) {
        const size_t p = s.find('+', start);
        parts.push_back(trim(s.substr(start, p == std::string_view::npos ? std::string_view::npos : p - start)));
        if (p == std::string_view::npos) break;
        start = p + 1;
    }
    return parts;
}

// One modifier word → bit, or 0. "Cmd"/"Meta"/"Super" are the same key (⌘ on the left side, Meta on the right).
uint8_t modWord(std::string_view word)
{
    const std::string w = lower(word);
    if (w == "cmd" || w == "command" || w == "meta" || w == "super" || w == "⌘") return Super;
    if (w == "ctrl" || w == "control" || w == "⌃") return Ctrl;
    if (w == "alt" || w == "option" || w == "opt" || w == "⌥") return Alt;
    if (w == "shift" || w == "⇧") return Shift;
    return 0;
}

bool idMatches(const std::string& pattern, const std::string& id)
{
    if (!pattern.empty() && pattern.back() == '*')
        return id.starts_with(std::string_view(pattern).substr(0, pattern.size() - 1));
    return pattern == id;
}

const Combo* findCombo(const ComboMap& map, uint8_t mods, uint16_t key)
{
    const auto it = map.find(comboKey(mods, key));
    return it == map.end() ? nullptr : &it->second;
}

bool parseMap(const QJsonValue& value, ComboMap& map, std::string* error)
{
    if (value.isUndefined() || value.isNull()) return true;
    if (!value.isObject()) {
        *error = "must be an object of \"Cmd+Key\": \"Target\"";
        return false;
    }
    const QJsonObject obj = value.toObject();
    for (auto it = obj.begin(); it != obj.end(); ++it) {
        const std::string fromText = it.key().toStdString();
        if (fromText.starts_with('_')) continue;  // "_comment" entries
        if (!it.value().isString()) {
            *error = "\"" + fromText + "\": target must be a string";
            return false;
        }
        std::string err;
        const auto from = parseCombo(fromText, true, &err);
        if (!from) {
            *error = "\"" + fromText + "\": " + err;
            return false;
        }
        const std::string toText = it.value().toString().toStdString();
        const auto to = parseCombo(toText, false, &err);
        if (!to) {
            *error = "\"" + fromText + "\" → \"" + toText + "\": " + err;
            return false;
        }
        map[comboKey(from->mods, from->key)] = *to;
    }
    return true;
}

}  // namespace

std::optional<uint16_t> keyFromName(std::string_view name)
{
    const std::string n = lower(trim(name));
    for (const Name& e : kNames)
        if (e.name == n) return e.code;
    return std::nullopt;
}

std::string keyName(uint16_t code)
{
    for (const Name& e : kNames)
        if (e.code == code) return std::string(e.name);
    return "key" + std::to_string(code);
}

std::string qtKeyName(uint16_t code)
{
    if (code >= KEY_Q && code <= KEY_P) return std::string(1, "QWERTYUIOP"[code - KEY_Q]);
    if (code >= KEY_A && code <= KEY_L) return std::string(1, "ASDFGHJKL"[code - KEY_A]);
    if (code >= KEY_Z && code <= KEY_M) return std::string(1, "ZXCVBNM"[code - KEY_Z]);
    if (code >= KEY_1 && code <= KEY_9) return std::string(1, char('1' + code - KEY_1));
    if (code >= KEY_F1 && code <= KEY_F10) return "F" + std::to_string(1 + code - KEY_F1);
    switch (code) {
    case KEY_0: return "0";
    case KEY_F11: return "F11";
    case KEY_F12: return "F12";
    case KEY_SPACE: return "Space";
    case KEY_TAB: return "Tab";
    case KEY_ENTER: return "Return";
    case KEY_BACKSPACE: return "Backspace";
    case KEY_DELETE: return "Del";
    case KEY_ESC: return "Esc";
    case KEY_INSERT: return "Ins";
    case KEY_HOME: return "Home";
    case KEY_END: return "End";
    case KEY_PAGEUP: return "PgUp";
    case KEY_PAGEDOWN: return "PgDown";
    case KEY_LEFT: return "Left";
    case KEY_RIGHT: return "Right";
    case KEY_UP: return "Up";
    case KEY_DOWN: return "Down";
    case KEY_GRAVE: return "`";
    case KEY_MINUS: return "-";
    case KEY_EQUAL: return "=";
    case KEY_LEFTBRACE: return "[";
    case KEY_RIGHTBRACE: return "]";
    case KEY_SEMICOLON: return ";";
    case KEY_APOSTROPHE: return "'";
    case KEY_BACKSLASH: return "\\";
    case KEY_COMMA: return ",";
    case KEY_DOT: return ".";
    case KEY_SLASH: return "/";
    case KEY_SYSRQ: return "Print";
    default: return {};
    }
}

std::string qtCombo(uint8_t mods, uint16_t key)
{
    const std::string k = qtKeyName(key);
    if (k.empty()) return {};
    std::string s;
    if (mods & Ctrl) s += "Ctrl+";
    if (mods & Alt) s += "Alt+";
    if (mods & Shift) s += "Shift+";
    if (mods & Super) s += "Meta+";
    return s + k;
}

std::string labelRules(const RuleSet& rules)
{
    auto modsText = [](uint8_t m) {
        std::string s;
        for (const auto& [bit, word] : {std::pair{Ctrl, "Ctrl"}, {Alt, "Alt"}, {Shift, "Shift"}, {Super, "Meta"}})
            if (m & bit) s += (s.empty() ? "" : "+") + std::string(word);
        return s;
    };
    auto block = [&](std::string ids, std::string cmdAs, const ComboMap* map) {
        std::string out = "A\t" + ids + "\t" + cmdAs + "\n";
        if (!map) return out;
        for (const auto& [from, to] : *map) {
            const std::string sent = qtCombo(to.mods, to.key);
            const std::string pressed = qtCombo(uint8_t(from >> 16), uint16_t(from & 0xffff));
            if (!sent.empty() && !pressed.empty()) out += "M\t" + sent + "\t" + pressed + "\n";
        }
        return out;
    };
    std::string out = "# skeuopear-keys labels v1 (see rules.h labelRules)\n";
    out += block("*", modsText(rules.cmdAs), &rules.map);
    for (const AppRules& a : rules.apps) {
        std::string ids;
        for (const std::string& id : a.ids) ids += (ids.empty() ? "" : " ") + id;
        if (ids.empty()) continue;
        out += a.raw ? block(ids, "raw", nullptr) : block(ids, modsText(a.cmdAs.value_or(rules.cmdAs)), &a.map);
    }
    return out;
}

std::string describe(const Events& events)
{
    std::string s;
    for (const KeyEvent& e : events) {
        if (!s.empty()) s += ' ';
        s += e.value == 1 ? '+' : e.value == 0 ? '-' : '~';
        s += keyName(e.code);
    }
    return s;
}

std::string normalizeAppId(std::string_view id)
{
    std::string r = lower(trim(id));
    constexpr std::string_view suffix = ".desktop";
    if (r.ends_with(suffix)) r.resize(r.size() - suffix.size());
    return r;
}

std::optional<uint8_t> parseMods(std::string_view text, std::string* error)
{
    uint8_t mods = 0;
    for (std::string_view word : splitPlus(text)) {
        const uint8_t m = modWord(word);
        if (!m) {
            if (error) *error = "\"" + std::string(word) + "\" is not a modifier (Ctrl, Shift, Alt, Meta)";
            return std::nullopt;
        }
        mods |= m;
    }
    return mods;
}

std::optional<Combo> parseCombo(std::string_view text, bool requireCmd, std::string* error)
{
    const auto parts = splitPlus(text);
    Combo c;
    for (size_t i = 0; i < parts.size(); ++i) {
        if (parts[i].empty()) {
            if (error) *error = "empty part (write Equal, not +)";
            return std::nullopt;
        }
        if (i + 1 < parts.size()) {
            const uint8_t m = modWord(parts[i]);
            if (!m) {
                if (error) *error = "\"" + std::string(parts[i]) + "\" is not a modifier";
                return std::nullopt;
            }
            c.mods |= m;
        } else {
            if (modWord(parts[i])) {
                if (error) *error = "missing the key after the modifiers";
                return std::nullopt;
            }
            const auto key = keyFromName(parts[i]);
            if (!key) {
                if (error) *error = "unknown key \"" + std::string(parts[i]) + "\"";
                return std::nullopt;
            }
            c.key = *key;
        }
    }
    if (requireCmd && !(c.mods & Super)) {
        if (error) *error = "a rule must start from Cmd (Ctrl, Alt and Shift alone always pass through)";
        return std::nullopt;
    }
    return c;
}

std::optional<RuleSet> parseRules(const QByteArray& json, std::string* error)
{
    std::string dummy;
    std::string& err = error ? *error : dummy;
    QJsonParseError pe;
    const QJsonDocument doc = QJsonDocument::fromJson(json, &pe);
    if (pe.error != QJsonParseError::NoError) {
        err = "JSON: " + pe.errorString().toStdString() + " at offset " + std::to_string(pe.offset);
        return std::nullopt;
    }
    if (!doc.isObject()) {
        err = "the top level must be an object";
        return std::nullopt;
    }
    const QJsonObject root = doc.object();
    RuleSet rs;
    std::string e;
    if (root.contains(QStringLiteral("cmdAs"))) {
        const auto m = parseMods(root.value(QStringLiteral("cmdAs")).toString().toStdString(), &e);
        if (!m) {
            err = "cmdAs: " + e;
            return std::nullopt;
        }
        rs.cmdAs = *m;
    }
    if (!parseMap(root.value(QStringLiteral("map")), rs.map, &e)) {
        err = "map: " + e;
        return std::nullopt;
    }
    const QJsonArray apps = root.value(QStringLiteral("apps")).toArray();
    for (qsizetype i = 0; i < apps.size(); ++i) {
        const QJsonObject o = apps.at(i).toObject();
        AppRules a;
        a.name = o.value(QStringLiteral("name")).toString().toStdString();
        const std::string where = "apps[" + std::to_string(i) + "] (" + a.name + "): ";
        for (const QJsonValue& id : o.value(QStringLiteral("ids")).toArray())
            if (const std::string n = normalizeAppId(id.toString().toStdString()); !n.empty()) a.ids.push_back(n);
        if (a.ids.empty()) {
            err = where + "\"ids\" must list at least one desktop-file id";
            return std::nullopt;
        }
        if (o.contains(QStringLiteral("cmdAs"))) {
            const auto m = parseMods(o.value(QStringLiteral("cmdAs")).toString().toStdString(), &e);
            if (!m) {
                err = where + "cmdAs: " + e;
                return std::nullopt;
            }
            a.cmdAs = *m;
        }
        a.raw = o.value(QStringLiteral("raw")).toBool(false);
        if (!parseMap(o.value(QStringLiteral("map")), a.map, &e)) {
            err = where + "map: " + e;
            return std::nullopt;
        }
        rs.apps.push_back(std::move(a));
    }
    return rs;
}

// ---- Engine ----------------------------------------------------------------------------------------------------

Engine::Engine(RuleSet rules) : rules_(std::move(rules)) {}

void Engine::setRules(RuleSet rules) { rules_ = std::move(rules); }

void Engine::setFocus(std::string_view appId) { focus_ = normalizeAppId(appId); }

const AppRules* Engine::app() const
{
    if (focus_.empty()) return nullptr;
    for (const AppRules& a : rules_.apps)
        for (const std::string& id : a.ids)
            if (idMatches(id, focus_)) return &a;
    return nullptr;
}

bool Engine::cmdHeld() const { return physDown_.count(KEY_LEFTMETA) || physDown_.count(KEY_RIGHTMETA); }

uint8_t Engine::physMods() const
{
    uint8_t m = 0;
    for (uint16_t c : physDown_)
        if (const uint8_t k = kindOf(c); k && k != Super) m |= k;
    return m;
}

void Engine::press(uint16_t code, Events& out)
{
    if (outDown_.count(code)) out.push_back({code, 0});  // never two presses in a row on the virtual keyboard
    out.push_back({code, 1});
    outDown_.insert(code);
}

void Engine::release(uint16_t code, Events& out)
{
    if (outDown_.erase(code)) out.push_back({code, 0});
}

void Engine::syncMods(uint8_t desired, Events& out)
{
    for (uint8_t k : kKinds) {
        if (desired & k) continue;
        const auto [left, right] = codesOf(k);
        release(left, out);
        release(right, out);
    }
    for (uint8_t k : kKinds) {
        if (!(desired & k)) continue;
        const auto [left, right] = codesOf(k);
        if (outDown_.count(left) || outDown_.count(right)) continue;
        // Keep the physical side when the user holds it (Right Alt can be AltGr); synthetic modifiers are left-hand.
        const bool useRight = k != Super && physDown_.count(right) && !physDown_.count(left);
        press(useRight ? right : left, out);
    }
}

Combo Engine::lookup(uint8_t heldMods, uint16_t key) const
{
    const AppRules* a = app();
    if (a)
        if (const Combo* c = findCombo(a->map, heldMods, key)) return *c;
    if (const Combo* c = findCombo(rules_.map, heldMods, key)) return *c;
    const uint8_t extras = heldMods & uint8_t(~Super);
    if (extras) {
        if (a)
            if (const Combo* c = findCombo(a->map, Super, key)) return {uint8_t(c->mods | extras), c->key};
        if (const Combo* c = findCombo(rules_.map, Super, key)) return {uint8_t(c->mods | extras), c->key};
    }
    const uint8_t base = (a && a->cmdAs) ? *a->cmdAs : rules_.cmdAs;
    return {uint8_t(base | extras), key};
}

Events Engine::releaseAll()
{
    Events out;
    for (uint16_t c : outDown_)
        if (!kindOf(c)) out.push_back({c, 0});
    for (uint16_t c : outDown_)
        if (kindOf(c)) out.push_back({c, 0});
    outDown_.clear();
    physDown_.clear();
    rawCmd_.clear();
    keyMap_.clear();
    return out;
}

Events Engine::setEnabled(bool on)
{
    if (on == enabled_) return {};
    Events out = releaseAll();
    enabled_ = on;
    return out;
}

Events Engine::feed(uint16_t code, int32_t value)
{
    Events out;
    if (value < 0 || value > 2) return out;

    if (!enabled_) {  // the switch is off: everything passes through, only keeping the virtual keyboard consistent
        if (value == 1) press(code, out);
        else if (value == 2) { if (outDown_.count(code)) out.push_back({code, 2}); }
        else release(code, out);
        return out;
    }

    // Repeat/release of a key we never saw pressed (held across a flip, a reset or our start): already released.
    if (value != 1 && !physDown_.count(code)) return out;

    const AppRules* a = app();
    const bool raw = a && a->raw;

    if (isCmd(code)) {
        if (value == 1) {
            physDown_.insert(code);
            if (raw) {
                rawCmd_.insert(code);
                press(code, out);
            }
        } else if (value == 2) {
            if (rawCmd_.count(code) && outDown_.count(code)) out.push_back({code, 2});
        } else {
            physDown_.erase(code);
            if (rawCmd_.erase(code)) release(code, out);
            if (!cmdHeld()) syncMods(physMods(), out);  // drop the combo's modifiers, restore the held ones
        }
        return out;
    }

    if (kindOf(code)) {  // Ctrl, Shift, Alt: always pass through ("Mac Control", ⌥, ⇧)
        if (value == 1) {
            physDown_.insert(code);
            if (!outDown_.count(code)) press(code, out);
        } else if (value == 2) {
            if (outDown_.count(code)) out.push_back({code, 2});
        } else {
            physDown_.erase(code);
            release(code, out);
        }
        return out;
    }

    if (value == 1) {
        if (const auto it = keyMap_.find(code); it != keyMap_.end()) {  // pressed twice (two keyboards)
            release(it->second, out);
            keyMap_.erase(it);
        }
        physDown_.insert(code);
        if (cmdHeld() && !raw) {
            const Combo c = lookup(uint8_t(physMods() | Super), code);
            syncMods(c.mods, out);
            press(c.key, out);
            keyMap_[code] = c.key;
        } else {
            press(code, out);
            keyMap_[code] = code;
        }
    } else if (value == 2) {
        if (const auto it = keyMap_.find(code); it != keyMap_.end() && outDown_.count(it->second))
            out.push_back({it->second, 2});
    } else {
        physDown_.erase(code);
        if (const auto it = keyMap_.find(code); it != keyMap_.end()) {
            release(it->second, out);
            keyMap_.erase(it);
        }
    }
    return out;
}

}  // namespace skk
