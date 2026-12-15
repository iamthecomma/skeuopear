// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
/* Offscreen golden checks for the scroll core (no GUI): each case runs the physics at 60 Hz and checks the
   numbers the Kvantum patch's maths gives (closed forms where they exist). Prints one CSV trajectory per case
   to argv[1] (optional) for the evidence folder. Exit 1 on any failure. */
#include "skeuoscroll.h"
#include <QtCore/QFile>
#include <QtCore/QTextStream>
#include <cmath>
#include <cstdio>
using namespace skeuoscroll;
static int fails = 0;
static QTextStream *csv = nullptr;
#define CHECK(c, ...) do { if (!(c)) { ++fails; std::printf("FAIL %s:%d " #c " ", __FILE__, __LINE__); std::printf(__VA_ARGS__); std::printf("\n"); } } while (0)
static int run(const char *name, Scroller &s, double maxS, double *peakOver = nullptr, bool *outside = nullptr)
{
    int frames = 0; double peak = 0; bool out = false;
    for (double t = 0; t < maxS && s.active(); t += 1.0 / 60, ++frames) {
        s.tick(1.0 / 60);
        const Axis &a = s.axis(1);
        peak = qMax(peak, qAbs(a.overshoot()));
        if (a.position() < a.lo() || a.position() > a.hi() || std::isnan(a.raw())) out = true;
        if (csv) *csv << name << ',' << frames << ',' << a.position() << ',' << a.overshoot() << ',' << a.mode() << '\n';
    }
    if (peakOver) *peakOver = peak;
    if (outside) *outside = out;
    return frames;
}
static void fling(Scroller &s, double pxPerEvent, int events, qint64 t0 = 0)
{
    Input b; b.phase = Input::Begin; s.handle(b, t0);
    for (int i = 1; i <= events; ++i) { Input u; u.phase = Input::Update; u.pixel = QPointF(0, -pxPerEvent); s.handle(u, t0 + 8 * i); }
    Input e; e.phase = Input::End; s.handle(e, t0 + 8 * events + 4);
}
int main(int argc, char **argv)
{
    QFile f; QTextStream ts;
    if (argc > 1) { f.setFileName(argv[1]); if (!f.open(QIODevice::WriteOnly)) { qWarning("cannot write %s", argv[1]); return 2; } ts.setDevice(&f); csv = &ts; ts << "case,frame,position,overshoot,mode\n"; }
    Params p;
    const double lam = -std::log(p.decel) * 1000.0;
    { // 1 coast in long content: total = v/lambda, ends when v < stopSpeed
        Scroller s(&p); s.axis(1).setBounds(0, 100000, 600);
        fling(s, 20, 13); // 20 px / 8 ms
        const double v0 = s.axis(1).velocity();
        CHECK(std::abs(v0 - 260 / 0.106) < 1, "v0=%.1f", v0);
        const double p0 = s.axis(1).raw();
        const int fr = run("coast", s, 10);
        const double dist = s.axis(1).raw() - p0, want = (v0 - p.stopSpeed) / lam;
        CHECK(std::abs(dist - want) / want < 0.02, "dist=%.1f want=%.1f", dist, want);
        const double tWant = std::log(v0 / p.stopSpeed) / lam;
        CHECK(std::abs(fr / 60.0 - tWant) < 0.05, "t=%.3f want=%.3f", fr / 60.0, tWant);
        std::printf("coast: v0 %.0f px/s, %.0f px in %.2f s (%d frames)\n", v0, dist, fr / 60.0, fr);
    }
    { // 2 coast into the end: bounce, overshoot <= view/2, settles on hi, position() never leaves bounds
        Scroller s(&p); s.axis(1).setBounds(0, 500, 600);
        fling(s, 30, 13);
        double peak; bool out;
        const int fr = run("bounce-end", s, 5, &peak, &out);
        CHECK(!out, "position left bounds");
        CHECK(peak > 5 && peak <= 300, "peak=%.1f", peak);
        CHECK(s.axis(1).raw() == 500 && s.axis(1).mode() == Axis::Idle, "raw=%.2f mode=%d", s.axis(1).raw(), s.axis(1).mode());
        CHECK(fr / 60.0 < 1.5, "settle %.2f s", fr / 60.0);
        std::printf("bounce: peak overshoot %.1f px, settled in %.2f s\n", peak, fr / 60.0);
    }
    { // 3 the same with Bounce off: stops dead on the end
        Params q = p; q.bounce = false;
        Scroller s(&q); s.axis(1).setBounds(0, 500, 600);
        fling(s, 30, 13);
        double peak; bool out; run("nobounce", s, 5, &peak, &out);
        CHECK(peak == 0 && s.axis(1).raw() == 500, "peak=%.1f raw=%.1f", peak, s.axis(1).raw());
    }
    { // 4 dragging past the top: rubber gives less than the finger, divided by the speed factor
        Scroller s(&p); s.setGain(1, 3.2); s.axis(1).setBounds(0, 500, 600);
        Input b; b.phase = Input::Begin; s.handle(b, 0);
        for (int i = 1; i <= 20; ++i) { Input u; u.phase = Input::Update; u.pixel = QPointF(0, 10); s.handle(u, 8 * i); }
        const double o = s.axis(1).overshoot(), raw = s.axis(1).raw();
        CHECK(std::abs(raw - (-200)) < 0.01, "raw=%.2f (200 finger px past top, 1:1)", raw);
        CHECK(o < 0 && o > -200 && std::abs(o - Axis::rubber(-200, 600, 0.55)) < 1e-9, "o=%.2f", o);
        Input e; e.phase = Input::End; s.handle(e, 400);
        CHECK(s.axis(1).mode() == Axis::Spring, "mode=%d", s.axis(1).mode());
        run("pull-top", s, 3);
        CHECK(s.axis(1).raw() == 0, "raw=%.2f", s.axis(1).raw());
        std::printf("pull: 200 px past top shows %.1f px of gap\n", -o);
    }
    { // 5 wheel notch: 60 px glide, reaches target in ~ tau*ln(60/0.4)
        Scroller s(&p); s.axis(1).setBounds(0, 1000, 600); s.setNotch(1, 60);
        Input w; w.angle = QPointF(0, -120);
        CHECK(classify(w) == Kind::WheelNotch, "classify");
        s.handle(w, 0);
        const int fr = run("wheel", s, 2);
        CHECK(s.axis(1).raw() == 60, "raw=%.2f", s.axis(1).raw());
        const double tWant = p.wheelMs / 1000.0 * std::log(60 / 0.4);
        CHECK(std::abs(fr / 60.0 - tWant) < 2.0 / 60, "t=%.3f want=%.3f", fr / 60.0, tWant);
        // two quick notches add up; a notch past the end clamps
        s.handle(w, 500); s.handle(w, 510); run("wheel2", s, 2);
        CHECK(s.axis(1).raw() == 180, "raw=%.2f", s.axis(1).raw());
        for (int i = 0; i < 30; ++i) s.handle(w, 600 + i);
        run("wheel-end", s, 3);
        CHECK(s.axis(1).raw() == 1000, "raw=%.2f", s.axis(1).raw());
    }
    { // 6 SmoothScroll=false: a notch jumps
        Params q = p; q.smoothWheel = false; Scroller s(&q); s.axis(1).setBounds(0, 1000, 600); s.setNotch(1, 60);
        Input w; w.angle = QPointF(0, -120); s.handle(w, 0);
        CHECK(s.axis(1).raw() == 60 && !s.active(), "raw=%.2f", s.axis(1).raw());
    }
    { // 7 classifier + platform momentum + slow lift = no coast; Momentum off = no coast
        Input m; m.phase = Input::Momentum; m.pixel = QPointF(0, 5);
        CHECK(classify(m) == Kind::Ignore, "momentum");
        Input px; px.pixel = QPointF(0, 3); CHECK(classify(px) == Kind::TouchMove, "phaseless pixel");
        Scroller s(&p); s.axis(1).setBounds(0, 1000, 600);
        Input b; b.phase = Input::Begin; s.handle(b, 0);
        Input u; u.phase = Input::Update; u.pixel = QPointF(0, -1); s.handle(u, 10);
        Input e; e.phase = Input::End; s.handle(e, 300); // lifted 290 ms after the last move
        CHECK(!s.active(), "coasted after a still lift");
        Params q = p; q.momentum = false; Scroller s2(&q); s2.axis(1).setBounds(0, 100000, 600);
        fling(s2, 20, 13); CHECK(!s2.active(), "coasted with Momentum off");
    }
    { // 8 phase-less touchpad (X11/injected): the gap timer ends the gesture and it coasts
        Scroller s(&p); s.axis(1).setBounds(0, 100000, 600);
        for (int i = 1; i <= 13; ++i) { Input u; u.pixel = QPointF(0, -20); s.handle(u, 8 * i); }
        CHECK(s.needsGapTimer(), "gap timer");
        s.gapTimeout(8 * 13 + 70);
        CHECK(s.axis(1).mode() == Axis::Coast, "mode=%d", s.axis(1).mode());
    }
    { // 9 an external move (keyboard, bar drag) drops our motion
        Scroller s(&p); s.axis(1).setBounds(0, 100000, 600); fling(s, 20, 13);
        s.tick(1.0 / 60); s.axis(1).syncExternal(42); CHECK(!s.active() && s.axis(1).raw() == 42, "external");
    }
    std::printf(fails ? "%d FAILED\n" : "all passed\n", fails);
    return fails ? 1 : 0;
}
