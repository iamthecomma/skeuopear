/*
    Skeuopear Maximise — maximise "complete" (review 2 R2-5): while the frame grows (or shrinks), the OLD layout fades
    out and the NEW one appears, BOTH at scale 1. Contents are never stretched (user 2026-12-12), not even before the
    app has drawn its new size: the frame geometry changes only once the app committed it, and until then the window is
    painted untouched.
    SPDX-License-Identifier: GPL-3.0-or-later

    Why C++: a KWin script can shape only ONE layer with its shader (CrossFadeEffect draws the live window unshaped);
    plan status/RUN2/R2K-maximise-complete.md. Layers per frame, both on one quad U = union(old frame, new frame) + shadow:
      (a) live window -> our texture -> live.frag (skeuopear_zoom's zoom.frag): frame V moves old -> new, title bar
          nine-sliced, body at scale 1 anchored top-left, app background where the app has drawn nothing, own shadow;
      (b) snapshot taken at windowMaximizedStateAboutToChange -> old.frag: old body at scale 1 anchored to V's
          top-left, only inside V's body, opacity 1 -> 0.
    Reduce Motion (MOTION1, D4/alone.4): kwinrc [Effect-skeuopear_maximise] ReduceMotion (mirrored from skeuopearrc
    [Motion] by /usr/libexec/skeuopear/motion-sync, then KWin's reconfigureEffect -> reconfigure() here): the frame is at
    its new size at once and the old layout cross-fades out over the new one, both at scale 1, in 150 ms.
    Internal KWin API: built for ONE KWin version; refuses to load in any other (then skeuopear_zoom's shader-only B'
    animates maximise, it checks effects.isEffectLoaded("skeuopear_maximise")).
*/
#include <effect/effect.h>
#include <effect/effecthandler.h>
#include <effect/effectwindow.h>

#include <core/colorspace.h>
#include <core/output.h>
#include <core/pixelgrid.h>
#include <core/rendertarget.h>
#include <core/renderviewport.h>
#include <opengl/glframebuffer.h>
#include <opengl/glshader.h>
#include <opengl/glshadermanager.h>
#include <opengl/gltexture.h>
#include <opengl/glutils.h>
#include <opengl/glvertexbuffer.h>
#include <scene/item.h>
#include <scene/windowitem.h>

#include <KConfigGroup>
#include <KSharedConfig>

#include <QCoreApplication>
#include <QLoggingCategory>
#include <QTimer>

#include <chrono>
#include <map>

Q_LOGGING_CATEGORY(SKM, "skeuopear.maximise", QtInfoMsg)

namespace KWin
{

using Clock = std::chrono::steady_clock;

class MaximiseEffect : public Effect
{
    Q_OBJECT
public:
    MaximiseEffect();
    ~MaximiseEffect() override;
    static bool supported();

    void prePaintWindow(RenderView *view, EffectWindow *w, WindowPrePaintData &data) override;
    bool drawWindow(const RenderTarget &renderTarget, const RenderViewport &viewport, EffectWindow *w, int mask, const Region &deviceRegion, WindowPaintData &data) override;
    void postPaintScreen() override;
    bool isActive() const override;
    void reconfigure(ReconfigureFlags flags) override;
    int requestedEffectChainPosition() const override { return 60; }

private:
    struct Layer {
        std::unique_ptr<GLTexture> tex;
        std::unique_ptr<GLFramebuffer> fbo;
        RectF expanded, frame, contents; // contents: client rect, px from the frame's top-left
    };
    struct Anim {
        Layer old, live;
        RectF from, to;
        Clock::time_point start, pendingSince;
        std::chrono::milliseconds duration{200};
        bool pending = false, running = false;
        std::unique_ptr<ItemEffect> keep;
    };

    void manage(EffectWindow *w);
    void aboutToChange(EffectWindow *w);
    void geometryChanged(EffectWindow *w, const RectF &old);
    bool capture(EffectWindow *w, Layer &layer);
    void drawLayer(GLShader *shader, GLTexture *tex, const RectF &U, const RenderTarget &rt, const RenderViewport &vp, const Region &deviceRegion, const WindowPaintData &data);
    RectF currentRect(const Anim &a) const;
    static qreal linear(const Anim &a);

    std::map<EffectWindow *, Anim> m_anims;
    std::unique_ptr<GLShader> m_liveShader, m_oldShader;
    bool m_guard = false;
    bool m_reduce = false; // Reduce Motion
    int m_frames = 0;
    std::chrono::nanoseconds m_drawCost{0};
};

static QVector4D v4(const RectF &r) { return QVector4D(r.x(), r.y(), r.width(), r.height()); }

MaximiseEffect::MaximiseEffect()
{
    const ShaderTraits traits = ShaderTrait::MapTexture | ShaderTrait::Modulate | ShaderTrait::AdjustSaturation;
    m_liveShader = ShaderManager::instance()->generateShaderFromFile(traits, QString(), QStringLiteral(":/effects/skeuopear_maximise/shaders/live.frag"));
    m_oldShader = ShaderManager::instance()->generateShaderFromFile(traits, QString(), QStringLiteral(":/effects/skeuopear_maximise/shaders/old.frag"));
    if (!m_liveShader || !m_oldShader) {
        qCWarning(SKM) << "skeuopear_maximise: shader compile failed, effect stays idle";
        m_liveShader.reset();
        m_oldShader.reset();
        return;
    }
    connect(effects, &EffectsHandler::windowAdded, this, &MaximiseEffect::manage);
    connect(effects, &EffectsHandler::windowDeleted, this, [this](EffectWindow *w) {
        if (auto it = m_anims.find(w); it != m_anims.end()) {
            effects->makeOpenGLContextCurrent(); // the layers' textures/FBOs are freed here, outside a paint pass (RVJ)
            m_anims.erase(it);
            effects->addRepaintFull();
        }
    });
    for (EffectWindow *w : effects->stackingOrder()) {
        manage(w);
    }
    reconfigure(ReconfigureAll);
    qCInfo(SKM) << "skeuopear_maximise: loaded in KWin" << QCoreApplication::applicationVersion() << "factor" << effects->animationTimeFactor()
                << "reduce motion" << m_reduce;
}

void MaximiseEffect::reconfigure(ReconfigureFlags)
{
    // kwinrc is KWin's own shared config; reparse so a key written by another process (motion-sync) is seen
    KSharedConfig::Ptr cfg = KSharedConfig::openConfig(QStringLiteral("kwinrc"));
    cfg->reparseConfiguration();
    m_reduce = cfg->group(QStringLiteral("Effect-skeuopear_maximise")).readEntry("ReduceMotion", false);
    qCInfo(SKM) << "skeuopear_maximise: reconfigure, reduce motion" << m_reduce;
}

MaximiseEffect::~MaximiseEffect()
{
    effects->makeOpenGLContextCurrent();
    m_anims.clear();
}

bool MaximiseEffect::supported()
{
    const QString running = QCoreApplication::applicationVersion();
    if (running != QLatin1String(SKEUOPEAR_KWIN_VERSION)) {
        qCWarning(SKM) << "skeuopear_maximise: built for KWin" << SKEUOPEAR_KWIN_VERSION << "but KWin is" << running
                       << "- not loading (rebuild it; skeuopear_zoom keeps the shader-only maximise B')";
        return false;
    }
    return effects->isOpenGLCompositing();
}

void MaximiseEffect::manage(EffectWindow *w)
{
    connect(w, &EffectWindow::windowMaximizedStateAboutToChange, this, &MaximiseEffect::aboutToChange);
    connect(w, &EffectWindow::windowFrameGeometryChanged, this, &MaximiseEffect::geometryChanged);
}

bool MaximiseEffect::capture(EffectWindow *w, Layer &layer)
{
    const qreal scale = w->screen() ? w->screen()->scale() : 1.0;
    const RectF geo = snapToPixels(w->expandedGeometry(), scale);
    const QSize size = (geo.size() * scale).toSize();
    if (size.isEmpty()) {
        return false;
    }
    if (!layer.tex || layer.tex->size() != size) {
        layer.fbo.reset();
        layer.tex = GLTexture::allocate(GL_RGBA8, size);
        if (!layer.tex) {
            return false;
        }
        layer.tex->setFilter(GL_LINEAR);
        layer.tex->setWrapMode(GL_CLAMP_TO_EDGE);
        layer.tex->setContentTransform(OutputTransform::Normal);
        layer.fbo = std::make_unique<GLFramebuffer>(layer.tex.get());
        if (!layer.fbo->valid()) {
            layer.fbo.reset();
            layer.tex.reset();
            return false;
        }
    }
    // backdrop effects (blur, contrast) must not run outside the normal paint cycle (as CrossFadeEffect does)
    const QVariant blur = w->data(WindowForceBlurRole), contrast = w->data(WindowForceBackgroundContrastRole);
    w->setData(WindowForceBlurRole, QVariant());
    w->setData(WindowForceBackgroundContrastRole, QVariant());
    RenderTarget rt(layer.fbo.get());
    RenderViewport vp(geo, scale, rt, QPoint());
    GLFramebuffer::pushFramebuffer(layer.fbo.get());
    glClearColor(0.0, 0.0, 0.0, 0.0);
    glClear(GL_COLOR_BUFFER_BIT);
    WindowPaintData data;
    data.setOpacity(1.0);
    m_guard = true;
    const bool ok = effects->drawWindow(rt, vp, w, PAINT_WINDOW_TRANSFORMED | PAINT_WINDOW_TRANSLUCENT, Region::infinite(), data);
    m_guard = false;
    GLFramebuffer::popFramebuffer();
    w->setData(WindowForceBlurRole, blur);
    w->setData(WindowForceBackgroundContrastRole, contrast);
    layer.expanded = geo;
    layer.frame = w->frameGeometry();
    layer.contents = w->hasDecoration() ? w->contentsRect() : RectF(QPointF(0, 0), layer.frame.size());
    return ok;
}

void MaximiseEffect::aboutToChange(EffectWindow *w)
{
    if (!m_liveShader || !w->isVisible() || w->isMinimized() || w->isUserMove() || w->isUserResize()
        || (!w->isNormalWindow() && !w->isDialog())) {
        return;
    }
    Anim &a = m_anims[w];
    effects->makeOpenGLContextCurrent();
    if (a.running) {
        // maximised again mid-way: the old layer stays the snapshot we have, the frame restarts from where it is drawn
        a.from = currentRect(a);
    } else if (!capture(w, a.old)) {
        qCWarning(SKM) << "skeuopear_maximise: snapshot failed for" << w->caption();
        m_anims.erase(w);
        return;
    }
    a.pending = true;
    a.pendingSince = Clock::now();
    qCInfo(SKM) << "skeuopear_maximise: about to change" << w->caption() << "frame" << a.old.frame << "contents" << a.old.contents;
    // the app may never commit a new size (fixed-size window): drop the snapshot after 1.5 s
    // (only the timer of the LATEST snapshot may drop it: an older one from a double toggle must not, RVJ)
    QTimer::singleShot(1500, this, [this, w, since = a.pendingSince]() {
        auto it = m_anims.find(w);
        if (it != m_anims.end() && it->second.pending && !it->second.running && it->second.pendingSince == since) {
            effects->makeOpenGLContextCurrent();
            m_anims.erase(it);
            qCInfo(SKM) << "skeuopear_maximise: no new size in 1.5 s, snapshot dropped";
        }
    });
}

void MaximiseEffect::geometryChanged(EffectWindow *w, const RectF &old)
{
    auto it = m_anims.find(w);
    if (it == m_anims.end()) {
        return;
    }
    Anim &a = it->second;
    const RectF now = w->frameGeometry();
    if (a.running && !a.pending) {
        a.to = now; // a later settle (position after size): follow it, keep the timing
        return;
    }
    if (!a.pending || (std::abs(now.width() - old.width()) < 2 && std::abs(now.height() - old.height()) < 2)) {
        return;
    }
    const bool grow = now.width() * now.height() >= old.width() * old.height();
    a.from = m_reduce ? now : a.running ? currentRect(a) : old; // Reduce Motion: no frame travel, only the cross-fade
    a.to = now;
    a.duration = animationTime(std::chrono::milliseconds(m_reduce ? 150 : grow ? 200 : 176)); // RUN 1 FINAL: Mac timing x0.8
    a.start = Clock::now();
    a.pending = false;
    a.running = true;
    a.keep = std::make_unique<ItemEffect>(w->windowItem());
    qCInfo(SKM) << "skeuopear_maximise: start" << (grow ? "maximise" : "restore") << (m_reduce ? "(reduce motion: fade)" : "") << w->caption() << a.from << "->" << a.to
                << a.duration.count() << "ms (factor" << effects->animationTimeFactor() << ") after"
                << std::chrono::duration_cast<std::chrono::milliseconds>(a.start - a.pendingSince).count() << "ms";
    effects->addRepaintFull();
}

qreal MaximiseEffect::linear(const Anim &a)
{
    const auto el = std::chrono::duration_cast<std::chrono::microseconds>(Clock::now() - a.start).count();
    return a.duration.count() > 0 ? std::clamp(el / (a.duration.count() * 1000.0), 0.0, 1.0) : 1.0;
}

RectF MaximiseEffect::currentRect(const Anim &a) const
{
    const qreal t = linear(a), e = 1.0 - std::pow(1.0 - t, 3.0); // OutCubic, as skeuopear_zoom
    return RectF(a.from.x() + (a.to.x() - a.from.x()) * e, a.from.y() + (a.to.y() - a.from.y()) * e,
                 a.from.width() + (a.to.width() - a.from.width()) * e, a.from.height() + (a.to.height() - a.from.height()) * e);
}

void MaximiseEffect::prePaintWindow(RenderView *view, EffectWindow *w, WindowPrePaintData &data)
{
    if (auto it = m_anims.find(w); it != m_anims.end() && it->second.running) {
        data.setTransformed();
        data.setTranslucent();
    }
    effects->prePaintWindow(view, w, data);
}

void MaximiseEffect::drawLayer(GLShader *shader, GLTexture *tex, const RectF &U, const RenderTarget &rt, const RenderViewport &vp, const Region &deviceRegion, const WindowPaintData &data)
{
    const qreal scale = vp.scale();
    const QMatrix4x4 m = tex->matrix(NormalizedCoordinates);
    // texcoords run screen-down over U, then through the texture's own matrix; the shaders undo it with flipY
    auto tc = [&](float u, float v) { const QPointF p = m.map(QPointF(u, v)); return QVector2D(p.x(), p.y()); };
    const float x0 = U.left() * scale, y0 = U.top() * scale, x1 = U.right() * scale, y1 = U.bottom() * scale;
    const GLVertex2D q[6] = {{{x0, y0}, tc(0, 0)}, {{x1, y0}, tc(1, 0)}, {{x1, y1}, tc(1, 1)},
                             {{x0, y0}, tc(0, 0)}, {{x1, y1}, tc(1, 1)}, {{x0, y1}, tc(0, 1)}};
    GLVertexBuffer *vbo = GLVertexBuffer::streamingBuffer();
    vbo->reset();
    vbo->setAttribLayout(std::span(GLVertexBuffer::GLVertex2DLayout), sizeof(GLVertex2D));
    const auto map = vbo->map<GLVertex2D>(6);
    if (!map) {
        return;
    }
    std::copy(std::begin(q), std::end(q), map->begin());
    vbo->unmap();
    vbo->bindArrays();
    const qreal rgb = data.brightness() * data.opacity(), a = data.opacity();
    const auto toXYZ = rt.colorDescription()->containerColorimetry().toXYZ();
    shader->setUniform(GLShader::Mat4Uniform::ModelViewProjectionMatrix, vp.projectionMatrix());
    shader->setUniform(GLShader::Vec4Uniform::ModulationConstant, QVector4D(rgb, rgb, rgb, a));
    shader->setUniform(GLShader::FloatUniform::Saturation, data.saturation());
    shader->setUniform(GLShader::Vec3Uniform::PrimaryBrightness, QVector3D(toXYZ(1, 0), toXYZ(1, 1), toXYZ(1, 2)));
    shader->setUniform("flipY", m.map(QPointF(0, 0)).y() > 0.5 ? 1.0f : 0.0f);
    shader->setUniform("quad", v4(U));
    shader->setColorspaceUniforms(ColorDescription::sRGB, rt.colorDescription(), RenderingIntent::Perceptual);
    const bool clipping = deviceRegion != Region::infinite();
    const Region clip = clipping ? vp.transform().map(deviceRegion, rt.transformedSize()) : Region::infinite();
    if (clipping) {
        glEnable(GL_SCISSOR_TEST);
    }
    glEnable(GL_BLEND);
    glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    tex->bind();
    vbo->draw(clip, GL_TRIANGLES, 0, 6, clipping);
    tex->unbind();
    glDisable(GL_BLEND);
    if (clipping) {
        glDisable(GL_SCISSOR_TEST);
    }
    vbo->unbindArrays();
}

bool MaximiseEffect::drawWindow(const RenderTarget &renderTarget, const RenderViewport &viewport, EffectWindow *w, int mask, const Region &deviceRegion, WindowPaintData &data)
{
    auto it = m_anims.find(w);
    if (m_guard || it == m_anims.end() || !it->second.running) {
        return effects->drawWindow(renderTarget, viewport, w, mask, deviceRegion, data);
    }
    const auto t0 = Clock::now();
    Anim &a = it->second;
    if (!capture(w, a.live)) { // the live window, every frame (it may still be drawing its new size)
        return effects->drawWindow(renderTarget, viewport, w, mask, deviceRegion, data);
    }
    const qreal t = linear(a), e = 1.0 - std::pow(1.0 - t, 3.0);
    const RectF V = currentRect(a);
    const RectF N = a.live.frame, C = a.live.contents;
    const qreal pad = 40.0; // room for the drawn shadow
    const RectF U = RectF(a.from | N).adjusted(-pad, -pad, pad, pad);
    const QVector4D borders(C.x(), C.y(), N.width() - C.right(), N.height() - C.bottom());
    const RectF screen = RectF(effects->virtualScreenGeometry());
    auto radiusOf = [&](const RectF &r) { return r.width() >= screen.width() - 2 ? 0.0 : 4.0; };
    const float radius = radiusOf(a.from) + (radiusOf(a.to) - radiusOf(a.from)) * e;

    // (a) live: frame V, nine-sliced bar, body at scale 1, app background where nothing is drawn yet
    ShaderManager::instance()->pushShader(m_liveShader.get());
    m_liveShader->setUniform("progress", float(e));
    m_liveShader->setUniform("src", v4(a.live.expanded));
    m_liveShader->setUniform("oldR", v4(a.from));
    m_liveShader->setUniform("newR", v4(N));
    m_liveShader->setUniform("borders", borders);
    m_liveShader->setUniform("drawn", QVector2D(0, 0));
    m_liveShader->setUniform("zones", QVector4D(110, 110, std::min(220.0, N.width() / 4), 110));
    m_liveShader->setUniform("radius", radius);
    m_liveShader->setUniform("debug", 0.0f);
    m_liveShader->setUniform("fadeIn", 0.0f); // the old layer fades over it instead
    drawLayer(m_liveShader.get(), a.live.tex.get(), U, renderTarget, viewport, deviceRegion, data);
    ShaderManager::instance()->popShader();

    // (b) old: snapshot body at scale 1 from V's top-left, inside V's body, opacity 1 -> 0 (gone at 70 % of the time)
    const qreal s = std::clamp(t / 0.7, 0.0, 1.0);
    const float alpha = 1.0 - s * s * (3.0 - 2.0 * s);
    if (alpha > 0.0f) {
        ShaderManager::instance()->pushShader(m_oldShader.get());
        m_oldShader->setUniform("V", v4(V));
        m_oldShader->setUniform("src", v4(a.old.expanded));
        m_oldShader->setUniform("oldR", v4(a.old.frame));
        m_oldShader->setUniform("oldBody", v4(a.old.contents));
        m_oldShader->setUniform("borders", borders);
        m_oldShader->setUniform("radius", radius);
        m_oldShader->setUniform("alpha", alpha);
        drawLayer(m_oldShader.get(), a.old.tex.get(), U, renderTarget, viewport, deviceRegion, data);
        ShaderManager::instance()->popShader();
    }
    m_drawCost += Clock::now() - t0;
    m_frames++;
    return true;
}

void MaximiseEffect::postPaintScreen()
{
    bool any = false;
    for (auto it = m_anims.begin(); it != m_anims.end();) {
        Anim &a = it->second;
        if (a.running && linear(a) >= 1.0) {
            qCInfo(SKM) << "skeuopear_maximise: done" << it->first->caption() << "frames" << m_frames << "avg draw"
                        << (m_frames ? std::chrono::duration<double, std::milli>(m_drawCost).count() / m_frames : 0.0) << "ms";
            m_frames = 0;
            m_drawCost = {};
            it = m_anims.erase(it);
            effects->addRepaintFull();
            continue;
        }
        any |= a.running;
        ++it;
    }
    if (any) {
        effects->addRepaintFull();
    }
    effects->postPaintScreen();
}

bool MaximiseEffect::isActive() const
{
    return !m_anims.empty();
}

} // namespace KWin

#ifdef SKEUOPEAR_TEST_FAKE_IID
#undef EffectPluginFactory_iid
#define EffectPluginFactory_iid "org.kde.kwin.EffectPluginFactory" "6.8.3"
#endif
KWIN_EFFECT_FACTORY_SUPPORTED(KWin::MaximiseEffect, "metadata.json", return KWin::MaximiseEffect::supported();)

#include "maximise.moc"
