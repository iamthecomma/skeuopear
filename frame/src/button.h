// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <KDecoration3/DecorationButton>
#include <QVariant>

namespace Skeuopear
{

class Button : public KDecoration3::DecorationButton
{
    Q_OBJECT
public:
    Button(KDecoration3::DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent = nullptr);
    // standalone (KPluginFactory "button"): KDE's gtkconfig paints our buttons into GTK title bars this way
    Button(QObject *parent, const QVariantList &args);
    static KDecoration3::DecorationButton *create(KDecoration3::DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent);
    void paint(QPainter *painter, const QRectF &repaintArea) override;

private:
    bool m_standalone = false;
};

} // namespace Skeuopear
