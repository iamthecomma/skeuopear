// SPDX-License-Identifier: GPL-3.0-or-later
// test_rules: the evidence for src/rules.cpp. Loads the shipped data/rules.json and plays key sequences through the
// engine. Prints PASS/FAIL per case; the exit code is the number of failures. No devices, no D-Bus.
//
// Step language: "+key" press, "-key" release, "~key" auto-repeat, "@app.id" focus change ("@" alone = no app),
// "!off" / "!on" flip the switch, "!reset" = device removed (releaseAll). Key names: see kNames in rules.cpp
// (leftmeta = ⌘, leftctrl = ⌃, leftalt = ⌥, leftshift = ⇧). Expected output uses the same +/-/~ notation.
#include "rules.h"

#include <QByteArray>
#include <QFile>

#include <linux/input-event-codes.h>

#include <cstdio>
#include <cstdlib>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <vector>

#ifndef SKK_RULES_JSON
#error "SKK_RULES_JSON (path of data/rules.json) must be defined by CMake"
#endif

namespace {

int g_failures = 0;
int g_cases = 0;

void report(const std::string& name, bool ok, const std::string& detail = {})
{
    ++g_cases;
    if (ok) {
        std::printf("PASS  %s\n", name.c_str());
    } else {
        ++g_failures;
        std::printf("FAIL  %s\n%s", name.c_str(), detail.c_str());
    }
}

std::vector<std::string> words(const std::string& s)
{
    std::istringstream in(s);
    std::vector<std::string> w;
    for (std::string t; in >> t;) w.push_back(t);
    return w;
}

// Plays `steps` on a fresh engine; returns false (and sets *bad) on a malformed step.
bool play(const skk::RuleSet& rules, const std::string& steps, skk::Events* out, std::string* bad)
{
    skk::Engine e(rules);
    for (const std::string& w : words(steps)) {
        skk::Events got;
        if (w[0] == '@') {
            e.setFocus(w.substr(1));
        } else if (w == "!off" || w == "!on") {
            got = e.setEnabled(w == "!on");
        } else if (w == "!reset") {
            got = e.releaseAll();
        } else if (w[0] == '+' || w[0] == '-' || w[0] == '~') {
            const auto code = skk::keyFromName(w.substr(1));
            if (!code) {
                *bad = w;
                return false;
            }
            got = e.feed(*code, w[0] == '+' ? 1 : w[0] == '-' ? 0 : 2);
        } else {
            *bad = w;
            return false;
        }
        out->insert(out->end(), got.begin(), got.end());
    }
    return true;
}

struct Case {
    const char* name;
    const char* steps;
    const char* expect;
};

// clang-format off
const Case kCases[] = {
    // ⌘ acts as Ctrl in ordinary apps
    {"Brave: ⌘C = Ctrl+C (copy)",                 "@brave-browser +leftmeta +c -c -leftmeta",  "+leftctrl +c -c -leftctrl"},
    {"Brave: ⌘V = Ctrl+V (paste)",                "@brave-browser +leftmeta +v -v -leftmeta",  "+leftctrl +v -v -leftctrl"},
    {"Brave: ⌘Q = Ctrl+Q (quit)",                 "@brave-browser +leftmeta +q -q -leftmeta",  "+leftctrl +q -q -leftctrl"},
    {"Brave: ⌘W = Ctrl+W (close tab)",            "@brave-browser +leftmeta +w -w -leftmeta",  "+leftctrl +w -w -leftctrl"},
    {"Brave: ⌘T = Ctrl+T (new tab)",              "@brave-browser +leftmeta +t -t -leftmeta",  "+leftctrl +t -t -leftctrl"},
    {"Brave: ⌘Z = Ctrl+Z (undo)",                 "@brave-browser +leftmeta +z -z -leftmeta",  "+leftctrl +z -z -leftctrl"},
    {"Brave: ⌘⇧Z = Ctrl+Shift+Z (redo, extra ⇧ carries over)",
        "@brave-browser +leftmeta +leftshift +z -z -leftshift -leftmeta", "+leftshift +leftctrl +z -z -leftshift -leftctrl"},
    {"Brave: ⌘C then ⌘V in one ⌘ hold keeps one Ctrl down",
        "@brave-browser +leftmeta +c -c +v -v -leftmeta", "+leftctrl +c -c +v -v -leftctrl"},
    {"Brave: ⌘⌫ = Ctrl+Backspace (generic rule)", "@brave-browser +leftmeta +backspace -backspace -leftmeta", "+leftctrl +backspace -backspace -leftctrl"},
    {"Brave: ⌘← = Home",                          "@brave-browser +leftmeta +left -left -leftmeta", "+home -home"},
    {"Brave: ⌘⇧← = Shift+Home (select to line start)",
        "@brave-browser +leftmeta +leftshift +left -left -leftshift -leftmeta", "+leftshift +home -home -leftshift"},
    {"No app focused: default rules (⌘C = Ctrl+C)", "@ +leftmeta +c -c -leftmeta", "+leftctrl +c -c -leftctrl"},
    {"Right ⌘ works like left ⌘",                  "@brave-browser +rightmeta +c -c -rightmeta", "+leftctrl +c -c -leftctrl"},
    {"Ctrl stays Mac Control: Ctrl+A passes",     "@brave-browser +leftctrl +a -a -leftctrl", "+leftctrl +a -a -leftctrl"},
    {"⌥ = Alt passes (Alt+F)",                    "@brave-browser +leftalt +f -f -leftalt",   "+leftalt +f -f -leftalt"},
    {"AltGr (right ⌥) passes as itself",          "@brave-browser +rightalt +e -e -rightalt", "+rightalt +e -e -rightalt"},

    // terminals keep Ctrl semantics
    {"Konsole: ⌘C = Ctrl+Shift+C (copy)",         "@org.kde.konsole +leftmeta +c -c -leftmeta", "+leftctrl +leftshift +c -c -leftctrl -leftshift"},
    {"Konsole: ⌘V = Ctrl+Shift+V (paste)",        "@org.kde.konsole +leftmeta +v -v -leftmeta", "+leftctrl +leftshift +v -v -leftctrl -leftshift"},
    {"Konsole: plain Ctrl+C stays Ctrl+C (interrupt)", "@org.kde.konsole +leftctrl +c -c -leftctrl", "+leftctrl +c -c -leftctrl"},
    {"Konsole: ⌘T = Ctrl+Shift+T (new tab)",      "@org.kde.konsole +leftmeta +t -t -leftmeta", "+leftctrl +leftshift +t -t -leftctrl -leftshift"},
    {"Konsole: ⌘Q = Ctrl+Shift+Q (never Ctrl+Q = XOFF)", "@org.kde.konsole +leftmeta +q -q -leftmeta", "+leftctrl +leftshift +q -q -leftctrl -leftshift"},
    {"Konsole: ⌘⌫ = Ctrl+U (kill to line start)", "@org.kde.konsole +leftmeta +backspace -backspace -leftmeta", "+leftctrl +u -u -leftctrl"},
    {"Konsole: ⌘= = Ctrl+= (zoom, no Shift)",     "@org.kde.konsole +leftmeta +equal -equal -leftmeta", "+leftctrl +equal -equal -leftctrl"},
    {"Konsole: ⌘1 = Alt+1 (tab 1)",               "@org.kde.konsole +leftmeta +1 -1 -leftmeta", "+leftalt +1 -1 -leftalt"},
    {"Konsole: physical ⌃ + ⌘C = Ctrl+Shift+C, ⌃ restored after",
        "@org.kde.konsole +leftctrl +leftmeta +c -c -leftmeta -leftctrl", "+leftctrl +leftshift +c -c -leftshift -leftctrl"},
    {"App id is case/suffix-insensitive (org.kde.Konsole.desktop)",
        "@org.kde.Konsole.desktop +leftmeta +c -c -leftmeta", "+leftctrl +leftshift +c -c -leftctrl -leftshift"},
    {"Other terminal (kitty) gets the terminal rule", "@kitty +leftmeta +v -v -leftmeta", "+leftctrl +leftshift +v -v -leftctrl -leftshift"},

    // system combos
    {"⌘Space reaches Plasma as Meta+Space (Spotlight)", "@brave-browser +leftmeta +space -space -leftmeta", "+leftmeta +space -space -leftmeta"},
    {"⌘Space in Konsole is Meta+Space too (default exact beats terminal cmdAs)",
        "@org.kde.konsole +leftmeta +space -space -leftmeta", "+leftmeta +space -space -leftmeta"},
    {"⌘Tab Tab Tab = one Alt+Tab session (Alt held until ⌘ up)",
        "@brave-browser +leftmeta +tab -tab +tab -tab +tab -tab -leftmeta", "+leftalt +tab -tab +tab -tab +tab -tab -leftalt"},
    {"⌘Tab then ⇧ = Alt+Shift+Tab (walk back)",
        "@brave-browser +leftmeta +tab -tab +leftshift +tab -tab -leftshift -leftmeta",
        "+leftalt +tab -tab +leftshift +tab -tab -leftshift -leftalt"},
    {"⌘Tab in Konsole is Alt+Tab (not Ctrl+Shift+Tab)", "@org.kde.konsole +leftmeta +tab -tab -leftmeta", "+leftalt +tab -tab -leftalt"},
    {"⌘` = Alt+` (windows of the same app)",      "@brave-browser +leftmeta +grave -grave -leftmeta", "+leftalt +grave -grave -leftalt"},
    {"⌘M = Meta+PageDown (minimise)",             "@brave-browser +leftmeta +m -m -leftmeta", "+leftmeta +pagedown -pagedown -leftmeta"},
    {"⌘⌃Q = Meta+L (lock; held ⌃ is dropped, then restored)",
        "@brave-browser +leftctrl +leftmeta +q -q -leftmeta -leftctrl",
        "+leftctrl -leftctrl +leftmeta +l -l -leftmeta +leftctrl -leftctrl"},
    {"⌘⇧3 in Konsole = Shift+Print (default exact beats terminal ⌘3)",
        "@org.kde.konsole +leftmeta +leftshift +3 -3 -leftshift -leftmeta", "+leftshift +print -print -leftshift"},

    // Dolphin
    {"Dolphin: ⌘⌫ = Delete (Move to Trash)",      "@org.kde.dolphin +leftmeta +backspace -backspace -leftmeta", "+delete -delete"},
    {"Dolphin: ⌘↑ = Alt+Up (parent folder; app beats default ⌘↑)", "@org.kde.dolphin +leftmeta +up -up -leftmeta", "+leftalt +up -up -leftalt"},
    {"Dolphin: ⌘C = Ctrl+C (copy files)",         "@org.kde.dolphin +leftmeta +c -c -leftmeta", "+leftctrl +c -c -leftctrl"},

    // lone ⌘
    {"Lone ⌘ tap emits nothing",                  "@brave-browser +leftmeta -leftmeta", ""},
    {"Lone ⌘ held with auto-repeat emits nothing", "@brave-browser +rightmeta ~rightmeta ~rightmeta -rightmeta", ""},
    {"Lone ⌘ tap while ⌃ held: only ⌃ is seen",   "@brave-browser +leftctrl +leftmeta -leftmeta -leftctrl", "+leftctrl -leftctrl"},
    {"Both ⌘ keys: releasing one keeps ⌘ held",   "@brave-browser +leftmeta +rightmeta -leftmeta +c -c -rightmeta", "+leftctrl +c -c -leftctrl"},

    // auto-repeat
    {"Repeat: ⌘Z held repeats Ctrl+Z",            "@brave-browser +leftmeta +z ~z ~z -z -leftmeta", "+leftctrl +z ~z ~z -z -leftctrl"},
    {"Repeat: Dolphin ⌘⌫ held repeats Delete",    "@org.kde.dolphin +leftmeta +backspace ~backspace -backspace -leftmeta", "+delete ~delete -delete"},
    {"Repeat: held Shift repeat passes",          "@brave-browser +leftshift ~leftshift -leftshift", "+leftshift ~leftshift -leftshift"},
    {"Repeat/release of a key never seen pressed is dropped", "@brave-browser ~a -a", ""},

    // modifier held while focus changes
    {"Focus Brave→Konsole while ⌘ held: ⌘V adds Shift",
        "@brave-browser +leftmeta +c -c @org.kde.konsole +v -v -leftmeta",
        "+leftctrl +c -c +leftshift +v -v -leftctrl -leftshift"},
    {"Focus Konsole→Brave while ⌘ held: ⌘V drops Shift",
        "@org.kde.konsole +leftmeta +c -c @brave-browser +v -v -leftmeta",
        "+leftctrl +leftshift +c -c -leftshift +v -v -leftctrl"},
    {"Key held across focus change releases what it pressed (Delete)",
        "@org.kde.dolphin +leftmeta +backspace @brave-browser ~backspace -backspace -leftmeta", "+delete ~delete -delete"},
    {"⌘ released before the key: Ctrl up, then the key",
        "@brave-browser +leftmeta +c -leftmeta -c", "+leftctrl +c -leftctrl -c"},

    // the switch
    {"Switch off = everything passes (⌘ is Meta again)", "@brave-browser !off +leftmeta +c -c -leftmeta", "+leftmeta +c -c -leftmeta"},
    {"Switch off in Konsole: Ctrl+C still Ctrl+C", "@org.kde.konsole !off +leftctrl +c -c -leftctrl", "+leftctrl +c -c -leftctrl"},
    {"Switch flips off while ⌘C held: release what we pressed, drop stale releases",
        "@brave-browser +leftmeta +c !off -c -leftmeta", "+leftctrl +c -c -leftctrl"},
    {"Switch flips on while Meta held (passthrough): Meta released, new ⌘C remapped",
        "@brave-browser !off +leftmeta !on -leftmeta +leftmeta +c -c -leftmeta", "+leftmeta -leftmeta +leftctrl +c -c -leftctrl"},
    {"Switch flips while Shift held: Shift released once, stale release dropped",
        "@brave-browser +leftshift !off -leftshift", "+leftshift -leftshift"},
    {"Switch on→on is a no-op",                   "@brave-browser +a !on -a", "+a -a"},
    {"Device removed mid-combo (!reset) releases everything",
        "@brave-browser +leftmeta +c !reset -c -leftmeta", "+leftctrl +c -c -leftctrl"},

    // raw apps
    {"Raw app (game): ⌘ passes as Meta, nothing remapped", "@steam_app_570 +leftmeta +c -c -leftmeta", "+leftmeta +c -c -leftmeta"},
    {"Raw app: lone ⌘ tap reaches Plasma",        "@steam_app_570 +leftmeta -leftmeta", "+leftmeta -leftmeta"},
    {"Raw → normal focus change mid-hold (known wart: leaks one Meta tap)",
        "@steam_app_570 +leftmeta @brave-browser +c -c -leftmeta", "+leftmeta -leftmeta +leftctrl +c -c -leftctrl"},
};
// clang-format on

// Random sequences: the virtual keyboard must never see a release/repeat of a key that is up, and once every
// physical key is up again nothing may be left down (no stuck keys), whatever the focus changes and flips.
void propertyNoStuckKeys(const skk::RuleSet& rules)
{
    const std::vector<std::string> keyNames = {"leftmeta", "rightmeta", "leftctrl", "leftshift", "rightshift", "leftalt",
                                               "rightalt", "c", "v", "q", "tab", "space", "backspace", "left", "up",
                                               "3", "1", "z", "m"};
    const std::vector<std::string> apps = {"brave-browser", "org.kde.konsole", "org.kde.dolphin", "steam_app_1", ""};
    std::mt19937 rng(20261215);
    std::string detail;
    for (int run = 0; run < 200 && detail.empty(); ++run) {
        skk::Engine e(rules);
        std::set<uint16_t> phys, out;
        auto apply = [&](const skk::Events& evs, const std::string& step) {
            for (const auto& ev : evs) {
                const bool down = out.count(ev.code);
                if ((ev.value == 0 || ev.value == 2) && !down)
                    detail = "  run " + std::to_string(run) + " step " + step + ": " + skk::describe({ev}) + " while up\n";
                if (ev.value == 1 && down)
                    detail = "  run " + std::to_string(run) + " step " + step + ": double press " + skk::describe({ev}) + "\n";
                if (ev.value == 1) out.insert(ev.code);
                if (ev.value == 0) out.erase(ev.code);
            }
        };
        for (int i = 0; i < 400 && detail.empty(); ++i) {
            const int r = int(rng() % 100);
            if (r < 4) {
                e.setFocus(apps[rng() % apps.size()]);
            } else if (r < 6) {
                apply(e.setEnabled(rng() % 2), "flip");
            } else if (r < 7) {
                apply(e.releaseAll(), "reset");
            } else {
                const uint16_t code = *skk::keyFromName(keyNames[rng() % keyNames.size()]);
                int value;
                if (!phys.count(code)) value = 1;
                else value = (rng() % 3 == 0) ? 2 : 0;
                if (value == 1) phys.insert(code);
                if (value == 0) phys.erase(code);
                apply(e.feed(code, value), skk::describe({{code, value}}));
            }
        }
        for (uint16_t code : std::set<uint16_t>(phys)) apply(e.feed(code, 0), "final " + skk::keyName(code));
        if (detail.empty() && !out.empty()) {
            skk::Events left;
            for (uint16_t c : out) left.push_back({c, 1});
            detail = "  run " + std::to_string(run) + ": stuck after all keys up: " + skk::describe(left) + "\n";
        }
    }
    report("Property: 200 random runs × 400 steps, no orphan release/repeat, no stuck key", detail.empty(), detail);
}

}  // namespace

int main()
{
    QFile f(QStringLiteral(SKK_RULES_JSON));
    std::string err;
    std::optional<skk::RuleSet> rules;
    if (f.open(QIODevice::ReadOnly)) rules = skk::parseRules(f.readAll(), &err);
    else err = "cannot open " SKK_RULES_JSON;
    report("data/rules.json loads", rules.has_value(), "  " + err + "\n");
    if (!rules) {
        std::printf("\n%d of %d failed (rules did not load; nothing else can run)\n", g_failures, g_cases);
        return g_failures;
    }

    for (const Case& c : kCases) {
        skk::Events out;
        std::string bad;
        if (!play(*rules, c.steps, &out, &bad)) {
            report(c.name, false, "  bad step \"" + bad + "\" in the test table\n");
            continue;
        }
        const std::string got = skk::describe(out);
        std::string want;
        for (const std::string& w : words(c.expect)) want += (want.empty() ? "" : " ") + w;
        report(c.name, got == want,
               "  steps: " + std::string(c.steps) + "\n  want:  " + want + "\n  got:   " + got + "\n");
    }

    // Rule parsing and lookup.
    std::string e;
    report("Parser rejects a rule without ⌘ (Ctrl+C → …)",
           !skk::parseRules(R"({"map":{"Ctrl+C":"Ctrl+V"}})", &e), "  accepted\n");
    report("Parser rejects an unknown key name", !skk::parseRules(R"({"map":{"Cmd+Foo":"Ctrl+C"}})", &e), "  accepted\n");
    report("Parser rejects a combo without a key (Cmd+Shift)",
           !skk::parseRules(R"({"map":{"Cmd+Shift":"Ctrl+C"}})", &e), "  accepted\n");
    report("Parser rejects an app without ids", !skk::parseRules(R"({"apps":[{"name":"x","map":{}}]})", &e), "  accepted\n");
    report("Parser rejects broken JSON", !skk::parseRules("{\"map\": ", &e), "  accepted\n");
    report("Parser accepts the ⌘ ⌥ ⌃ ⇧ symbols", skk::parseCombo("⌘+⇧+Z", true) == skk::Combo{skk::Super | skk::Shift, KEY_Z},
           "  ⌘+⇧+Z did not parse to Super|Shift+Z\n");
    {
        skk::Engine bare;  // empty rule set: the generic rule alone
        skk::Events out = bare.feed(KEY_LEFTMETA, 1);
        for (auto ev : {skk::KeyEvent{KEY_C, 1}, skk::KeyEvent{KEY_C, 0}, skk::KeyEvent{KEY_LEFTMETA, 0}}) {
            const auto more = bare.feed(ev.code, ev.value);
            out.insert(out.end(), more.begin(), more.end());
        }
        report("Empty rule set: ⌘C = Ctrl+C (generic cmdAs)", skk::describe(out) == "+leftctrl +c -c -leftctrl",
               "  got: " + skk::describe(out) + "\n");
    }
    {
        skk::Engine eng(*rules);
        eng.setFocus("org.kde.konsole");
        const skk::Combo c = eng.lookup(skk::Super | skk::Shift, KEY_T);
        report("lookup: Konsole ⌘⇧T = Ctrl+Shift+T", c == skk::Combo{skk::Ctrl | skk::Shift, KEY_T}, "  wrong combo\n");
    }

    {
        // KEYS1: the label file the widget style reads (menus show what is pressed, per app).
        const std::string l = skk::labelRules(*rules);
        if (const char* out = std::getenv("SKK_LABELS_OUT")) {  // fixture for style/tests/mackeys
            if (FILE* f = std::fopen(out, "w")) {
                std::fputs((l + "P\t1\n").c_str(), f);
                std::fclose(f);
            }
        }
        auto has = [&](const std::string& line) { return l.find(line + "\n") != std::string::npos; };
        report("labels: default block first, cmdAs Ctrl", l.find("\nA\t*\tCtrl\n") != std::string::npos
               && l.find("\nA\t*\t") < l.find("\nA\torg.kde.konsole"), "  got:\n" + l);
        report("labels: Configure (Ctrl+Shift+,) is ⌘,", has("M\tCtrl+Shift+,\tMeta+,"), "  got:\n" + l);
        report("labels: Konsole block is Ctrl+Shift, Alt+1 is ⌘1",
               l.find("org.kde.konsole") != std::string::npos && l.find("\tCtrl+Shift\nM\t") != std::string::npos
                   && has("M\tAlt+1\tMeta+1"), "  got:\n" + l);
        report("labels: Dolphin Delete is ⌘⌫", has("M\tDel\tMeta+Backspace"), "  got:\n" + l);
        report("labels: raw apps say raw, no map", l.find("steam_app_*") != std::string::npos
               && l.find("\traw\n") != std::string::npos, "  got:\n" + l);
        report("labels: ⌘⌃Q lock = Meta+L ← Ctrl+Meta+Q", has("M\tMeta+L\tCtrl+Meta+Q"), "  got:\n" + l);
        report("qtKeyName covers every letter row", skk::qtKeyName(KEY_Q) == "Q" && skk::qtKeyName(KEY_P) == "P"
               && skk::qtKeyName(KEY_A) == "A" && skk::qtKeyName(KEY_L) == "L" && skk::qtKeyName(KEY_Z) == "Z"
               && skk::qtKeyName(KEY_M) == "M" && skk::qtKeyName(KEY_0) == "0" && skk::qtKeyName(KEY_F12) == "F12",
               "  a letter/digit maps wrong\n");
    }

    propertyNoStuckKeys(*rules);

    std::printf("\n%d of %d failed\n", g_failures, g_cases);
    return g_failures;
}
