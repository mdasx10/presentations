"""Day 1: uniform expansion gives v proportional to d, seen from any galaxy.

Export from the talk folder:
    python3 <manim-skill>/scripts/manim_to_talk.py scenes/expansion.py Expansion --out media/manim --page index.html
Each next_section is one presenter advance.
"""
import numpy as np
from manim import *

from palette import COOL, GROUND, INK, MUTED, RULE, WARM

config.background_color = GROUND
LABEL = dict(font="Fira Sans", font_size=17)   # 32 px CSS label
S = 1.30                                        # stretch factor shown


def galaxy(rng):
    e = Ellipse(width=0.34, height=0.17, color=INK, fill_opacity=0.85, stroke_width=0)
    e.rotate(rng.uniform(0, PI))
    return e


class Expansion(Scene):
    def construct(self):
        rng = np.random.default_rng(3)
        pts = []
        for i in range(-3, 4):
            for j in range(-2, 3):
                jit = np.array([rng.uniform(-0.25, 0.25), rng.uniform(-0.2, 0.2), 0]) if (i, j) != (0, 0) else ORIGIN
                pts.append(np.array([1.5 * i, 1.2 * j, 0]) + jit)
        us_i = [k for k, p in enumerate(pts) if np.allclose(p, ORIGIN)][0]
        b_i = int(np.argmin([np.linalg.norm(p - np.array([-1.5, 1.2, 0])) for p in pts]))

        gals = VGroup(*[galaxy(rng).move_to(p) for p in pts])
        gals[us_i].set_color(COOL)
        us_ring = Circle(radius=0.32, color=COOL, stroke_width=4).move_to(pts[us_i])
        us_lab = Text("us", **LABEL).set_color(COOL).next_to(us_ring, DOWN, buff=0.12)
        self.add(gals, us_ring, us_lab)

        # 1. Space stretches: every separation grows by the same factor
        self.next_section("Space stretches: every separation grows by the same factor")
        ghosts = VGroup(*[Dot(p, radius=0.07, color=MUTED, fill_opacity=0.55) for p in pts])
        self.play(FadeIn(ghosts), run_time=0.5)
        self.play(*[g.animate.move_to(S * p) for g, p in zip(gals, pts)],
                  us_ring.animate.move_to(S * pts[us_i]), us_lab.animate.move_to(us_lab.get_center()),
                  run_time=2.2)
        self.wait(0.4)

        # 2. Seen from us: each galaxy moved by an amount proportional to its distance
        self.next_section("Seen from us, farther galaxies moved farther: arrows grow with distance")
        def arrows_from(center_shift):
            out = VGroup()
            for k, p in enumerate(pts):
                a, b = p, S * p + center_shift
                if np.linalg.norm(b - a) < 0.2:
                    continue
                out.add(Arrow(a, b, buff=0.12, color=INK, stroke_width=3, max_tip_length_to_length_ratio=0.35,
                              tip_length=0.16))
            return out
        arr = arrows_from(ORIGIN)
        self.play(LaggedStart(*[GrowArrow(a) for a in arr], lag_ratio=0.03), run_time=1.6)
        near = int(np.argmin([np.linalg.norm(p - np.array([1.5, 0, 0])) for p in pts]))
        far = int(np.argmin([np.linalg.norm(p - np.array([4.5, 0, 0])) for p in pts]))
        lab_near = Text("d → v", **LABEL).set_color(WARM).next_to(S * pts[near], UP, buff=0.22)
        lab_far = Text("3d → 3v", **LABEL).set_color(WARM).next_to(S * pts[far], UP, buff=0.22)
        self.play(FadeIn(lab_near, shift=UP * 0.1), FadeIn(lab_far, shift=UP * 0.1), run_time=0.7)
        self.wait(0.4)

        # 3. Re-centre on another galaxy: the same radial pattern, so there is no centre
        self.next_section("Seen from another galaxy, the pattern is the same: no centre")
        shift = -(S - 1) * pts[b_i]
        b_ring = Circle(radius=0.32, color=WARM, stroke_width=4).move_to(S * pts[b_i])
        b_lab = Text("them", **LABEL).set_color(WARM).next_to(b_ring, UP, buff=0.12)
        self.play(FadeOut(arr), FadeOut(lab_near), FadeOut(lab_far), Create(b_ring), FadeIn(b_lab), run_time=0.8)
        new_arr = arrows_from(shift)
        self.play(gals.animate.shift(shift), us_ring.animate.shift(shift), us_lab.animate.shift(shift),
                  b_ring.animate.shift(shift), b_lab.animate.shift(shift), run_time=1.6)
        self.play(LaggedStart(*[GrowArrow(a) for a in new_arr], lag_ratio=0.03), run_time=1.6)
        self.wait(0.4)
