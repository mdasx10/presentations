"""Day 2: the CMB measures an angle, theta* = r_s / D_M (geometry exaggerated: real theta* = 0.596 deg).

Export from the talk folder:
    python3 <manim-skill>/scripts/manim_to_talk.py scenes/angle.py AngleGeometry --out media/manim --page index.html
"""
import numpy as np
from manim import *

from palette import GREEN, GROUND, INK, MUTED, ROSE, RULE, WARM

config.background_color = GROUND
LABEL = dict(font="Fira Sans", font_size=17)
SMALL = dict(font="Fira Sans", font_size=14.5)
TEX = 36

US = np.array([-5.9, -0.4, 0])
RAD = 10.2            # scene radius of the last-scattering sphere
HALF = 5 * DEGREES    # exaggerated half-angle of the ruler


class AngleGeometry(Scene):
    def construct(self):
        us = Dot(US, radius=0.14, color=INK)
        us_lab = Text("us", **LABEL).set_color(INK).next_to(us, DOWN, buff=0.2)
        note = Text("not to scale", **SMALL).set_color(MUTED).move_to([-3.2, -3.55, 0])
        self.add(us, us_lab, note)

        # 1. The last-scattering surface: a sphere around us at distance D_M
        self.next_section("The CMB comes from a sphere around us at distance D_M")
        arc = Arc(radius=RAD, start_angle=-20 * DEGREES, angle=42 * DEGREES, arc_center=US, color=MUTED, stroke_width=6)
        arc_lab = Text("z ≈ 1090", **LABEL).set_color(MUTED)
        arc_lab.move_to(US + RAD * np.array([np.cos(17 * DEGREES), np.sin(17 * DEGREES), 0]) + LEFT * 1.55)
        dm = Arrow(US + 0.25 * RIGHT, US + (RAD - 0.08) * np.array([np.cos(-12 * DEGREES), np.sin(-12 * DEGREES), 0]),
                   buff=0, color=GREEN, stroke_width=4, max_tip_length_to_length_ratio=0.03)
        dm_lab = MathTex(r"D_M \approx 13{,}900\ \mathrm{Mpc}", font_size=TEX, color=GREEN)
        dm_lab.move_to(dm.get_center() + DOWN * 0.55 + LEFT * 0.4).rotate(-12 * DEGREES)
        self.play(Create(arc), FadeIn(arc_lab), run_time=1.0)
        self.play(GrowArrow(dm), Write(dm_lab), run_time=1.0)
        self.wait(0.3)

        # 2. On that sphere, the frozen sound wave is a ruler of known size r_s
        self.next_section("On that sphere sits the frozen sound wave: a ruler of size r_s")
        ruler = Arc(radius=RAD, start_angle=-HALF + 6 * DEGREES, angle=2 * HALF, arc_center=US, color=ROSE, stroke_width=14)
        rs_lab = MathTex(r"r_s \approx 144\ \mathrm{Mpc}", font_size=TEX, color=ROSE)
        rs_lab.next_to(ruler, RIGHT, buff=0.25)
        self.play(Create(ruler), Write(rs_lab), run_time=1.0)
        self.wait(0.3)

        # 3. We see it under an angle theta* = r_s / D_M
        self.next_section("We see that ruler under a small angle: theta* = r_s / D_M")
        a0, a1 = -HALF + 6 * DEGREES, HALF + 6 * DEGREES
        e0 = US + RAD * np.array([np.cos(a0), np.sin(a0), 0])
        e1 = US + RAD * np.array([np.cos(a1), np.sin(a1), 0])
        l0 = Line(US, e0, color=WARM, stroke_width=3)
        l1 = Line(US, e1, color=WARM, stroke_width=3)
        ang = Arc(radius=2.4, start_angle=a0, angle=a1 - a0, arc_center=US, color=WARM, stroke_width=6)
        th = MathTex(r"\theta_* = \frac{r_s}{D_M}", font_size=TEX, color=WARM)
        th.move_to(US + np.array([2.5, 1.35, 0]))
        self.play(Create(l0), Create(l1), run_time=0.9)
        self.play(Create(ang), Write(th), run_time=0.9)
        self.wait(0.3)

        # 4. Planck measures that angle to 0.03 percent
        self.next_section("Planck measures the angle to 0.03 percent: 100 theta* = 1.0411")
        meas = MathTex(r"100\,\theta_* = 1.0411 \pm 0.0003", font_size=TEX + 4, color=WARM)
        meas.move_to([-1.4, 2.9, 0])
        box = SurroundingRectangle(meas, color=WARM, buff=0.22, stroke_width=3)
        self.play(Write(meas), Create(box), run_time=1.0)
        self.wait(0.3)
