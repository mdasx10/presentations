"""Day 4: why an early-universe fix must shrink the sound horizon (geometry exaggerated).

Measured angle theta* = r_s / D_M is fixed. If H0 = 73 with the late-time expansion shape unchanged,
D_M shrinks by 67.4/73 (about 8% closer), so a ruler of unchanged length would look too big. Restoring the
measured angle requires r_s smaller by the same factor: 144 -> about 134 Mpc (r_d: 147 -> about 136 Mpc).

Export from the talk folder:
    python3 <manim-skill>/scripts/manim_to_talk.py scenes/rulershrink.py RulerShrink --out media/manim --page index.html
"""
import numpy as np
from manim import *

from palette import COOL, GREEN, GROUND, INK, MUTED, ROSE, RULE, WARM

config.background_color = GROUND
LABEL = dict(font="Fira Sans", font_size=17)
SMALL = dict(font="Fira Sans", font_size=14.5)
TEX = 34

US = np.array([-6.0, -0.3, 0])
RAD = 10.4
HALF = 12 * DEGREES          # exaggerated (real theta* = 0.6 deg)
K = 67.4 / 73.0              # D_M shrink factor


def pt(r, a):
    return US + r * np.array([np.cos(a), np.sin(a), 0])


class RulerShrink(Scene):
    def construct(self):
        us = Dot(US, radius=0.14, color=INK)
        us_lab = Text("us", **LABEL).set_color(INK).next_to(us, DOWN, buff=0.2)
        note = Text("not to scale", **SMALL).set_color(MUTED).move_to([-4.6, -3.6, 0])
        arc = Arc(radius=RAD, start_angle=-20 * DEGREES, angle=40 * DEGREES, arc_center=US, color=MUTED, stroke_width=6)
        ruler = Arc(radius=RAD, start_angle=-HALF, angle=2 * HALF, arc_center=US, color=ROSE, stroke_width=14)
        rs_lab = MathTex(r"r_s = 144\ \mathrm{Mpc}", font_size=TEX, color=ROSE).next_to(pt(RAD, HALF), RIGHT, buff=0.15).shift(DOWN * 0.15)
        w0 = Line(US, pt(RAD, -HALF), color=WARM, stroke_width=3)
        w1 = Line(US, pt(RAD, HALF), color=WARM, stroke_width=3)
        ang = Arc(radius=2.0, start_angle=-HALF, angle=2 * HALF, arc_center=US, color=WARM, stroke_width=6)
        th = MathTex(r"\theta_*\ \text{(measured)}", font_size=TEX, color=WARM).move_to(US + np.array([2.6, 1.2, 0]))
        dm_lab = MathTex(r"D_M = 13{,}870\ \mathrm{Mpc}", font_size=TEX, color=GREEN).move_to(pt(RAD * 0.55, -HALF) + DOWN * 0.55)
        self.add(us, us_lab, note, arc, w0, w1, ang, th, ruler, rs_lab, dm_lab)

        # 1. H0 = 73 with the same late-time shape: the sphere is 8% closer, the same ruler looks too big
        self.next_section("If H0 were 73, the CMB sphere would be 8 percent closer and the ruler would look too big")
        ghost = VGroup(DashedLine(US, pt(RAD, -HALF), color=WARM, stroke_width=2, dash_length=0.12),
                       DashedLine(US, pt(RAD, HALF), color=WARM, stroke_width=2, dash_length=0.12))
        self.add(ghost)
        arc2 = Arc(radius=RAD * K, start_angle=-22 * DEGREES, angle=44 * DEGREES, arc_center=US, color=MUTED, stroke_width=6)
        half2 = HALF / K
        ruler2 = Arc(radius=RAD * K, start_angle=-half2, angle=2 * half2, arc_center=US, color=ROSE, stroke_width=14)
        n0 = Line(US, pt(RAD * K, -half2), color=ROSE, stroke_width=3)
        n1 = Line(US, pt(RAD * K, half2), color=ROSE, stroke_width=3)
        dm2 = MathTex(r"D_M = 12{,}810\ \mathrm{Mpc}", font_size=TEX, color=GREEN).move_to(dm_lab)
        big = Text("too big", **LABEL).set_color(ROSE).move_to(US + np.array([4.6, 2.75, 0]))
        old = arc.copy().set_stroke(MUTED, width=4, opacity=0.35)
        self.add(old)
        closer = Arrow(pt(RAD, -17 * DEGREES), pt(RAD * K, -17 * DEGREES), buff=0.05, color=INK, stroke_width=4,
                       max_tip_length_to_length_ratio=0.35)
        closer_lab = Text("8% closer", **SMALL).set_color(INK).next_to(closer, DOWN, buff=0.12)
        self.play(FadeOut(th), FadeOut(ang), FadeOut(w0), FadeOut(w1), run_time=0.4)
        self.play(Transform(arc, arc2), Transform(ruler, ruler2), Transform(dm_lab, dm2),
                  rs_lab.animate.next_to(pt(RAD * K, half2), RIGHT, buff=0.15).shift(DOWN * 0.15), run_time=1.6)
        self.play(GrowArrow(closer), FadeIn(closer_lab), Create(n0), Create(n1), FadeIn(big), run_time=0.8)
        self.wait(0.3)

        # 2. Restore the measured angle: the ruler must be about 7% shorter
        self.next_section("To keep the measured angle the ruler must shrink by about 7 percent: 144 to 134 Mpc")
        ruler3 = Arc(radius=RAD * K, start_angle=-HALF, angle=2 * HALF, arc_center=US, color=ROSE, stroke_width=14)
        rs3 = MathTex(r"r_s \approx 134\ \mathrm{Mpc}", font_size=TEX, color=ROSE).next_to(pt(RAD * K, HALF), RIGHT, buff=0.15).shift(DOWN * 0.15)
        m0 = Line(US, pt(RAD * K, -HALF), color=WARM, stroke_width=3)
        m1 = Line(US, pt(RAD * K, HALF), color=WARM, stroke_width=3)
        ok = Text("matches", **LABEL).set_color(WARM).move_to(big)
        self.play(FadeOut(n0), FadeOut(n1), FadeOut(big), run_time=0.4)
        self.play(Transform(ruler, ruler3), Transform(rs_lab, rs3), FadeOut(ghost), Create(m0), Create(m1), run_time=1.4)
        self.play(FadeIn(ok), run_time=0.5)
        self.wait(0.3)

        # 3. The rule: H0 times r_s is fixed by the CMB (and by BAO, for r_d)
        self.next_section("The rule: H0 times the sound horizon is fixed")
        rule = MathTex(r"H_0\, r_s = \text{constant}", font_size=TEX + 10, color=INK)
        rule.move_to([-1.2, 3.1, 0])
        box = SurroundingRectangle(rule, color=WARM, buff=0.25, stroke_width=3)
        self.play(Write(rule), Create(box), run_time=1.0)
        self.wait(0.3)
