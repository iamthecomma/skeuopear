// SPDX-License-Identifier: GPL-3.0-or-later
// skeuopear-keys rules: PURE logic, no I/O. A state machine fed with physical key events (Linux keycode, value
// 0 release / 1 press / 2 auto-repeat) plus the focused app's desktop-file id; it returns the key events to write to
// the virtual keyboard. The device layer (main.cpp) adds a SYN_REPORT after each event.
//
// Model: ⌘ (KEY_LEFTMETA / KEY_RIGHTMETA) is never forwarded by itself. When a key is pressed while ⌘ is held, the
// combo is looked up (app exact → default exact → app "⌘+key" + extra held modifiers → default "⌘+key" + extras →
// generic: ⌘ becomes the app's cmdAs, Ctrl by default, Ctrl+Shift in terminals) and the output modifiers are synced to
// the combo. They stay down until ⌘ is released (so ⌘Tab Tab Tab is one Alt+Tab session), then they are synced back
// to the physically held Ctrl/Shift/Alt. Ctrl, Shift and Alt themselves always pass through. A lone ⌘ tap emits
// nothing. Every output key remembers what it was pressed as, so its repeat and release follow it across focus
// changes and rule reloads. The switch (setEnabled) releases everything the engine pressed; keys still physically held
// at that moment are "stale" and their later repeat/release events are dropped.
#pragma once

#include <cstdint>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <string_view>
#include <vector>

class QByteArray;

namespace skk {

struct KeyEvent {
    uint16_t code = 0;
    int32_t value = 0;  // 0 release, 1 press, 2 repeat
    friend bool operator==(const KeyEvent&, const KeyEvent&) = default;
};
using Events = std::vector<KeyEvent>;

// Modifier bits. In a rule's left side Super means the physical ⌘ key; on the right side it means "send Meta".
enum Mod : uint8_t { Ctrl = 1, Shift = 2, Alt = 4, Super = 8 };

struct Combo {
    uint8_t mods = 0;
    uint16_t key = 0;
    friend bool operator==(const Combo&, const Combo&) = default;
};

inline uint32_t comboKey(uint8_t mods, uint16_t key) { return (uint32_t(mods) << 16) | key; }
using ComboMap = std::map<uint32_t, Combo>;  // comboKey(from) → to

struct AppRules {
    std::string name;               // label only
    std::vector<std::string> ids;   // normalised desktop-file ids; a trailing '*' is a prefix match
    std::optional<uint8_t> cmdAs;   // what a plain ⌘ becomes in this app (default: RuleSet::cmdAs)
    bool raw = false;               // games, VMs, remote desktops: ⌘ passes through as Meta, nothing is remapped
    ComboMap map;
};

struct RuleSet {
    uint8_t cmdAs = Ctrl;
    ComboMap map;
    std::vector<AppRules> apps;  // first match wins
};

// Parsing (data, not I/O): data/rules.json → RuleSet. On error returns nullopt and fills *error.
std::optional<RuleSet> parseRules(const QByteArray& json, std::string* error = nullptr);
// "Cmd+Shift+Z" → {Super|Shift, KEY_Z}. requireCmd: the combo must contain Cmd (left side of every rule).
std::optional<Combo> parseCombo(std::string_view text, bool requireCmd, std::string* error = nullptr);
std::optional<uint8_t> parseMods(std::string_view text, std::string* error = nullptr);
std::optional<uint16_t> keyFromName(std::string_view name);  // case-insensitive; "c", "space", "leftmeta", …
std::string keyName(uint16_t code);                          // canonical lower-case name, or "key<code>"
std::string describe(const Events& events);                  // "+leftctrl +c -c -leftctrl" (~ = repeat)
std::string normalizeAppId(std::string_view id);              // lower-case, without ".desktop"
std::string qtKeyName(uint16_t code);                        // Qt PortableText key name ("C", "PgDown", ","), "" = none
std::string qtCombo(uint8_t mods, uint16_t key);             // "Ctrl+Shift+," (Super = Meta); "" if the key has no Qt name

// The label file (labels v1) the widget style reads while ⌘ is remapped, so menus show what the user PRESSES:
//   A <tab> <ids space-separated | *> <tab> <cmdAs as "Ctrl+Shift" | raw>     one block per app rule set, default "*" first
//   M <tab> <sent, Qt PortableText> <tab> <pressed, Qt PortableText: Meta = the ⌘ key, Ctrl = the ⌃ key>
// Pure (no I/O): the daemon adds a "P <tab> <pid>" line and writes it to $XDG_RUNTIME_DIR/skeuopear-keys/labels.
std::string labelRules(const RuleSet& rules);

class Engine {
public:
    explicit Engine(RuleSet rules = {});

    void setRules(RuleSet rules);        // live reload; keys already down keep their mapping
    void setFocus(std::string_view appId);
    const std::string& focus() const { return focus_; }

    bool enabled() const { return enabled_; }
    Events setEnabled(bool on);          // flipping releases everything we pressed
    Events feed(uint16_t code, int32_t value);
    Events releaseAll();                 // device removed / shutdown: release everything, forget held keys

    // The combo a key becomes while ⌘ is held with `heldMods` (must include Super), in the focused app.
    Combo lookup(uint8_t heldMods, uint16_t key) const;

private:
    const AppRules* app() const;
    bool cmdHeld() const;
    uint8_t physMods() const;  // physically held Ctrl/Shift/Alt (never Super)
    void press(uint16_t code, Events& out);
    void release(uint16_t code, Events& out);
    void syncMods(uint8_t desired, Events& out);

    RuleSet rules_;
    std::string focus_;
    bool enabled_ = true;
    std::set<uint16_t> physDown_;              // physical keys we saw pressed (since the last flip/reset)
    std::set<uint16_t> outDown_;               // keys currently down on the virtual keyboard
    std::set<uint16_t> rawCmd_;                // ⌘ keys forwarded as Meta because a raw app had the focus
    std::map<uint16_t, uint16_t> keyMap_;      // physical key → output key it was pressed as
};

}  // namespace skk
