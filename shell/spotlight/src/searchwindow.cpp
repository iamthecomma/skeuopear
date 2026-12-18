// SPDX-License-Identifier: GPL-3.0-or-later
#include "searchwindow.h"

#include <KApplicationTrader>
#include <KFileItem>
#include <KConfigGroup>
#include <KIO/CommandLauncherJob>
#include <KIO/OpenUrlJob>
#include <KSharedConfig>
#include <KShell>
#include <KUriFilter>
#include <KIO/Global>
#include <KIO/PreviewJob>
#include <KRunner/AbstractRunner>
#include <KRunner/RunnerManager>
#include <LayerShellQt/Window>

#include <QDir>
#include <QFileInfo>
#include <QGuiApplication>
#include <QKeyEvent>
#include <QLineEdit>
#include <QLocale>
#include <QPainter>
#include <QPainterPath>
#include <QScreen>
#include <QTimer>
#include <QVariantAnimation>
#include <QWindow>

#include <algorithm>
#include <numeric>

using KRunner::QueryMatch;
using namespace Qt::StringLiterals;

namespace {
const QColor kSelection(0x3d, 0x6f, 0xd6);
const QColor kText(0xec, 0xec, 0xee);
const QColor kGrey(0x8e, 0x8e, 0x93);
const QColor kHairline(255, 255, 255, 26);
constexpr int kHeaderH = 24, kRowH = 36, kPerCategory = 5;

// Runners Spotlight asks; anything the user disabled in krunnerrc stays off (RunnerManager rule).
const QStringList kRunners = {
    u"krunner_services"_s, u"krunner_systemsettings"_s, u"baloosearch"_s, u"krunner_recentdocuments"_s,
    u"calculator"_s, u"unitconverter"_s, u"locations"_s, u"krunner_placesrunner"_s, u"krunner_webshortcuts"_s,
};

QFont pxFont(const QFont &base, int px, int weight = QFont::Normal)
{
    QFont f(base);
    f.setPixelSize(px);
    f.setWeight(QFont::Weight(weight));
    return f;
}

QIcon matchIcon(const QueryMatch &m)
{
    const QIcon icon = m.icon();
    return icon.isNull() ? QIcon::fromTheme(m.iconName(), QIcon::fromTheme(u"unknown"_s)) : icon;
}

QString categoryLabel(const QueryMatch &m)
{
    if (m.runner() && m.runner()->id() == u"krunner_webshortcuts")
        return QStringLiteral("Web");
    return m.matchCategory();
}

// "Search the web" row (FILES1): our own match (no runner), always in the Web group, for any typed text. Engine = the
// user's browser's own default: Firefox-family browsers get the words with --search (the browser picks its engine);
// any other browser opens KDE's default web search keyword URL (System Settings > Web Search Keywords).
const QString kWebSearchId = u"skeuopear-web-search"_s;

bool isWebSearch(const QueryMatch &m)
{
    return !m.runner() && m.id() == kWebSearchId;
}

QueryMatch webSearchMatch(const QString &text)
{
    QueryMatch m(nullptr);
    m.setId(kWebSearchId);
    m.setText(QStringLiteral("Search the web for “%1”").arg(text.trimmed()));
    m.setIconName(u"internet-web-browser"_s);
    m.setMatchCategory(u"Web"_s);
    m.setCategoryRelevance(0);
    m.setRelevance(0);
    m.setData(text.trimmed());
    return m;
}

void openWebSearch(const QString &text)
{
    const KService::Ptr browser = KApplicationTrader::preferredService(u"x-scheme-handler/https"_s);
    if (browser && (browser->exec().contains(u"firefox"_s) || browser->desktopEntryName().contains(u"firefox"_s))) {
        QStringList args;
        for (const QString &a : KShell::splitArgs(browser->exec()))
            if (!a.startsWith(u'%') && !a.startsWith(u"@@"_s))
                args << a;
        if (!args.isEmpty()) {
            const QString program = args.takeFirst();
            args << u"--search"_s << text;
            qInfo("skeuopear-search: web search via %s --search", qPrintable(browser->desktopEntryName()));
            auto *job = new KIO::CommandLauncherJob(program, args);
            job->setDesktopName(browser->desktopEntryName());
            job->start();
            return;
        }
    }
    KUriFilterData data(text);
    data.setCheckForExecutables(false);
    QUrl url;
    if (KUriFilter::self()->filterSearchUri(data, KUriFilter::NormalTextFilter) && data.uriType() == KUriFilterData::NetProtocol)
        url = data.uri();
    if (!url.isValid() || url.scheme().isEmpty()) {
        url = QUrl(u"https://duckduckgo.com/"_s);
        url.setQuery(u"q="_s + QString::fromUtf8(QUrl::toPercentEncoding(text)));
    }
    qInfo("skeuopear-search: web search via %s", qPrintable(url.host()));
    (new KIO::OpenUrlJob(url))->start();
}

QUrl localFile(const QueryMatch &m)
{
    const QList<QUrl> urls = m.urls();
    return (!urls.isEmpty() && urls.first().isLocalFile()) ? urls.first() : QUrl();
}
} // namespace

// ---------------------------------------------------------------- ResultsView

ResultsView::ResultsView(QWidget *parent) : QWidget(parent)
{
    setFocusPolicy(Qt::NoFocus);    // keys stay in the search field
}

void ResultsView::setRows(const QList<ResultRow> &rows, const QList<QueryMatch> *matches)
{
    m_rows = rows;
    m_matches = matches;
    m_scroll = 0;
    m_current = -1;
    const auto first = std::find_if(m_rows.cbegin(), m_rows.cend(), [](const ResultRow &r) { return !r.header; });
    select(first == m_rows.cend() ? -1 : int(first - m_rows.cbegin()));
}

int ResultsView::currentMatch() const
{
    return m_current >= 0 ? m_rows[m_current].match : -1;
}

int ResultsView::rowY(int i) const
{
    int y = -m_scroll;
    for (int k = 0; k < i; ++k)
        y += m_rows[k].header ? kHeaderH : kRowH;
    return y;
}

int ResultsView::rowAt(int y) const
{
    for (int i = 0; i < m_rows.size(); ++i) {
        const int top = rowY(i);
        if (y >= top && y < top + (m_rows[i].header ? kHeaderH : kRowH))
            return i;
    }
    return -1;
}

void ResultsView::step(int delta)
{
    for (int i = m_current + delta; i >= 0 && i < m_rows.size(); i += delta) {
        if (!m_rows[i].header) {
            select(i);
            return;
        }
    }
}

void ResultsView::select(int row)
{
    m_current = row;
    if (row >= 0) {
        // keep the row (and the header right above it) on screen
        int top = rowY(row) + m_scroll;
        if (row > 0 && m_rows[row - 1].header)
            top -= kHeaderH;
        const int bottom = rowY(row) + m_scroll + kRowH;
        if (top < m_scroll)
            m_scroll = top;
        else if (bottom > m_scroll + height())
            m_scroll = bottom - height();
    }
    update();
    Q_EMIT currentChanged();
}

void ResultsView::paintEvent(QPaintEvent *)
{
    QPainter p(this);
    p.setRenderHint(QPainter::Antialiasing);
    const QFont headerFont = pxFont(font(), 11, QFont::DemiBold);
    const QFont titleFont = pxFont(font(), 13);
    const QFont subFont = pxFont(font(), 11);
    for (int i = 0; i < m_rows.size(); ++i) {
        const ResultRow &row = m_rows[i];
        const int y = rowY(i);
        const int h = row.header ? kHeaderH : kRowH;
        if (y + h < 0 || y > height())
            continue;
        if (row.header) {
            p.setFont(headerFont);
            p.setPen(kGrey);
            p.drawText(QRect(10, y + 6, width() - 20, h - 6), Qt::AlignLeft | Qt::AlignVCenter, row.text);
            continue;
        }
        const QueryMatch &m = (*m_matches)[row.match];
        const bool sel = i == m_current;
        if (sel) {
            p.setPen(Qt::NoPen);
            p.setBrush(kSelection);
            p.drawRoundedRect(QRectF(2, y + 1, width() - 4, h - 2), 6, 6);
        }
        matchIcon(m).paint(&p, QRect(10, y + (h - 24) / 2, 24, 24));
        const int tx = 44, tw = width() - tx - 10;
        const QString sub = m.subtext();
        p.setFont(titleFont);
        p.setPen(sel ? Qt::white : kText);
        const QRect titleRect = sub.isEmpty() ? QRect(tx, y, tw, h) : QRect(tx, y + 3, tw, 17);
        p.drawText(titleRect, Qt::AlignLeft | Qt::AlignVCenter, QFontMetrics(titleFont).elidedText(row.text, Qt::ElideRight, tw));
        if (!sub.isEmpty()) {
            p.setFont(subFont);
            p.setPen(sel ? QColor(255, 255, 255, 200) : kGrey);
            p.drawText(QRect(tx, y + 19, tw, 14), Qt::AlignLeft | Qt::AlignVCenter, QFontMetrics(subFont).elidedText(sub, Qt::ElideMiddle, tw));
        }
    }
}

void ResultsView::mousePressEvent(QMouseEvent *e)
{
    const int i = rowAt(e->position().toPoint().y());
    if (i >= 0 && !m_rows[i].header)
        select(i);
}

void ResultsView::mouseDoubleClickEvent(QMouseEvent *e)
{
    mousePressEvent(e);
    if (m_current >= 0)
        Q_EMIT activated();
}

void ResultsView::wheelEvent(QWheelEvent *e)
{
    const int content = rowY(int(m_rows.size())) + m_scroll;
    m_scroll = std::clamp(m_scroll - e->angleDelta().y() / 3, 0, std::max(0, content - height()));
    update();
}

// ---------------------------------------------------------------- PreviewPane

PreviewPane::PreviewPane(QWidget *parent) : QWidget(parent)
{
    setFocusPolicy(Qt::NoFocus);
}

void PreviewPane::showMatch(const QueryMatch *match)
{
    if (m_job)
        m_job->kill();
    m_thumb = QPixmap();
    m_facts.clear();
    m_url = match ? localFile(*match) : QUrl();
    m_icon = match ? matchIcon(*match) : QIcon();
    m_title = match ? match->text() : QString();
    m_subtitle = match ? match->subtext() : QString();

    if (m_url.isValid()) {
        const QFileInfo fi(m_url.toLocalFile());
        const KFileItem item(m_url, KFileItem::NormalMimeTypeDetermination);
        QString where = QDir::toNativeSeparators(fi.absolutePath());
        if (where.startsWith(QDir::homePath()))
            where.replace(0, QDir::homePath().size(), u"~"_s);
        m_facts.append({u"Kind"_s, item.mimeComment()});
        if (fi.isFile())
            m_facts.append({u"Size"_s, KIO::convertSize(KIO::filesize_t(fi.size()))});
        m_facts.append({u"Modified"_s, QLocale().toString(fi.lastModified(), QLocale::ShortFormat)});
        m_facts.append({u"Where"_s, where});
        m_subtitle.clear();   // the facts say it better

        if (const auto hit = m_cache.constFind(m_url); hit != m_cache.constEnd()) {
            m_thumb = *hit;
        } else {
            KIO::PreviewJob *job = KIO::filePreview(KFileItemList{item}, QSize(256, 256));
            job->setDevicePixelRatio(devicePixelRatioF());
            m_job = job;   // KJob auto-deletes; QPointer clears itself
            connect(job, &KIO::PreviewJob::gotPreview, this, [this](const KFileItem &it, const QPixmap &pm) {
                m_cache.insert(it.url(), pm);
                if (it.url() == m_url) {
                    m_thumb = pm;
                    update();
                }
            });
        }
    }
    update();
}

void PreviewPane::paintEvent(QPaintEvent *)
{
    if (m_title.isEmpty() && m_icon.isNull())
        return;
    QPainter p(this);
    p.setRenderHints(QPainter::Antialiasing | QPainter::SmoothPixmapTransform);
    const QRect pic(16, 20, width() - 32, 168);

    if (!m_thumb.isNull()) {
        QSizeF s = m_thumb.deviceIndependentSize();
        s.scale(QSizeF(pic.width(), pic.height()), Qt::KeepAspectRatio);
        QRectF r(QPointF(0, 0), s);
        r.moveCenter(QRectF(pic).center());
        for (int i = 1; i <= 4; ++i) {   // small drop shadow, a printed photo on the glass
            p.setPen(Qt::NoPen);
            p.setBrush(QColor(0, 0, 0, 22));
            p.drawRoundedRect(r.adjusted(-i, -i + 2, i, i + 2), 3 + i, 3 + i);
        }
        p.drawPixmap(r, m_thumb, QRectF(m_thumb.rect()));
        p.setPen(QPen(QColor(255, 255, 255, 40), 1));
        p.setBrush(Qt::NoBrush);
        p.drawRect(r.adjusted(0.5, 0.5, -0.5, -0.5));
    } else {
        m_icon.paint(&p, QRect(pic.center().x() - 64, pic.center().y() - 64, 128, 128));
    }

    const int w = width() - 32;
    QFont title = pxFont(font(), 17, QFont::DemiBold);
    p.setFont(title);
    p.setPen(kText);
    p.drawText(QRect(16, 198, w, 24), Qt::AlignHCenter | Qt::AlignVCenter, QFontMetrics(title).elidedText(m_title, Qt::ElideMiddle, w));
    p.setFont(pxFont(font(), 12));
    p.setPen(kGrey);
    p.drawText(QRect(16, 224, w, 34), Qt::AlignHCenter | Qt::AlignTop | Qt::TextWordWrap, m_subtitle);

    if (m_facts.isEmpty())
        return;
    p.setPen(kHairline);
    p.drawLine(24, 262, width() - 24, 262);
    const QFont f = pxFont(font(), 12);
    const QFontMetrics fm(f);
    p.setFont(f);
    int y = 274;
    for (const auto &[label, value] : std::as_const(m_facts)) {
        p.setPen(kGrey);
        p.drawText(QRect(16, y, 80, 18), Qt::AlignRight | Qt::AlignVCenter, label);
        p.setPen(kText);
        const int vw = width() - 120;
        p.drawText(QRect(104, y, vw, 18), Qt::AlignLeft | Qt::AlignVCenter, fm.elidedText(value, Qt::ElideMiddle, vw));
        y += 20;
    }
}

// ---------------------------------------------------------------- SearchWindow

SearchWindow::SearchWindow(bool layerShell)
    : QWidget(nullptr, Qt::Window | Qt::FramelessWindowHint | Qt::WindowFlags(layerShell ? Qt::Widget : Qt::WindowStaysOnTopHint))
    , m_layerShell(layerShell)
    , m_manager(new KRunner::RunnerManager(this))
    , m_field(new QLineEdit(this))
    , m_results(new ResultsView(this))
    , m_preview(new PreviewPane(this))
    , m_body(new QWidget(this))
    , m_grow(new QVariantAnimation(this))
    , m_settle(new QTimer(this))
{
    setAttribute(Qt::WA_TranslucentBackground);
    setFixedSize(PanelSize + QSize(2 * Margin, 2 * Margin));
    setWindowTitle(QStringLiteral("Spotlight Search"));
    m_manager->setAllowedRunners(kRunners);

    m_field->setFrame(false);
    m_field->setFont(pxFont(QGuiApplication::font(), 22));
    m_field->setPlaceholderText(QStringLiteral("Spotlight Search"));
    m_field->setStyleSheet(u"QLineEdit { background: transparent; border: none; color: #f2f2f4;"
                           " selection-background-color: #3d6fd6; selection-color: white; }"_s);
    QPalette pal = m_field->palette();
    pal.setColor(QPalette::PlaceholderText, kGrey);
    m_field->setPalette(pal);
    m_field->installEventFilter(this);

    // The surface keeps the open panel's size (layer-shell centres it, so the field never moves); only the field row is
    // painted until results arrive, then the panel grows downwards. List and preview keep their full size inside m_body,
    // whose height cuts them off: they are revealed at scale 1, never stretched (RULES: window contents never stretch).
    const QRect P = panelRect();
    m_field->setGeometry(P.x() + 52, P.y() + 10, P.width() - 66, 40);
    m_body->setGeometry(P.x(), P.y() + FieldHeight + 1, P.width(), 0);
    m_results->setParent(m_body);
    m_preview->setParent(m_body);
    m_results->setGeometry(8, 5, 300, P.height() - 74);
    m_preview->setGeometry(317, 0, P.width() - 317, P.height() - 61);
    m_body->hide();

    m_grow->setEasingCurve(QEasingCurve::OutCubic);
    connect(m_grow, &QVariantAnimation::valueChanged, this, [this](const QVariant &v) { setOpenHeight(v.toInt()); });
    setOpenHeight(FieldHeight);

    m_settle->setSingleShot(true);
    m_settle->setInterval(1500);
    connect(m_settle, &QTimer::timeout, this, &SearchWindow::settled);

    connect(m_field, &QLineEdit::textChanged, this, [this](const QString &text) {
        if (text.trimmed().isEmpty()) {
            m_manager->reset();
            onMatches({});
        } else {
            m_manager->launchQuery(text);
            onMatches(m_manager->matches());   // the web row shows at once, before (or without) any runner match
        }
    });
    connect(m_manager, &KRunner::RunnerManager::matchesChanged, this, &SearchWindow::onMatches);
    connect(m_results, &ResultsView::currentChanged, this, &SearchWindow::syncPreview);
    connect(m_results, &ResultsView::activated, this, &SearchWindow::runCurrent);

    if (m_layerShell) {
        winId();   // create the QWindow so layer-shell can claim it before the first show
        if (auto *ls = LayerShellQt::Window::get(windowHandle())) {
            ls->setScope(u"skeuopear-search"_s);
            ls->setLayer(LayerShellQt::Window::LayerOverlay);
            ls->setAnchors(LayerShellQt::Window::Anchors()); // no anchors: compositor centres it
            ls->setExclusiveZone(0);
            ls->setKeyboardInteractivity(LayerShellQt::Window::KeyboardInteractivityExclusive);
            ls->setWantsToBeOnActiveScreen(true);
            ls->setActivateOnShow(true);
        }
    }
}

QRect SearchWindow::panelRect() const
{
    return rect().adjusted(Margin, Margin, -Margin, -Margin);
}

QRect SearchWindow::visiblePanel() const
{
    QRect r = panelRect();
    r.setHeight(m_open);
    return r;
}

void SearchWindow::setOpenHeight(int h)
{
    h = std::clamp(h, FieldHeight, PanelSize.height());
    m_open = h;
    const int body = h - FieldHeight - 1;
    m_body->resize(m_body->width(), std::max(0, body));
    m_body->setVisible(body > 0);
    // clicks below the visible panel (and its shadow) go to whatever is underneath, not to an invisible surface
    setMask(QRegion(0, 0, width(), Margin + h + Margin));
    update();
}

bool SearchWindow::reduceMotion() const
{
    auto cfg = KSharedConfig::openConfig(u"skeuopearrc"_s);
    cfg->reparseConfiguration();
    return cfg->group(u"Motion"_s).readEntry("ReduceMotion", false);   // MOTION1: no growth animation, just the end state
}

void SearchWindow::growTo(bool open, bool animate)
{
    const int target = open ? PanelSize.height() : FieldHeight;
    if (m_grow->state() == QAbstractAnimation::Running) {
        if (m_grow->endValue().toInt() == target)
            return;   // already on its way there
        m_grow->stop();
    }
    if (m_open == target)
        return;
    if (!animate || !isVisible() || reduceMotion()) {
        setOpenHeight(target);
        return;
    }
    // about 0.2 s to open (Mac-like), a touch quicker to close; a reversal mid-way starts from where it is
    const int full = PanelSize.height() - FieldHeight;
    m_grow->setDuration(std::max(60, (open ? 200 : 160) * std::abs(target - m_open) / full));
    m_grow->setStartValue(m_open);
    m_grow->setEndValue(target);
    m_grow->start();
}

void SearchWindow::Toggle()
{
    isVisible() ? dismiss() : popup();
}

void SearchWindow::Query(const QString &text)
{
    popup();
    if (m_field->text() == text)
        m_manager->launchQuery(text);
    else
        m_field->setText(text);
    m_settle->start();
}

void SearchWindow::popup()
{
    if (isVisible())
        return;
    m_manager->setupMatchSession();
    growTo(!m_matches.isEmpty(), false);   // opens as it was left: just the field, or the field + the last query's results
    if (!m_layerShell && screen())   // plain window: centre it ourselves
        move(screen()->availableGeometry().center() - rect().center());
    show();
    raise();
    activateWindow();
    m_field->setFocus();
    m_field->selectAll();   // like the Mac: last query stays, selected
}

void SearchWindow::dismiss()
{
    if (!isVisible())
        return;
    hide();
    if (m_preview)
        m_preview->showMatch(nullptr);
    m_manager->matchSessionComplete();
}

void SearchWindow::onMatches(const QList<QueryMatch> &matches)
{
    m_matches = matches;
    if (const QString q = m_field->text().trimmed(); !q.isEmpty()) {
        // a plain query: KRunner's web shortcuts add "Search <KDE default engine> for …" — ours (his browser's engine)
        // replaces it; a keyword query (gg:…, wp:…) keeps the runner's rows
        if (!q.contains(u':'))
            m_matches.removeIf([](const QueryMatch &m) { return m.runner() && m.runner()->id() == u"krunner_webshortcuts"; });
        m_matches.append(webSearchMatch(q));
    }   // last: lowest category relevance, so it is never the Top Hit over a real match
    if (m_settle->isActive())
        m_settle->start();   // still arriving: push the settle point back

    QList<int> order(m_matches.size());
    std::iota(order.begin(), order.end(), 0);
    std::stable_sort(order.begin(), order.end(), [this](int a, int b) {
        const QueryMatch &x = m_matches[a], &y = m_matches[b];
        if (x.categoryRelevance() != y.categoryRelevance())
            return x.categoryRelevance() > y.categoryRelevance();
        return x.relevance() > y.relevance();
    });

    QList<ResultRow> rows;
    if (!order.isEmpty()) {
        const int top = order.takeFirst();   // best category, best match: the Top Hit
        rows.append({true, u"Top Hit"_s, -1});
        rows.append({false, m_matches[top].text(), top});
    }
    // groups appear in the order of their best match (order is already sorted that way)
    QStringList groups;
    for (int i : std::as_const(order))
        if (!groups.contains(categoryLabel(m_matches[i])))
            groups.append(categoryLabel(m_matches[i]));
    for (const QString &g : std::as_const(groups)) {
        rows.append({true, g, -1});
        int n = 0;
        for (int i : std::as_const(order))
            if (categoryLabel(m_matches[i]) == g && n++ < kPerCategory)
                rows.append({false, m_matches[i].text(), i});
    }
    m_results->setRows(rows, &m_matches);
    growTo(!m_matches.isEmpty(), true);   // results arrived → grow in; query cleared → back to just the field
}

void SearchWindow::syncPreview()
{
    const int i = m_results->currentMatch();
    m_preview->showMatch(i >= 0 ? &m_matches[i] : nullptr);
}

void SearchWindow::runCurrent()
{
    const int i = m_results->currentMatch();
    if (i < 0)
        return;
    const QueryMatch match = m_matches[i];   // copy: run() may trigger matchesChanged
    if (isWebSearch(match)) {
        openWebSearch(match.data().toString());
        dismiss();
        return;
    }
    if (m_manager->run(match))
        dismiss();
}

bool SearchWindow::eventFilter(QObject *watched, QEvent *event)
{
    if (watched == m_field && event->type() == QEvent::KeyPress) {
        switch (static_cast<QKeyEvent *>(event)->key()) {
        case Qt::Key_Up: m_results->step(-1); return true;
        case Qt::Key_Down: m_results->step(+1); return true;
        case Qt::Key_Return:
        case Qt::Key_Enter: runCurrent(); return true;
        case Qt::Key_Escape: dismiss(); return true;
        default: break;
        }
    }
    return QWidget::eventFilter(watched, event);
}

bool SearchWindow::event(QEvent *event)
{
    if (event->type() == QEvent::WindowDeactivate && !m_shotMode)
        QTimer::singleShot(0, this, &SearchWindow::dismiss);   // focus loss hides
    return QWidget::event(event);
}

void SearchWindow::paintEvent(QPaintEvent *)
{
    QPainter p(this);
    p.setRenderHint(QPainter::Antialiasing);
    const QRectF P = QRectF(visiblePanel()).adjusted(0.5, 0.5, -0.5, -0.5);
    constexpr qreal radius = 12;

    // soft shadow, stacked inside the surface margin, a little heavier below
    p.setPen(Qt::NoPen);
    for (int i = Margin - 2; i > 0; i -= 2) {
        const qreal t = 1.0 - qreal(i) / Margin;
        p.setBrush(QColor(0, 0, 0, int(4 + 10 * t * t)));
        p.drawRoundedRect(P.adjusted(-i, -i * 0.6, i, i * 1.1 + 2), radius + i, radius + i);
    }

    // smoked glass body, a faint top sheen, 1 px light edge
    QPainterPath body;
    body.addRoundedRect(P, radius, radius);
    p.fillPath(body, QColor(0x1d, 0x1e, 0x21, 245));
    QLinearGradient sheen(P.topLeft(), QPointF(P.left(), P.top() + 60));
    sheen.setColorAt(0, QColor(255, 255, 255, 18));
    sheen.setColorAt(1, QColor(255, 255, 255, 0));
    p.fillPath(body, sheen);
    p.setPen(QPen(QColor(255, 255, 255, 36), 1));
    p.setBrush(Qt::NoBrush);
    p.drawPath(body);

    // magnifier glyph
    const QPointF c(P.left() + 28, P.top() + 28);
    p.setPen(QPen(QColor(0xa8, 0xa8, 0xad), 2.2, Qt::SolidLine, Qt::RoundCap));
    p.drawEllipse(c, 8, 8);
    p.drawLine(c + QPointF(5.8, 5.8), c + QPointF(12, 12));

    // hairlines: under the field (once results show), between list and preview
    if (m_open <= FieldHeight + 1)
        return;
    p.setPen(QPen(kHairline, 1));
    p.drawLine(QPointF(P.left() + 1, P.top() + 60.5), QPointF(P.right() - 1, P.top() + 60.5));
    if (!m_matches.isEmpty())
        p.drawLine(QPointF(P.left() + 316.5, P.top() + 61), QPointF(P.left() + 316.5, P.bottom() - 1));
}
