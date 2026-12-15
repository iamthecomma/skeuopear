// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include "recipe.h"

#include <KDecoration3/Decoration>
#include <KDecoration3/DecorationButtonGroup>
#include <QImage>
#include <QVariant>

namespace Skeuopear
{

class Decoration : public KDecoration3::Decoration
{
    Q_OBJECT
public:
    explicit Decoration(QObject *parent = nullptr, const QVariantList &args = QVariantList());
    ~Decoration() override;

    bool init() override;
    void paint(QPainter *painter, const QRectF &repaintArea) override;

    const Recipe &recipe() const { return m_recipe ? *m_recipe : *currentRecipe(); } // standalone buttons may come before init()
    bool groupHovered() const { return m_groupHover; }

protected:
    void hoverMoveEvent(QHoverEvent *event) override;
    void hoverLeaveEvent(QHoverEvent *event) override;

private:
    void updateAll();
    void updateBorders();
    void updateLayout();
    void updateShape();
    void repaintWholeFrame();
    void setGroupHover(bool on);
    std::array<Corner, 4> corners() const;
    bool flush() const; // maximized: no corners, no side borders (unless the recipe keeps them)
    qreal bezel() const; // the recipe's bezel, 0 when flush
    void pickRecipe();

    std::shared_ptr<const Recipe> m_recipe;
    KDecoration3::DecorationButtonGroup *m_left = nullptr;
    KDecoration3::DecorationButtonGroup *m_right = nullptr;
    bool m_groupHover = false;
    QImage m_bar; // cached title bar surface
    QString m_barKey;
    QString m_class; // window class the recipe was picked for
};

} // namespace Skeuopear
