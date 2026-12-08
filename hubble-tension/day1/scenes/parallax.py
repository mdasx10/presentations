"""Day 1: parallax, the geometric bottom rung (schematic, not to scale).

Export from the talk folder:
    python3 <manim-skill>/scripts/manim_to_talk.py scenes/parallax.py Parallax --out media/manim --page index.html
"""
import numpy as np
from manim import *

from palette import COOL, GREEN, GROUND, INK, MUTED, RULE, WARM

config.background_color = GROUND
LABEL = dict(font="Fira Sans", font_size=17)   # 32 px
SMALL = dict(font="Fira Sans", font_size=14.5)   # 27 px
TEX = 34

SUN = np.array([-4.6, 0.0, 0])
R_ORB = 1.15
STAR = np.array([1.4, 0.0, 0])
BG_X = 6.2


def sight_end(earth):
    d = STAR - earth
    t = (BG_X - earth[0]) / d[0]
    return earth + t * d


class Parallax(Scene):
    def construct(self):
        rng = np.random.default_rng(11)
        bg = VGroup(*[Dot([BG_X + rng.uniform(-0.25, 0.35), y, 0], radius=rng.uniform(0.025, 0.05), color=MUTED)
                      for y in np.linspace(-3.2, 3.2, 17)])
        bg_lab = Text("distant\nstars", **SMALL, line_spacing=0.8).set_color(MUTED).move_to([BG_X, 3.65, 0])
        orbit = Circle(radius=R_ORB, color=RULE, stroke_width=3).move_to(SUN)
        sun = Dot(SUN, radius=0.2, color=WARM)
        sun_lab = Text("Sun", **SMALL).set_color(MUTED).next_to(sun, LEFT, buff=0.2)
        star = Star(n=5, outer_radius=0.2, inner_radius=0.09, color=INK, fill_opacity=1).move_to(STAR)
        star_lab = Text("nearby star", **LABEL).set_color(INK).next_to(star, DOWN, buff=0.25)
        note = Text("not to scale", **SMALL).set_color(MUTED).move_to([-4.6, -3.55, 0])
        self.add(bg, bg_lab, orbit, sun, sun_lab, star, star_lab, note)

        jan = SUN + R_ORB * UP
        jul = SUN + R_ORB * DOWN

        # 1. January: line of sight through the star lands on one background position
        self.next_section("January: the star lines up with one patch of distant stars")
        earth = Dot(jan, radius=0.13, color=COOL)
        e_lab = Text("Earth, January", **SMALL).set_color(COOL).next_to(earth, UP, buff=0.15)
        s1 = DashedLine(jan, sight_end(jan), color=COOL, stroke_width=3, dash_length=0.12)
        m1 = Circle(radius=0.17, color=COOL, stroke_width=4).move_to(sight_end(jan))
        self.play(FadeIn(earth), FadeIn(e_lab), run_time=0.5)
        self.play(Create(s1), run_time=1.0)
        self.play(Create(m1), run_time=0.4)
        self.wait(0.4)

        # 2. Six months later Earth is on the other side: the star appears to shift
        self.next_section("July: from the other side of the orbit the star appears shifted")
        half = Arc(radius=R_ORB, start_angle=PI / 2, angle=PI, arc_center=SUN)
        e2_lab = Text("Earth, July", **SMALL).set_color(GREEN)
        self.play(FadeOut(e_lab), MoveAlongPath(earth, half), run_time=1.6)
        earth2 = Dot(jan, radius=0.1, color=COOL, fill_opacity=0.5)
        earth.set_color(GREEN)
        e2_lab.next_to(earth, DOWN, buff=0.15)
        s2 = DashedLine(jul, sight_end(jul), color=GREEN, stroke_width=3, dash_length=0.12)
        m2 = Circle(radius=0.17, color=GREEN, stroke_width=4).move_to(sight_end(jul))
        shift = DoubleArrow(sight_end(jan) + LEFT * 0.55, sight_end(jul) + LEFT * 0.55, buff=0.2,
                            color=INK, stroke_width=4, tip_length=0.18)
        self.add(earth2)
        self.play(FadeIn(e2_lab), Create(s2), run_time=1.0)
        self.play(Create(m2), GrowFromCenter(shift), run_time=0.6)
        self.wait(0.4)

        # 3. The parallax angle p and the distance d = 1 AU / p
        self.next_section("The parallax angle p gives the distance: d = 1 AU / p")
        base = Line(SUN, jan, color=WARM, stroke_width=5)
        au = Text("1 AU", **SMALL).set_color(WARM).next_to(base, LEFT, buff=0.15)
        to_sun = Line(STAR, SUN, color=MUTED, stroke_width=2)
        to_jan = Line(STAR, jan)
        ang = Angle(to_sun, to_jan, radius=2.2, other_angle=True, color=WARM, stroke_width=5)
        p_lab = MathTex("p", color=WARM, font_size=TEX).move_to(STAR + 2.65 * normalize(
            (normalize(SUN - STAR) + normalize(jan - STAR)) / 2))
        dist = DoubleArrow(SUN + DOWN * 1.9, STAR + DOWN * 1.9, buff=0, color=INK, stroke_width=3, tip_length=0.18)
        d_lab = MathTex(r"d = \frac{1\,\mathrm{AU}}{p}", font_size=TEX, color=INK).next_to(dist, DOWN, buff=0.2)
        self.play(Create(base), FadeIn(au), Create(to_sun), run_time=0.7)
        self.play(Create(ang), FadeIn(p_lab), run_time=0.8)
        self.play(GrowFromCenter(dist), Write(d_lab), run_time=0.9)
        self.wait(0.4)
