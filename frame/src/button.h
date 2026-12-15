// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <KDecoration3/DecorationButton>

namespace Skeuopear
{

class Button : public KDecoration3::DecorationButton
{
    Q_OBJECT
public:
    Button(KDecoration3::DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent = nullptr);
    static KDecoration3::DecorationButton *create(KDecoration3::DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent);
    void paint(QPainter *painter, const QRectF &repaintArea) override;
};

} // namespace Skeuopear
