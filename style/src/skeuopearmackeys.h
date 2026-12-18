// SPDX-License-Identifier: GPL-3.0-or-later
// KEYS1: menu shortcut labels that follow the Mac keys (shell/keyremap). While skeuopear-keys really remaps ⌘ it writes
// $XDG_RUNTIME_DIR/skeuopear-keys/labels (format: shell/keyremap/src/rules.h, labelRules); this turns a menu's
// shortcut text into what the user PRESSES in this app, in Mac symbols: Kate "Ctrl+C" → ⌘C, Konsole "Ctrl+Shift+C" → ⌘C,
// "Ctrl+Shift+," → ⌘, (Configure), Dolphin "Del" → ⌘⌫. No file (switch off, daemon not running) → the text unchanged.
#pragma once

#include <QString>

namespace Skeuopear::MacKeys
{
// text: a menu item's shortcut part (QKeySequence NativeText). appId: the app's desktop-file id ("" = this process's).
QString shortcutLabel(const QString &text, const QString &appId = QString());
// For tests: read the label rules from `path` instead of the runtime file ("" = back to the runtime file).
void setLabelsPathForTest(const QString &path);
}
