"""Force on a two-level sodium atom in 1D optical molasses, against its velocity.

Low-intensity model, laser tuned Gamma/2 below resonance. Each beam's push is a
Lorentzian in the frequency the atom sees; a velocity v shifts that by k v
(1.70 MHz per m/s at 589 nm), so in velocity the peak sits at |delta|/k = 2.885 m/s.
Force is in units of one beam's maximum push (hbar k times its peak scattering rate).

Sections (one presenter advance each):
  1. push from the beam coming from the right (pushes left)
  2. push from the beam coming from the left (pushes right)
  3. the two pushes added; the atom from the previous slide (v = +1.5 m/s)
  4. zoom in near v = 0: the sum is a straight line through zero

Stage layout (1920 x 1080 px) is mirrored in index.html, #force-curve.
"""
import numpy as np
from manim import *
from palette import GROUND, INK, MUTED, RULE, WARM, COOL, ROSE

config.background_color = GROUND

V0 = 2.885          # |delta| / k in m/s for delta = -Gamma/2 (sodium D2)
V_ATOM = 1.5        # the atom carried over from the resonance slide

# stage geometry (px)
X0, X1 = 200, 1720  # x-axis extent
YC = 600            # force = 0
YU = 300            # px per unit force
XC = (X0 + X1) / 2  # v = 0


def P(x, y):
    """stage px -> manim point (1 unit = 135 px, origin at stage centre)"""
    return np.array([x / 135 - 960 / 135, 540 / 135 - y / 135, 0])


def sw(px):
    """stroke width in manim units for a stroke of `px` stage pixels"""
    return px / 1.35


LABEL = dict(font="Fira Sans", font_size=17)   # 32 px
SMALL = dict(font="Fira Sans", font_size=15)   # 28 px


def push_left_beam(v):   # beam travelling right (from the left): pushes +
    return 1 / (1 + (v / V0 + 1) ** 2)


def push_right_beam(v):  # beam travelling left (from the right): pushes -
    return -1 / (1 + (v / V0 - 1) ** 2)


class ForceCurve(Scene):
    def construct(self):
        zoom = ValueTracker(1.0)               # x magnification about v = 0
        half = 12.0                            # m/s shown either side at zoom 1

        def vx(v):
            return XC + (v * zoom.get_value() / half) * (X1 - XC)

        def curve(fn, color, width, opacity=1.0):
            vmax = half / zoom.get_value()
            vs = np.linspace(-vmax, vmax, 400)
            pts = [P(vx(v), YC - YU * fn(v)) for v in vs]
            m = VMobject(stroke_color=color, stroke_width=sw(width), stroke_opacity=opacity)
            m.set_points_smoothly(pts)
            return m

        # ---------- state 0: the axes
        xaxis = Line(P(X0, YC), P(X1, YC), stroke_color=MUTED, stroke_width=sw(3))
        yaxis = Line(P(XC, YC - YU * 1.15), P(XC, YC + YU * 1.15), stroke_color=RULE, stroke_width=sw(2))

        def ticks():
            g = VGroup()
            step = 4 if zoom.get_value() < 1.6 else 1
            vmax = half / zoom.get_value()
            for v in np.arange(-np.floor(vmax / step) * step, vmax + 1e-6, step):
                x = vx(v)
                if x < X0 - 1 or x > X1 + 1:
                    continue
                g.add(Line(P(x, YC + 6), P(x, YC + 18), stroke_color=MUTED, stroke_width=sw(2)))
                t = Text(f"{v:+.0f}" if v else "0", color=MUTED, **SMALL)
                t.move_to(P(x, YC + 44))
                t.add_background_rectangle(color=GROUND, opacity=1, buff=0.06)   # curves pass behind the numbers
                g.add(t)
            return g.set_z_index(4)

        tick_group = always_redraw(ticks)
        vlabel = Text("atom velocity (m/s)", color=MUTED, **SMALL).move_to(P(X1 - 130, YC + 92))
        vlabel.add_background_rectangle(color=GROUND, opacity=1, buff=0.06).set_z_index(4)
        up = Text("push →", color=MUTED, **LABEL).move_to(P(XC + 80, YC - YU * 1.15 + 14))
        down = Text("push ←", color=MUTED, **LABEL).move_to(P(XC + 80, YC + YU * 1.15 - 14))
        self.add(xaxis, yaxis, tick_group, vlabel, up, down)

        # ---------- 1. beam from the right
        self.next_section("Push from the beam coming from the right: strongest for atoms moving toward it at +2.9 m/s")
        right_op = ValueTracker(1.0)
        right = always_redraw(lambda: curve(push_right_beam, COOL, 5, right_op.get_value()))
        r_lab = Text("beam from the right", color=COOL, **LABEL).move_to(P(vx(V0) + 250, YC + YU * 1.0 + 6))
        self.play(Create(right), FadeIn(r_lab, shift=UP * 0.1), run_time=1.8)
        self.wait(0.4)

        # ---------- 2. beam from the left
        self.next_section("Push from the beam coming from the left: strongest for atoms moving toward it at -2.9 m/s")
        left_op = ValueTracker(1.0)
        left = always_redraw(lambda: curve(push_left_beam, ROSE, 5, left_op.get_value()))
        l_lab = Text("beam from the left", color=ROSE, **LABEL).move_to(P(vx(-V0) - 240, YC - YU * 1.0 - 6))
        self.play(Create(left), FadeIn(l_lab, shift=DOWN * 0.1), run_time=1.8)
        self.wait(0.4)

        # ---------- 3. the sum
        self.next_section("Both pushes added: moving right gets pushed left, moving left gets pushed right")
        total = always_redraw(lambda: curve(lambda v: push_left_beam(v) + push_right_beam(v), INK, 6))
        self.play(left_op.animate.set_value(0.3), right_op.animate.set_value(0.3),
                  r_lab.animate.set_opacity(0.45), l_lab.animate.set_opacity(0.45), run_time=0.6)
        self.play(Create(total), run_time=1.8)
        f_atom = push_left_beam(V_ATOM) + push_right_beam(V_ATOM)
        dot = always_redraw(lambda: Dot(P(vx(V_ATOM), YC - YU * f_atom), radius=14 / 135, color=WARM))
        # label in the empty lower-left quadrant, level with the dot (faded before the zoom)
        d_lab = Text("+1.5 m/s: net push ←", color=WARM, **LABEL)
        d_lab.move_to(P(930, YC - YU * f_atom + 4), aligned_edge=RIGHT)
        self.play(FadeIn(dot, scale=0.5), FadeIn(d_lab), run_time=0.7)
        self.wait(0.4)

        # ---------- 4. zoom near zero
        self.next_section("Zoom in near zero velocity: the sum is a straight line, push proportional to minus velocity")
        self.play(FadeOut(r_lab), FadeOut(l_lab), FadeOut(d_lab), run_time=0.4)
        self.play(zoom.animate.set_value(2.5), run_time=2.2, rate_func=smooth)
        slope = -2 * 2 / 4 / V0          # dF/dv at v = 0, per m/s
        vt = 2.6
        tangent = DashedLine(P(vx(-vt), YC - YU * slope * -vt), P(vx(vt), YC - YU * slope * vt),
                             dash_length=0.12, stroke_color=WARM, stroke_width=sw(4)).set_z_index(5)
        self.play(Create(tangent), run_time=1.0)
        self.wait(0.5)
