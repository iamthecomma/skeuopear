// SPDX-License-Identifier: GPL-3.0-or-later
#include "desktopicons.h"
#include "quicklook.h"

#include <KConfigGroup>
#include <KCoreDirLister>
#include <KIO/JobUiDelegateFactory>
#include <KIO/OpenUrlJob>
#include <KIO/PreviewJob>
#include <LayerShellQt/Window>
#include <QApplication>
#include <QIcon>
#include <QKeyEvent>
#include <QPainter>
#include <QPainterPath>
#include <QScreen>
#include <QTextLayout>
#include <algorithm>
#include <climits>

namespace {
constexpr int kCellW = 96;
constexpr int kCellH = 96 + 16; // 96 x 96 icon area + room for a second label line
constexpr int kIcon = 64;
constexpr int kIconBox = 72;    // selection box around the 64 px icon
constexpr int kLabelW = kCellW - 6;
constexpr int kBottomMargin = 8;
const QColor kPill(0x3d, 0x6f, 0xd6);
const auto kPositions = QStringLiteral("Positions");

QStringList wrapLabel(const QString &text, const QFont &font, int width)
{
    QTextLayout layout(text, font);
    QTextOption opt;
    opt.setWrapMode(QTextOption::WrapAtWordBoundaryOrAnywhere);
    layout.setTextOption(opt);
    layout.beginLayout();
    QStringList out;
    for (QTextLine line = layout.createLine(); line.isValid(); line = layout.createLine()) {
        line.setLineWidth(width);
        if (out.size() == 1) { // two lines at most: the rest is elided in the middle (keeps the extension)
            out << QFontMetrics(font).elidedText(text.mid(line.textStart()), Qt::ElideMiddle, width);
            break;
        }
        out << text.mid(line.textStart(), line.textLength()).trimmed();
    }
    layout.endLayout();
    return out;
}
}

// the lister is a child: QWidget would delete it after our members are gone, and its clear() signal (sent while it is
// destroyed) runs the lambda below on a destroyed m_icons ("corrupted double-linked list" at exit; ASan: use after free)
DesktopIcons::~DesktopIcons()
{
    m_lister->disconnect(this);
    delete m_lister;
}

DesktopIcons::DesktopIcons(const Options &opt, QuickLookPanel *quickLook)
    : m_opt(opt)
    , m_quickLook(quickLook)
    , m_lister(new KCoreDirLister(this))
    , m_config(QStringLiteral("skeuopear-desktoprc"), KConfig::SimpleConfig)
{
    setWindowFlags(Qt::FramelessWindowHint);
    setAttribute(Qt::WA_TranslucentBackground);
    setWindowTitle(QStringLiteral("Desktop"));
    setFocusPolicy(Qt::StrongFocus);
    setMouseTracking(false);
    if (const QScreen *s = QGuiApplication::primaryScreen())
        resize(s->geometry().size());
    if (opt.layerShell) {
        createWinId();
        if (auto *lw = LayerShellQt::Window::get(windowHandle())) {
            using LW = LayerShellQt::Window;
            lw->setScope(QStringLiteral("skeuopear-desktop"));
            lw->setLayer(LW::LayerBottom);
            lw->setAnchors(LW::Anchors(LW::AnchorTop | LW::AnchorBottom | LW::AnchorLeft | LW::AnchorRight));
            lw->setExclusiveZone(-1); // span the whole screen, ignore panels; the menu-bar margin is ours (m_opt.topMargin)
            lw->setKeyboardInteractivity(LW::KeyboardInteractivityOnDemand);
        }
    }

    const KConfigGroup group(&m_config, kPositions);
    const QMap<QString, QString> entries = group.entryMap();
    for (auto it = entries.cbegin(); it != entries.cend(); ++it) {
        const QStringList cr = it.value().split(QLatin1Char(','));
        if (cr.size() == 2)
            m_saved.insert(it.key(), QPoint(cr[0].toInt(), cr[1].toInt()));
    }

    m_lister->setAutoErrorHandlingEnabled(false);
    m_lister->setAutoUpdate(true); // live: KDirWatch-backed add / delete / rename
    connect(m_lister, &KCoreDirLister::newItems, this, &DesktopIcons::addItems);
    connect(m_lister, &KCoreDirLister::itemsDeleted, this, &DesktopIcons::removeItems);
    connect(m_lister, &KCoreDirLister::refreshItems, this, &DesktopIcons::refreshItems);
    connect(m_lister, &KCoreDirLister::clear, this, [this] {
        m_icons.clear();
        update();
    });
    connect(m_lister, &KCoreDirLister::completed, this, &DesktopIcons::loaded);
    connect(m_quickLook, &QuickLookPanel::navigate, this, &DesktopIcons::moveCurrent);
    m_lister->openUrl(opt.dir);
}

// ---- geometry: column 0 is the rightmost one ----
int DesktopIcons::rows() const { return qMax(1, (height() - m_opt.topMargin - kBottomMargin) / kCellH); }
int DesktopIcons::cols() const { return qMax(1, (width() - m_opt.rightMargin) / kCellW); }

QRect DesktopIcons::cellRect(QPoint cell) const
{
    return {width() - m_opt.rightMargin - (cell.x() + 1) * kCellW, m_opt.topMargin + cell.y() * kCellH, kCellW, kCellH};
}

QRect DesktopIcons::iconRect(QPoint cell) const
{
    const QRect c = cellRect(cell);
    return {c.center().x() - kIconBox / 2 + 1, c.top() + 6, kIconBox, kIconBox};
}

QRect DesktopIcons::hitRect(QPoint cell) const
{
    const QRect i = iconRect(cell);
    return {cellRect(cell).left() + 3, i.top(), kLabelW, kCellH - 8};
}

QPoint DesktopIcons::cellAt(QPoint pos) const
{
    const int col = (width() - m_opt.rightMargin - pos.x()) / kCellW;
    const int row = (pos.y() - m_opt.topMargin) / kCellH;
    return {std::clamp(col, 0, cols() - 1), std::clamp(row, 0, rows() - 1)};
}

int DesktopIcons::indexOf(const QString &name) const
{
    for (int i = 0; i < m_icons.size(); ++i)
        if (m_icons[i].item.name() == name)
            return i;
    return -1;
}

int DesktopIcons::iconAt(QPoint pos) const
{
    for (int i = 0; i < m_icons.size(); ++i)
        if (hitRect(m_icons[i].cell).contains(pos))
            return i;
    return -1;
}

// Saved cells first (when on screen and free), then everything else column-major from the top right, by name.
void DesktopIcons::relayout()
{
    QSet<quint64> used;
    auto key = [](QPoint c) { return (quint64(quint32(c.x())) << 32) | quint32(c.y()); };
    QList<int> rest;
    for (int i = 0; i < m_icons.size(); ++i) {
        const auto it = m_saved.constFind(m_icons[i].item.name());
        if (it != m_saved.cend() && it->x() >= 0 && it->x() < cols() && it->y() >= 0 && it->y() < rows() && !used.contains(key(*it))) {
            m_icons[i].cell = *it;
            used.insert(key(*it));
        } else {
            rest << i;
        }
    }
    std::sort(rest.begin(), rest.end(), [this](int a, int b) {
        return QString::localeAwareCompare(m_icons[a].item.text(), m_icons[b].item.text()) < 0;
    });
    int slot = 0;
    for (int i : std::as_const(rest)) {
        QPoint c;
        do {
            c = QPoint(slot / rows(), slot % rows());
            ++slot;
        } while (used.contains(key(c)));
        m_icons[i].cell = c;
        used.insert(key(c));
    }
    update();
}

void DesktopIcons::resizeEvent(QResizeEvent *)
{
    relayout();
}

// ---- KDirLister ----
void DesktopIcons::addItems(const KFileItemList &items)
{
    for (const KFileItem &it : items)
        if (indexOf(it.name()) < 0)
            m_icons.append(Icon{it, {}, {}});   // Qt 6.12: a bare brace list is ambiguous (append(const T&) vs append(T&&))
    requestThumbs(items);
    relayout();
}

void DesktopIcons::removeItems(const KFileItemList &items)
{
    for (const KFileItem &it : items) {
        const int i = indexOf(it.name());
        if (i >= 0)
            m_icons.removeAt(i);
        m_selected.remove(it.name()); // the saved position stays: an atomic save (delete + create) keeps its cell
    }
    relayout();
}

void DesktopIcons::refreshItems(const QList<QPair<KFileItem, KFileItem>> &pairs)
{
    KFileItemList changed;
    for (const auto &[oldItem, newItem] : pairs) {
        const int i = indexOf(oldItem.name());
        if (i < 0)
            continue;
        if (oldItem.name() != newItem.name()) { // rename: carry the position and the selection over
            if (m_saved.contains(oldItem.name())) {
                const QPoint c = m_saved.take(oldItem.name());
                KConfigGroup(&m_config, kPositions).deleteEntry(oldItem.name());
                savePosition(newItem.name(), c);
            }
            if (m_selected.remove(oldItem.name()))
                m_selected.insert(newItem.name());
            if (m_current == oldItem.name())
                m_current = newItem.name();
        }
        m_icons[i].item = newItem;
        m_icons[i].thumb = {};
        changed << newItem;
    }
    requestThumbs(changed);
    relayout();
}

void DesktopIcons::requestThumbs(const KFileItemList &items)
{
    KFileItemList files;
    for (const KFileItem &it : items)
        if (!it.isDir() && !it.isDesktopFile())
            files << it;
    if (files.isEmpty())
        return;
    static const QStringList plugins = KIO::PreviewJob::availablePlugins(); // pictures, PDFs, ... (all installed)
    auto *job = new KIO::PreviewJob(files, QSize(kIcon, kIcon), &plugins);
    job->setDevicePixelRatio(devicePixelRatioF());
    connect(job, &KIO::PreviewJob::gotPreview, this, [this](const KFileItem &item, const QPixmap &pix) {
        const int i = indexOf(item.name());
        if (i >= 0 && m_icons[i].item.url() == item.url()) {
            m_icons[i].thumb = pix;
            update(hitRect(m_icons[i].cell));
        }
    });
}

// ---- painting ----
void DesktopIcons::paintIcon(QPainter &p, const Icon &icon, QPoint offset, bool selected)
{
    const QRect box = iconRect(icon.cell).translated(offset);
    if (selected) {
        p.setPen(QPen(QColor(255, 255, 255, 45), 1));
        p.setBrush(QColor(40, 40, 42, 120)); // rounded translucent grey box behind the icon
        p.drawRoundedRect(QRectF(box).adjusted(0.5, 0.5, -0.5, -0.5), 6, 6);
    }
    const qreal dpr = devicePixelRatioF();
    const QPixmap pix = !icon.thumb.isNull()
        ? icon.thumb
        : QIcon::fromTheme(icon.item.iconName(), QIcon::fromTheme(QStringLiteral("unknown"))).pixmap(QSize(kIcon, kIcon), dpr);
    QSizeF ps = QSizeF(pix.size()) / pix.devicePixelRatio();
    if (ps.width() > kIcon || ps.height() > kIcon)
        ps.scale(QSizeF(kIcon, kIcon), Qt::KeepAspectRatio);
    p.drawPixmap(QRectF(box.center().x() + 0.5 - ps.width() / 2, box.center().y() + 0.5 - ps.height() / 2, ps.width(), ps.height()),
                 pix, QRectF(pix.rect()));

    QFont f = font();
    f.setPixelSize(12);
    f.setWeight(QFont::Medium);
    p.setFont(f);
    const QFontMetrics fm(f);
    const QStringList lines = wrapLabel(icon.item.text(), f, kLabelW - 8);
    int y = box.bottom() + 4;
    QRect textBox;
    for (const QString &l : lines) {
        const int w = fm.horizontalAdvance(l);
        textBox = textBox.united(QRect(box.center().x() - w / 2, y, w, fm.height()));
        y += fm.height();
    }
    if (selected) {
        p.setPen(Qt::NoPen);
        p.setBrush(kPill); // blue label pill like the Mac
        p.drawRoundedRect(textBox.adjusted(-5, -1, 5, 1), 4, 4);
    }
    y = box.bottom() + 4;
    for (const QString &l : lines) {
        const QRect r(box.center().x() - kLabelW / 2, y, kLabelW, fm.height());
        if (!selected) { // dark text shadow so white labels read on any wallpaper
            p.setPen(QColor(0, 0, 0, 110));
            p.drawText(r.translated(0, 2), Qt::AlignHCenter | Qt::AlignTop, l);
            p.setPen(QColor(0, 0, 0, 210));
            p.drawText(r.translated(0, 1), Qt::AlignHCenter | Qt::AlignTop, l);
        }
        p.setPen(Qt::white);
        p.drawText(r, Qt::AlignHCenter | Qt::AlignTop, l);
        y += fm.height();
    }
}

void DesktopIcons::paintEvent(QPaintEvent *)
{
    QPainter p(this);
    p.setRenderHint(QPainter::Antialiasing);
    p.setRenderHint(QPainter::SmoothPixmapTransform);
    for (const Icon &icon : std::as_const(m_icons)) {
        const bool sel = m_selected.contains(icon.item.name());
        if (m_dragging && sel)
            continue;
        paintIcon(p, icon, {}, sel);
    }
    if (m_dragging) {
        p.setOpacity(0.75);
        for (const Icon &icon : std::as_const(m_icons))
            if (m_selected.contains(icon.item.name()))
                paintIcon(p, icon, m_dragDelta, true);
        p.setOpacity(1);
    }
    if (m_banding) {
        p.setPen(QPen(QColor(255, 255, 255, 140), 1));
        p.setBrush(QColor(255, 255, 255, 40));
        p.drawRect(QRectF(m_band).adjusted(0.5, 0.5, -0.5, -0.5));
    }
}

// ---- mouse: click selects, Ctrl-click adds, drag moves (snaps to the grid), empty drag = rubber band ----
void DesktopIcons::mousePressEvent(QMouseEvent *e)
{
    if (e->button() != Qt::LeftButton)
        return;
    const bool ctrl = e->modifiers() & Qt::ControlModifier;
    m_pressPos = e->position().toPoint();
    m_pressIndex = iconAt(m_pressPos);
    if (m_pressIndex >= 0) {
        const QString name = m_icons[m_pressIndex].item.name();
        if (ctrl) {
            if (!m_selected.remove(name))
                m_selected.insert(name);
        } else if (!m_selected.contains(name)) {
            m_selected = {name};
        }
        m_current = name;
    } else {
        if (!ctrl)
            m_selected.clear();
        m_banding = true;
        m_band = QRect(m_pressPos, QSize());
    }
    if (m_quickLook->isOpen() && m_pressIndex >= 0)
        m_quickLook->showItem(currentItem(), false);
    update();
}

void DesktopIcons::mouseMoveEvent(QMouseEvent *e)
{
    const QPoint pos = e->position().toPoint();
    if (m_pressIndex >= 0 && (m_dragging || (pos - m_pressPos).manhattanLength() >= QApplication::startDragDistance())) {
        m_dragging = true;
        m_dragDelta = pos - m_pressPos;
        update();
    } else if (m_banding) {
        m_band = QRect(m_pressPos, pos).normalized();
        for (const Icon &icon : std::as_const(m_icons)) {
            if (hitRect(icon.cell).intersects(m_band))
                m_selected.insert(icon.item.name());
            else if (!(e->modifiers() & Qt::ControlModifier))
                m_selected.remove(icon.item.name());
        }
        update();
    }
}

void DesktopIcons::mouseReleaseEvent(QMouseEvent *e)
{
    if (m_dragging && m_pressIndex < m_icons.size()) {
        const QPoint from = m_icons[m_pressIndex].cell;
        const QPoint delta = cellAt(cellRect(from).center() + m_dragDelta) - from;
        QHash<QString, QPoint> target;
        bool ok = true;
        for (const Icon &icon : std::as_const(m_icons)) {
            if (!m_selected.contains(icon.item.name()))
                continue;
            const QPoint c = icon.cell + delta;
            ok = ok && c.x() >= 0 && c.x() < cols() && c.y() >= 0 && c.y() < rows();
            target.insert(icon.item.name(), c);
        }
        for (const Icon &icon : std::as_const(m_icons))
            if (!m_selected.contains(icon.item.name()))
                for (const QPoint &c : std::as_const(target))
                    ok = ok && c != icon.cell; // never stack on an unselected icon: snap back instead
        if (ok && !delta.isNull()) {
            for (auto it = target.cbegin(); it != target.cend(); ++it)
                savePosition(it.key(), it.value());
            relayout();
        }
    } else if (m_pressIndex >= 0 && m_pressIndex < m_icons.size() && !(e->modifiers() & Qt::ControlModifier)) {
        m_selected = {m_icons[m_pressIndex].item.name()}; // plain click on a multi-selection keeps only this one
    }
    m_dragging = m_banding = false;
    m_pressIndex = -1;
    update();
}

void DesktopIcons::mouseDoubleClickEvent(QMouseEvent *e)
{
    const int i = iconAt(e->position().toPoint());
    if (i >= 0)
        open(m_icons[i].item);
}

void DesktopIcons::open(const KFileItem &item)
{
    auto *job = new KIO::OpenUrlJob(item.targetUrl(), item.mimetype());
    job->setUiDelegate(KIO::createDefaultJobUiDelegate(KJobUiDelegate::AutoHandlingEnabled, this));
    job->setRunExecutables(true); // like a file manager; KIO still asks before running untrusted launchers
    job->start();
}

void DesktopIcons::savePosition(const QString &name, QPoint cell)
{
    m_saved.insert(name, cell);
    KConfigGroup(&m_config, kPositions).writeEntry(name, QStringLiteral("%1,%2").arg(cell.x()).arg(cell.y()));
    m_config.sync();
}

// ---- keyboard: Space = Quick Look, arrows move, Ctrl+O / Ctrl+Down open ----
KFileItem DesktopIcons::currentItem() const
{
    const int i = indexOf(m_current);
    return i >= 0 ? m_icons[i].item : KFileItem();
}

bool DesktopIcons::selectByName(const QString &name)
{
    if (indexOf(name) < 0)
        return false;
    m_selected = {name};
    m_current = name;
    update();
    return true;
}

void DesktopIcons::selectFirst()
{
    const auto it = std::min_element(m_icons.cbegin(), m_icons.cend(), [](const Icon &a, const Icon &b) {
        return std::pair(a.cell.x(), a.cell.y()) < std::pair(b.cell.x(), b.cell.y());
    });
    if (it != m_icons.cend())
        selectByName(it->item.name());
}

void DesktopIcons::toggleQuickLook(bool animate)
{
    if (m_quickLook->isOpen())
        m_quickLook->closePanel(animate);
    else if (!currentItem().isNull())
        m_quickLook->showItem(currentItem(), animate);
}

void DesktopIcons::moveCurrent(int key)
{
    const int cur = indexOf(m_current);
    if (cur < 0) {
        selectFirst();
    } else {
        const QPoint dir = key == Qt::Key_Left ? QPoint(-1, 0) : key == Qt::Key_Right ? QPoint(1, 0)
                         : key == Qt::Key_Up   ? QPoint(0, -1) : QPoint(0, 1);
        const QPoint from = cellRect(m_icons[cur].cell).center();
        int best = -1;
        int bestScore = INT_MAX;
        for (int i = 0; i < m_icons.size(); ++i) { // nearest icon in that direction, straight lines preferred
            const QPoint d = cellRect(m_icons[i].cell).center() - from;
            const int along = d.x() * dir.x() + d.y() * dir.y();
            const int across = qAbs(d.x() * dir.y()) + qAbs(d.y() * dir.x());
            if (along <= 0 || across > along * 2)
                continue;
            if (const int score = along + 3 * across; score < bestScore) {
                bestScore = score;
                best = i;
            }
        }
        if (best >= 0)
            selectByName(m_icons[best].item.name());
    }
    if (m_quickLook->isOpen())
        m_quickLook->showItem(currentItem(), false);
}

void DesktopIcons::keyPressEvent(QKeyEvent *e)
{
    const bool ctrl = e->modifiers() & Qt::ControlModifier;
    switch (e->key()) {
    case Qt::Key_Space:
        toggleQuickLook();
        return;
    case Qt::Key_Escape:
        m_quickLook->closePanel();
        return;
    case Qt::Key_Down:
    case Qt::Key_O:
        if (ctrl) {
            for (const QString &name : std::as_const(m_selected))
                if (const int i = indexOf(name); i >= 0)
                    open(m_icons[i].item);
            return;
        }
        if (e->key() == Qt::Key_O)
            break;
        [[fallthrough]];
    case Qt::Key_Up:
    case Qt::Key_Left:
    case Qt::Key_Right:
        moveCurrent(e->key());
        return;
    default:
        break;
    }
    QWidget::keyPressEvent(e);
}
