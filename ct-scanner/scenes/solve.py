"""Solving the 2x2 patient by elimination, one presenter advance per step.

Region 1100x760 on the 1920x1080 stage (placed at left:120px top:170px in index.html).
Export:  python3 <manim-skill>/scripts/manim_to_talk.py scenes/solve.py Solve \
            --region 1100x760 --out media/manim --page index.html
"""
from manim import *
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from palette import GROUND, INK, MUTED, COOL, WARM, ROSE

config.background_color = GROUND
EQ = dict(font="Fira Sans", font_size=30)        # ~56 px, the talk's equation size
LETTERS = {"a": COOL, "b": COOL, "c": COOL, "d": COOL}
MINUS = "\u2212"


def eq(s, **kw):
    t = Text(s.replace("-", MINUS), t2c=LETTERS, **EQ, **kw)
    return t


class Solve(Scene):
    def construct(self):
        top = UP * 2.35
        rows = [top + DOWN * 0.95 * i for i in range(4)]
        left = LEFT * 3.6

        def at(m, i):
            return m.move_to(rows[i]).align_to(left, LEFT)

        e1, e2, e3, e4 = at(eq("a + b = 2"), 0), at(eq("c + d = 4"), 1), at(eq("a + c = 2"), 2), at(eq("a + d = 4"), 3)
        self.add(e1, e2, e3, e4)                                   # state 0: the four beam equations

        self.next_section("b, c and d in terms of a")
        f1, f3, f4 = at(eq("b = 2 - a"), 0), at(eq("c = 2 - a"), 2), at(eq("d = 4 - a"), 3)
        self.play(TransformMatchingShapes(e1, f1), TransformMatchingShapes(e3, f3),
                  TransformMatchingShapes(e4, f4), e2.animate.set_opacity(1), run_time=1.6)
        self.wait(0.4)

        self.next_section("substitute into c + d = 4")
        work_y = rows[3] + DOWN * 1.25
        sub = eq("(2 - a) + (4 - a) = 4").move_to(work_y).align_to(left, LEFT)
        # the two expressions travel from their lines into the remaining equation
        c_expr, d_expr = f3[2:].copy(), f4[2:].copy()           # "2−a", "4−a" (Text drops spaces)
        self.play(e2.animate.set_color(WARM), run_time=0.4)
        self.play(c_expr.animate.move_to(sub[1:4]), d_expr.animate.move_to(sub[7:10]), run_time=1.2)
        self.play(FadeIn(VGroup(sub[0], sub[4:7], sub[10:])), run_time=0.5)
        self.remove(c_expr, d_expr); self.add(sub)
        self.play(e2.animate.set_color(INK).set_opacity(0.45), run_time=0.4)
        self.wait(0.4)

        self.next_section("solve for a")
        simp = eq("6 - 2a = 4").move_to(work_y).align_to(left, LEFT)
        self.play(TransformMatchingShapes(sub, simp), run_time=1.2)
        self.wait(0.3)
        a1 = eq("a = 1").move_to(work_y).align_to(left, LEFT)
        a1[2:].set_color(WARM)
        self.play(TransformMatchingShapes(simp, a1), run_time=1.0)
        self.wait(0.4)

        self.next_section("put a = 1 back")
        g1, g3, g4 = at(eq("b = 1"), 1), at(eq("c = 1"), 2), at(eq("d = 3"), 3)
        for g in (g1, g3, g4):
            g[2:].set_color(WARM)
        self.play(FadeOut(e2), TransformMatchingShapes(f1, g1), run_time=0.9)
        self.play(a1.animate.move_to(rows[0]).align_to(left, LEFT), TransformMatchingShapes(f3, g3),
                  TransformMatchingShapes(f4, g4), run_time=1.3)
        self.wait(0.5)
