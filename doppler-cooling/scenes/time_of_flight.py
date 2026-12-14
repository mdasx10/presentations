"""Time of flight: how the NBS (now NIST) group took the molasses' temperature in 1988.

Release the atoms, let them fall through a thin probe beam, record the fluorescence against
time. A colder cloud arrives in a narrower pulse.

Computed, not their data: 160 sodium atoms with vertical velocities drawn from a 43 uK
Maxwell-Boltzmann distribution (sigma_v = 12.5 cm/s), gravity g = 9.81 m/s^2, cloud size,
probe thickness and horizontal motion ignored. The probe below is 12 mm down (as in the
NIST account); the height of the first probe above is illustrative only.
Arrival-time density for a probe h below: t(v) = (v + sqrt(v^2 + 2 g h)) / g, so
p(t) = N(v(t); 0, sigma) * (g/2 + h/t^2) with v(t) = g t / 2 - h / t.

Sections:
  1. release with the probe above: the atoms puff up a little and fall; nothing reaches it
  2. move the probe 12 mm below and load a fresh cloud
  3. release again: atoms cross the probe; the signal is a pulse
  4. compare: the pulse 240 uK would have given
"""
import numpy as np
from manim import *
from palette import GROUND, INK, MUTED, RULE, WARM, COOL
from stage import P, sw, R, LABEL, SMALL, label

config.background_color = GROUND

G = 9.81
KB, M = 1.380649e-23, 3.8175410e-26
SIG = lambda T: np.sqrt(KB * T / M)          # m/s per axis
H = 0.012                                    # m, probe below
Z_ABOVE = 8.0                                # mm, illustrative

# side view (stage px): 40 px per mm, cloud at (520, 400)
CX, CY, PXMM = 520, 400, 40.0


def zy(z_mm):
    return CY - z_mm * PXMM


rng = np.random.default_rng(1988)
N = 160
VZ = rng.normal(0, SIG(43e-6), N)            # m/s
XJ = rng.uniform(-0.9, 0.9, N)               # mm, schematic cloud width
ZJ = rng.normal(0, 0.25, N)                  # mm

# signal plot (stage px)
PX0, PX1, PY0, PY1 = 1120, 1800, 860, 340    # x: 0..110 ms
TMAX = 110.0


def px(t_ms):
    return PX0 + (PX1 - PX0) * t_ms / TMAX


def arrival_density(t_ms, T):
    t = np.asarray(t_ms) / 1000.0
    v = G * t / 2 - H / t
    s = SIG(T)
    return np.exp(-v ** 2 / (2 * s * s)) / (np.sqrt(2 * np.pi) * s) * (G / 2 + H / t ** 2) / 1000.0   # per ms


PEAK = arrival_density(np.linspace(1, TMAX, 2000), 43e-6).max()


def py(d):
    return PY0 - (PY0 - PY1) * 0.92 * d / PEAK


class TimeOfFlight(Scene):
    def construct(self):
        t = ValueTracker(0.0)                 # ms since release
        probe_z = ValueTracker(Z_ABOVE)       # mm
        run = ValueTracker(0.0)               # 0: cloud held; 1: released

        # ---------- scaffolding: mm scale, cloud, probe
        def scale():
            g = VGroup(Line(P(250, zy(Z_ABOVE + 0.5)), P(250, zy(-14)), stroke_color=RULE, stroke_width=sw(2)))
            for z in range(-12, 9, 4):
                g.add(Line(P(238, zy(z)), P(262, zy(z)), stroke_color=MUTED, stroke_width=sw(2)))
                g.add(label(f"{z:+d}" if z else "0", MUTED, SMALL).move_to(P(226, zy(z)), aligned_edge=RIGHT))
            g.add(label("mm", MUTED, SMALL).move_to(P(226, zy(-14)), aligned_edge=RIGHT))
            return g
        sc = scale()

        glow = VGroup(*[Circle(radius=R(r), stroke_width=0, fill_color=INK, fill_opacity=o).move_to(P(CX, CY))
                        for r, o in [(70, 0.05), (48, 0.08), (30, 0.14), (16, 0.3)]])
        glow_lab = label("molasses", MUTED).move_to(P(CX + 120, CY - 64), aligned_edge=LEFT)

        def probe():
            y = zy(probe_z.get_value())
            return VGroup(Rectangle(width=R(820), height=R(10), stroke_width=0, fill_color=COOL, fill_opacity=0.55).move_to(P(CX + 60, y)),
                          label("probe", COOL).move_to(P(CX + 490, y), aligned_edge=LEFT))
        pr = always_redraw(probe)

        def atoms():
            tt = t.get_value() / 1000.0
            z = ZJ + (VZ * tt - G * tt * tt / 2) * 1000.0            # mm
            g = VGroup()
            if run.get_value() < 0.5:
                return g
            for i in range(N):
                y = zy(z[i])
                if y > 1075:
                    continue
                g.add(Dot(P(CX + XJ[i] * PXMM, y), radius=R(5), color=INK, fill_opacity=0.85))
            return g
        at = always_redraw(atoms)
        self.add(sc, glow, glow_lab, pr, at)

        # ---------- 1. release, probe above
        self.next_section("Release: the atoms puff up a little and fall; none reach the probe above")
        self.play(run.animate.set_value(1.0), FadeOut(glow), run_time=0.15)
        self.play(t.animate.set_value(90), run_time=4.5, rate_func=linear)
        self.wait(0.4)

        # ---------- 2. probe below, fresh cloud
        self.next_section("Move the probe 12 millimetres below and load a fresh cloud")
        self.play(probe_z.animate.set_value(-12.0), run_time=1.4, rate_func=smooth)
        self.play(FadeIn(glow), run.animate.set_value(0.0), t.animate.set_value(0.0), run_time=0.6)
        self.wait(0.4)

        # ---------- 3. release again: the pulse
        self.next_section("Release again: atoms cross the probe, and the probe sees a pulse")
        axes = VGroup(Line(P(PX0, PY0), P(PX1, PY0), stroke_color=MUTED, stroke_width=sw(3)))
        for ms in range(0, 111, 20):
            axes.add(Line(P(px(ms), PY0 + 6), P(px(ms), PY0 + 18), stroke_color=MUTED, stroke_width=sw(2)))
            axes.add(label(str(ms), MUTED, SMALL).move_to(P(px(ms), PY0 + 44)))
        axes.add(label("ms after release", MUTED, SMALL).move_to(P(PX1, PY0 + 92), aligned_edge=RIGHT))
        axes.add(label("light from the probe", MUTED).move_to(P(PX0, PY1 - 40), aligned_edge=LEFT))
        self.play(FadeIn(axes), run_time=0.5)

        def pulse():
            tt = t.get_value()
            ts = np.linspace(1.0, max(tt, 1.05), 300)
            pts = [P(px(x), py(arrival_density(x, 43e-6))) for x in ts]
            return VMobject(stroke_color=INK, stroke_width=sw(5)).set_points_as_corners(pts)
        pul = always_redraw(pulse)

        def flash():   # the probe lights up while atoms are inside it
            tt = t.get_value() / 1000.0
            z = ZJ + (VZ * tt - G * tt * tt / 2) * 1000.0
            n_in = np.sum(np.abs(z + 12.0) < 0.6)
            return Rectangle(width=R(820), height=R(26), stroke_width=0, fill_color=INK,
                             fill_opacity=min(0.5, 0.06 * n_in)).move_to(P(CX + 60, zy(-12.0)))
        fl = always_redraw(flash)
        self.add(pul, fl)
        self.play(run.animate.set_value(1.0), FadeOut(glow), run_time=0.15)
        self.play(t.animate.set_value(TMAX), run_time=5.5, rate_func=linear)
        self.wait(0.4)

        # ---------- 4. the 240 uK comparison
        self.next_section("The pulse a 240 microkelvin cloud would give: twice as wide")
        ts = np.linspace(1.0, TMAX, 400)
        hot = DashedVMobject(VMobject(stroke_color=WARM, stroke_width=sw(4)).set_points_as_corners(
            [P(px(x), py(arrival_density(x, 240e-6))) for x in ts]), num_dashes=70)
        hot_lab = label("if 240 μK", WARM).move_to(P(px(84), py(arrival_density(84, 240e-6)) - 40), aligned_edge=LEFT)
        cold_lab = label("43 μK", INK).move_to(P(px(55) + 10, py(PEAK * 0.98)), aligned_edge=LEFT)
        self.play(Create(hot), FadeIn(hot_lab), FadeIn(cold_lab), run_time=1.6)
        self.wait(0.5)
