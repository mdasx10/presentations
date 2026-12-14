"""Optical molasses, simulated: 1000 sodium atoms in six red-detuned beams.

Data: scenes/data/molasses.json, written by tools/make_molasses_data.js (exact event-by-event
Monte Carlo of the two-level, low-intensity model; delta = -Gamma/2, s = 0.1 per beam,
initial spread 0.8 m/s per axis). 600 of the atoms are drawn; the temperature uses all 1000.
The velocity plane matches PhotonKicks (same centre and scale) so the slides stay registered.

Sections:
  1. lasers on: the cloud of velocities shrinks (0 -> 90 us)
  2. ...and stops shrinking (90 -> 300 us), at the Doppler temperature
  3. zoom in 5x on one atom near the middle (300 -> 303 us): every photon is a visible kick
"""
import json
import os
import numpy as np
from manim import *
from palette import GROUND, INK, MUTED, RULE, WARM, COOL, ROSE
from stage import P, sw, R, LABEL, SMALL, BIG, label, PLANE_CX, PLANE_CY, PLANE_S, VR

config.background_color = GROUND

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "molasses.json")))
T_US = np.array(D["t_us"])                     # sample times, us
DOTS = np.array(D["dots"])                     # (600, nS, 2) cm/s
TK = np.array(D["T_uK"])                       # temperature per sample, uK
TK_SMOOTH = np.convolve(np.pad(TK, 5, mode="edge"), np.ones(11) / 11, mode="valid")
TRACES = {int(k): np.array(v) for k, v in D["traces"].items()}   # [t_us, vx, vy] per event
T_THEORY = D["T_theory_uK"]
DT = T_US[1] - T_US[0]

# temperature plot (stage px)
TX0, TX1, TY0, TY1 = 1520, 1850, 940, 640      # x: 0..300 us, y: log T from 100 uK (bottom) to 3 mK (top)
LT0, LT1 = np.log10(100), np.log10(3000)


def ty(T_uK):
    return TY0 + (TY1 - TY0) * (np.log10(T_uK) - LT0) / (LT1 - LT0)


def tx(t_us):
    return TX0 + (TX1 - TX0) * min(t_us, 300) / 300


class Molasses(Scene):
    def construct(self):
        t = ValueTracker(0.0)          # simulated time, us
        S = ValueTracker(PLANE_S)      # px per cm/s
        focus = ValueTracker(0.0)      # 0: all atoms alike; 1: the traced atom highlighted

        def X(vx):
            return PLANE_CX + vx * S.get_value()

        def Y(vy):
            return PLANE_CY - vy * S.get_value()

        def sample(i):
            k = t.get_value() / DT
            j = int(np.floor(k)); f = k - j
            if j >= len(T_US) - 1:
                return DOTS[i, -1]
            return DOTS[i, j] * (1 - f) + DOTS[i, j + 1] * f

        def traced(i):
            tr = TRACES[i]; j = np.searchsorted(tr[:, 0], t.get_value(), side="right") - 1
            return tr[max(j, 0), 1:]

        # ---------- scaffolding
        def axes():
            g = VGroup()
            g.add(Line(P(330, PLANE_CY), P(1390, PLANE_CY), stroke_color=RULE, stroke_width=sw(2)))
            g.add(Line(P(PLANE_CX, 120), P(PLANE_CX, 1000), stroke_color=RULE, stroke_width=sw(2)))
            step = 100 if S.get_value() < 4 else 20
            for m in range(-15, 16):
                v = m * step; x = X(v)
                if 340 <= x <= 1380 and abs(v) <= 300:
                    g.add(Line(P(x, PLANE_CY + 6), P(x, PLANE_CY + 18), stroke_color=MUTED, stroke_width=sw(2)))
                    txt = (f"{v / 100:+.0f}" if step == 100 else f"{v / 100:+.1f}") if v else "0"
                    g.add(label(txt, MUTED, SMALL).move_to(P(x, PLANE_CY + 44)))
            return g
        grid = always_redraw(axes)
        vlab = label("velocity (m/s)", MUTED, SMALL).move_to(P(1290, 652))
        what = label("each dot: one atom's velocity", MUTED).move_to(P(140, 170), aligned_edge=LEFT)

        # six beams, shown as the facing pair along x (the same on y and z)
        b1 = Arrow(P(1500, 150), P(1650, 150), buff=0, color=ROSE, stroke_width=sw(6), max_tip_length_to_length_ratio=0.2)
        b2 = Arrow(P(1860, 150), P(1710, 150), buff=0, color=COOL, stroke_width=sw(6), max_tip_length_to_length_ratio=0.2)
        beams = VGroup(b1, b2).set_opacity(0.22)
        beam_lab = label("6 beams, off", MUTED).move_to(P(1680, 104))

        # dots
        dots = VGroup(*[Dot(P(0, 0), radius=R(5), color=INK, fill_opacity=0.7) for _ in range(len(DOTS))])

        def place(g):
            fo = focus.get_value()
            for i, d in enumerate(g):
                v = traced(i) if (fo > 0 and i in TRACES) else sample(i)
                d.move_to(P(X(v[0]), Y(v[1])))
                d.set_fill(opacity=0.7 * (1 - 0.72 * fo))
        dots.add_updater(place)
        place(dots)

        # temperature panel
        tlab = label("temperature", MUTED).move_to(P(1520, 330), aligned_edge=LEFT)

        def readout():
            k = min(int(round(t.get_value() / DT)), len(TK) - 1)
            T = TK_SMOOTH[k]
            s = f"{T / 1000:.1f} mK" if T >= 1000 else f"{T:.0f} μK"
            tt = t.get_value()
            ts = f"t = {tt:.0f} μs" if tt <= 300 else f"t = {tt:.1f} μs"
            return VGroup(label(s, INK, BIG).move_to(P(1520, 400), aligned_edge=LEFT),
                          label(ts, MUTED, SMALL).move_to(P(1520, 470), aligned_edge=LEFT))
        read = always_redraw(readout)

        def tplot():
            g = VGroup(Line(P(TX0, TY0), P(TX1, TY0), stroke_color=RULE, stroke_width=sw(2)))
            for T, s in [(3000, "3 mK"), (1000, "1 mK"), (300, "0.3 mK"), (100, "0.1 mK")]:
                g.add(Line(P(TX0, ty(T)), P(TX1, ty(T)), stroke_color=RULE, stroke_width=sw(1.5), stroke_opacity=0.6))
                g.add(label(s, MUTED, SMALL).move_to(P(TX0 - 12, ty(T)), aligned_edge=RIGHT))
            k = int(np.floor(min(t.get_value(), 300) / DT)) + 1
            if k >= 2:
                pts = [P(tx(T_US[j]), ty(TK_SMOOTH[j])) for j in range(min(k, len(TK)))]
                g.add(VMobject(stroke_color=INK, stroke_width=sw(4)).set_points_as_corners(pts))
            return g
        plot = always_redraw(tplot)
        tax = label("time →", MUTED, SMALL).move_to(P(TX1, TY0 + 34), aligned_edge=RIGHT)
        self.add(grid, vlab, what, beams, beam_lab, dots, tlab, read, plot, tax)

        # ---------- 1. lasers on, cloud shrinks
        self.next_section("Lasers on: the cloud of velocities shrinks")
        on_lab = label("6 beams, on", INK).move_to(beam_lab.get_center())
        self.play(beams.animate.set_opacity(1), FadeOut(beam_lab), FadeIn(on_lab), run_time=0.5)
        slow = label("slow motion", MUTED, SMALL).move_to(P(1520, 510), aligned_edge=LEFT)
        self.play(FadeIn(slow), run_time=0.3)
        self.play(t.animate.set_value(90), run_time=5.0, rate_func=linear)
        self.wait(0.4)

        # ---------- 2. stops shrinking
        self.next_section("And then it stops shrinking: the temperature levels off near 235 microkelvin")
        self.play(t.animate.set_value(300), run_time=4.0, rate_func=linear)
        floor = DashedLine(P(TX0, ty(T_THEORY)), P(TX1, ty(T_THEORY)), dash_length=0.1,
                           stroke_color=WARM, stroke_width=sw(3)).set_z_index(3)
        floor_lab = label("235 μK", WARM).next_to(floor, DOWN, buff=0.12).align_to(floor, RIGHT)
        self.play(Create(floor), FadeIn(floor_lab), run_time=0.8)
        self.wait(0.4)

        # ---------- 3. zoom in on one atom
        self.next_section("Zoom in five times on one atom: every photon is a kick, and it never sits still")
        AID = sorted(TRACES)[0]
        self.play(S.animate.set_value(PLANE_S * 5), focus.animate.set_value(1.0), FadeOut(what), run_time=1.6, rate_func=smooth)

        def mk():
            tr = TRACES[AID]
            j = np.searchsorted(tr[:, 0], t.get_value(), side="right")
            pts = [P(X(p[1]), Y(p[2])) for p in tr[:max(j, 1)]]
            if len(pts) < 2:
                pts = pts * 2
            return VMobject(stroke_color=WARM, stroke_width=sw(3), stroke_opacity=0.9).set_points_as_corners(pts)
        trail = always_redraw(mk)
        head = always_redraw(lambda: Dot(P(X(traced(AID)[0]), Y(traced(AID)[1])), radius=R(11), color=WARM))
        kick = VGroup(Line(P(1100, 960), P(1100 + VR * PLANE_S * 5, 960), stroke_color=INK, stroke_width=sw(4)),
                      label("one photon kick", MUTED, SMALL).move_to(P(1100 + VR * PLANE_S * 5 + 16, 960), aligned_edge=LEFT))
        self.add(trail, head)
        self.play(FadeIn(kick), FadeIn(head), run_time=0.4)
        self.play(t.animate.set_value(303), run_time=6.0, rate_func=linear)
        self.wait(0.5)
