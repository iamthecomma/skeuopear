// SPDX-License-Identifier: GPL-3.0-or-later
// KEYS1: what each menu shortcut text becomes, per app, with the real label rules. Exit code = failures.
#include "skeuopearmackeys.h"

#include <QCoreApplication>
#include <cstdio>

using Skeuopear::MacKeys::setLabelsPathForTest;
using Skeuopear::MacKeys::shortcutLabel;

int main(int argc, char **argv)
{
    QCoreApplication app(argc, argv);
    int fails = 0, n = 0;
    auto check = [&](const char *app, const char *in, const QString &want) {
        ++n;
        const QString got = shortcutLabel(QString::fromUtf8(in), QString::fromUtf8(app));
        const bool ok = got == want;
        fails += !ok;
        std::printf("%s  %-18s %-16s -> %s%s\n", ok ? "PASS" : "FAIL", app, in, qPrintable(got),
                    ok ? "" : qPrintable(QStringLiteral("   (want ") + want + u')'));
    };
    setLabelsPathForTest(QStringLiteral("/nonexistent/labels"));
    check("org.kde.kate", "Ctrl+C", QStringLiteral("Ctrl+C")); // no file = switch off / daemon not running: stock text
    setLabelsPathForTest(QStringLiteral(LABELS));
    check("org.kde.kate", "Ctrl+C", QStringLiteral("⌘C"));
    check("org.kde.kate", "Ctrl+Shift+Z", QStringLiteral("⇧⌘Z"));
    check("org.kde.kate", "Ctrl+Shift+,", QStringLiteral("⌘,"));          // Configure… (KDE) is ⌘, like a Mac
    check("org.kde.kate", "Ctrl+Q", QStringLiteral("⌘Q"));
    check("org.kde.kate", "F5", QStringLiteral("F5"));
    check("org.kde.kate", "Alt+Left", QStringLiteral("⌥←"));
    check("org.kde.kate", "Ctrl+Home", QStringLiteral("⌘↑"));             // rule: ⌘↑ = Ctrl+Home
    check("org.kde.kate", "Ctrl+Shift+Home", QStringLiteral("⇧⌘↑"));
    check("org.kde.kate", "Meta+E", QStringLiteral("Meta+E"));            // ⌘ can't type a plain Meta: keep the app's text
    check("org.kde.konsole", "Ctrl+Shift+C", QStringLiteral("⌘C"));       // terminal: ⌘C = Ctrl+Shift+C
    check("org.kde.konsole", "Ctrl+Shift+T", QStringLiteral("⌘T"));
    check("org.kde.konsole", "Ctrl+C", QStringLiteral("⌃C"));             // the real Control key
    check("org.kde.konsole", "Alt+3", QStringLiteral("⌘3"));              // tabs
    check("org.kde.konsole", "Ctrl+Shift+,", QStringLiteral("⌘,"));       // default rule still reaches terminals
    check("org.kde.dolphin", "Del", QStringLiteral("⌘⌫"));                // Move to Trash
    check("org.kde.dolphin", "Alt+Return", QStringLiteral("⌘I"));         // Properties
    check("org.kde.dolphin", "Alt+Up", QStringLiteral("⌘↑"));             // Go up
    check("steam_app_570", "Ctrl+C", QStringLiteral("Ctrl+C"));           // raw apps: stock
    check("org.kde.kate.desktop", "Ctrl+S", QStringLiteral("⌘S"));
    std::printf("\n%d of %d failed\n", fails, n);
    return fails;
}
