"""Day 1: Type Ia supernovae are standardizable (illustrative light curves, not real data).

Light-curve shape: Bazin function (rise 3 d, fall 11 d), stretched in time by s.
Peak absolute magnitude M = -19.25 - 2.0 (s - 1): broader light curves are brighter.
Standardizing removes the stretch term, leaving a small residual scatter.

Export from the talk folder:
    python3 <manim-skill>/scripts/manim_to_talk.py scenes/standardize.py Standardize --out media/manim --page index.html
"""
import numpy as np
from manim import *

from palette import COOL, GREEN, GROUND, INK, MUTED, RULE, WARM

config.background_color = GROUND
LABEL = dict(font="Fira Sans", font_size=17)
SMALL = dict(font="Fira Sans", font_size=14.5)

T = np.linspace(-20, 60, 4001)


def shape(t):
    f = lambda x: np.exp(-(x + 5) / 11.0) / (1 + np.exp(-(x + 5) / 3.0))
    fm = f(T).max()
    return -2.5 * np.log10(f(t) / fm)


SNE = [(1.18, INK, 0.04), (1.0, COOL, -0.05), (0.82, GREEN, 0.02)]   # stretch, colour, residual scatter


class Standardize(Scene):
    def construct(self):
        ax = Axes(x_range=[0, 60, 15], y_range=[16.6, 20.0, 1], x_length=10.0, y_length=5.6,
                  axis_config={"color": MUTED, "stroke_width": 3, "include_ticks": True}, tips=False)
        ax.move_to([0.35, 0.05, 0])
        xl = VGroup(*[Text(f"{d:+d}" if d else "0", **SMALL).set_color(MUTED).next_to(ax.c2p(d + 15, 16.6), DOWN, buff=0.18)
                      for d in [-15, 0, 15, 30, 45]])
        yl = VGroup(*[Text(f"−{v}", **SMALL).set_color(MUTED).next_to(ax.c2p(0, v), LEFT, buff=0.18)
                      for v in [17, 18, 19, 20]])
        xt = Text("time from peak (days)", **SMALL).set_color(MUTED).next_to(ax, DOWN, buff=0.75)
        yt = Text("absolute magnitude M (mag, brighter ↑)", **SMALL).set_color(MUTED).rotate(PI / 2)
        yt.next_to(yl, LEFT, buff=0.3)
        self.add(ax, xl, yl, xt, yt)

        def curve(s, M):
            pts = []
            for t in np.linspace(-15, 45, 241):
                y = -(M + shape(t / s))
                if y >= 16.6:
                    pts.append(ax.c2p(t + 15, y))
            return VMobject().set_points_smoothly(pts)

        raw, std = VGroup(), VGroup()
        for s, col, eps in SNE:
            Mpk = -19.25 - 2.0 * (s - 1)
            raw.add(curve(s, Mpk).set_stroke(col, 5))
            std.add(curve(1.0, -19.25 + eps).set_stroke(col, 5))

        # 1. Three supernovae: the broader light curves are brighter at peak
        self.next_section("Three supernovae: broader light curves peak brighter, spread about 0.7 mag")
        self.play(LaggedStart(*[Create(c) for c in raw], lag_ratio=0.35), run_time=2.2)
        bx = ax.c2p(37, 0)[0]
        br = BraceBetweenPoints([bx, ax.c2p(0, 18.89)[1], 0], [bx, ax.c2p(0, 19.61)[1], 0], direction=RIGHT,
                                color=WARM)
        br_lab = Text("0.7 mag", **LABEL).set_color(WARM).next_to(br, RIGHT, buff=0.12)
        guides = VGroup(DashedLine(ax.c2p(16, 19.61), [bx - 0.05, ax.c2p(0, 19.61)[1], 0], color=RULE),
                        DashedLine(ax.c2p(16, 18.89), [bx - 0.05, ax.c2p(0, 18.89)[1], 0], color=RULE))
        self.play(Create(guides), GrowFromCenter(br), FadeIn(br_lab), run_time=0.6)
        self.wait(0.4)

        # 2. Correct each for its width: they collapse onto one standard candle
        self.next_section("Correcting for light-curve width collapses them: spread about 0.1 mag")
        self.play(FadeOut(br), FadeOut(br_lab), FadeOut(guides), run_time=0.3)
        self.play(*[Transform(r, s) for r, s in zip(raw, std)], run_time=2.0)
        br2 = Line([bx + 0.1, ax.c2p(0, 19.30)[1], 0], [bx + 0.1, ax.c2p(0, 19.19)[1], 0], color=WARM, stroke_width=5)
        g2 = DashedLine(ax.c2p(16, 19.25), [bx, ax.c2p(0, 19.25)[1], 0], color=RULE)
        br2_lab = Text("spread ≈ 0.1 mag", **LABEL).set_color(WARM).next_to(br2, RIGHT, buff=0.2)
        self.play(Create(g2), Create(br2), FadeIn(br2_lab), run_time=0.6)
        self.wait(0.4)
