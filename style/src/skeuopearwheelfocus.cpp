// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
#include "skeuopearwheelfocus.h"

#include <KConfigGroup>
#include <KSharedConfig>

#include <QAbstractSlider>
#include <QAbstractSpinBox>
#include <QComboBox>
#include <QScrollBar>
#include <QWheelEvent>
#include <QWidget>

namespace Skeuopear
{

WheelFocusManager::WheelFocusManager(QObject *parent)
    : QObject(parent)
{
    readConfig();
    m_watcher = KConfigWatcher::create(KSharedConfig::openConfig(QStringLiteral("skeuopearrc")));
    connect(m_watcher.data(), &KConfigWatcher::configChanged, this, &WheelFocusManager::readConfig);
}

WheelFocusManager::~WheelFocusManager()
{
    for (auto it = m_widgets.begin(); it != m_widgets.end(); ++it) {
        it.key()->removeEventFilter(this);
        restore(it.key(), it.value());
    }
}

bool WheelFocusManager::isValueControl(const QWidget *widget)
{
    if (qobject_cast<const QAbstractSlider *>(widget))
        return !qobject_cast<const QScrollBar *>(widget); // scroll bars keep the wheel
    return qobject_cast<const QAbstractSpinBox *>(widget) || qobject_cast<const QComboBox *>(widget);
}

void WheelFocusManager::readConfig()
{
    auto config = KSharedConfig::openConfig(QStringLiteral("skeuopearrc"));
    config->reparseConfiguration();
    const bool on = KConfigGroup(config, QStringLiteral("Input")).readEntry("WheelNeedsFocus", true);
    if (on == m_on)
        return;
    m_on = on;
    for (auto it = m_widgets.begin(); it != m_widgets.end(); ++it) {
        if (m_on)
            apply(it.key(), it.value());
        else
            restore(it.key(), it.value());
    }
}

void WheelFocusManager::apply(QWidget *widget, Entry &entry)
{
    if (!m_on || entry.changed || (widget->focusPolicy() & Qt::WheelFocus) != Qt::WheelFocus)
        return;
    entry.before = widget->focusPolicy();
    entry.changed = true;
    widget->setFocusPolicy(Qt::StrongFocus);
}

void WheelFocusManager::restore(QWidget *widget, Entry &entry)
{
    if (!entry.changed)
        return;
    entry.changed = false;
    if (widget->focusPolicy() == Qt::StrongFocus) // the app did not change it meanwhile
        widget->setFocusPolicy(entry.before);
}

void WheelFocusManager::registerWidget(QWidget *widget)
{
    if (!widget || !isValueControl(widget) || m_widgets.contains(widget))
        return;
    auto it = m_widgets.insert(widget, Entry{widget->focusPolicy(), false});
    apply(widget, it.value());
    widget->installEventFilter(this);
    connect(widget, &QObject::destroyed, this, [this](QObject *o) {
        m_widgets.remove(static_cast<QWidget *>(o));
    });
}

void WheelFocusManager::unregisterWidget(QWidget *widget)
{
    auto it = m_widgets.find(widget);
    if (it == m_widgets.end())
        return;
    widget->removeEventFilter(this);
    disconnect(widget, &QObject::destroyed, this, nullptr);
    restore(widget, it.value());
    m_widgets.erase(it);
}

bool WheelFocusManager::eventFilter(QObject *object, QEvent *event)
{
    if (event->type() != QEvent::Wheel || !m_on)
        return false;
    auto widget = static_cast<QWidget *>(object);
    if (widget->hasFocus() || !m_widgets.contains(widget))
        return false;
    // not clicked yet: not for us. Ignored + filtered = QApplication tries the parent next (the scroll area).
    event->ignore();
    return true;
}

} // namespace Skeuopear
