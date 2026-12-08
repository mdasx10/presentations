"""Day 1: the three-rung distance ladder on a log distance axis.

Export from the talk folder:
    python3 <manim-skill>/scripts/manim_to_talk.py scenes/ladder.py Ladder --out media/manim --page index.html
Distances: Milky Way Cepheid parallaxes (~0.3-4 kpc), LMC/SMC (~50-62 kpc), NGC 4258 (7.6 Mpc),
SH0ES calibrator hosts (~7-40 Mpc), Hubble-flow SNe Ia at 0.023 < z < 0.15 (~95-650 Mpc).
"""
import numpy as np
from manim import *

from palette import COOL, GREEN, GROUND, INK, MUTED, RULE, WARM

config.background_color = GROUND
LABEL = dict(font="Fira Sans", font_size=17)   # 32 px
SMALL = dict(font="Fira Sans", font_size=14.5)   # 27 px

X0, X1, L0, L1 = -5.9, 2.9, 2.0, 9.0           # log10(d/pc) 2..9; right of stage left for the examples panel


def X(logd):
    return X0 + (X1 - X0) * (logd - L0) / (L1 - L0)


Y_AX, Y1, Y2, Y3 = -2.75, -1.35, 0.25, 1.85
RX = -6.35   # rung labels column


class Ladder(Scene):
    def construct(self):
        axis = Line([X0, Y_AX, 0], [X1, Y_AX, 0], color=MUTED, stroke_width=3)
        ticks = VGroup()
        for lg, name in [(2, "100 pc"), (4, "10 kpc"), (6, "1 Mpc"), (8, "100 Mpc"), (9, "1 Gpc")]:
            ticks.add(Line([X(lg), Y_AX - 0.08, 0], [X(lg), Y_AX + 0.08, 0], color=MUTED, stroke_width=3))
            ticks.add(Text(name, **SMALL).set_color(MUTED).next_to([X(lg), Y_AX, 0], DOWN, buff=0.18))
        ax_lab = Text("distance from us (log scale)", **SMALL).set_color(MUTED)
        ax_lab.move_to([(X0 + X1) / 2, Y_AX - 0.85, 0])
        self.add(axis, ticks, ax_lab)

        # 1. Rung 1: geometry gives true distances to galaxies that contain Cepheids
        self.next_section("Rung 1: geometric distances to the Milky Way, LMC/SMC and NGC 4258")
        mw = Line([X(2.5), Y1, 0], [X(3.6), Y1, 0], color=GREEN, stroke_width=14)
        lmc = Dot([X(4.7), Y1, 0], radius=0.13, color=GREEN)
        n4258 = Dot([X(6.88), Y1, 0], radius=0.13, color=GREEN)
        l_mw = Text("Milky Way", **SMALL).set_color(GREEN).next_to(mw, DOWN, buff=0.18)
        l_lmc = Text("LMC, SMC", **SMALL).set_color(GREEN).next_to(lmc, DOWN, buff=0.18)
        l_n = Text("NGC 4258", **SMALL).set_color(GREEN).next_to(n4258, DOWN, buff=0.18)
        r1 = Text("1  geometry", **LABEL).set_color(GREEN).move_to([RX, Y1 + 0.55, 0], aligned_edge=LEFT)
        self.play(FadeIn(r1), Create(mw), GrowFromCenter(lmc), GrowFromCenter(n4258), run_time=1.0)
        self.play(FadeIn(l_mw), FadeIn(l_lmc), FadeIn(l_n), run_time=0.6)
        self.wait(0.4)

        # 2. Rung 2: Cepheids calibrated in the anchors give distances to supernova host galaxies
        self.next_section("Rung 2: calibrated Cepheids give distances to 37 supernova host galaxies")
        rng = np.random.default_rng(5)
        host_dots = VGroup(*[Dot([X(lg), Y2 + rng.uniform(-0.12, 0.12), 0], radius=0.075, color=INK)
                             for lg in np.sort(rng.uniform(6.86, 7.6, 18))])
        hosts = host_dots
        r2 = Text("2  Cepheids", **LABEL).set_color(INK).move_to([RX, Y2 + 0.55, 0], aligned_edge=LEFT)
        l_h = Text("37 supernova hosts", **SMALL).set_color(INK)
        l_h.next_to(hosts, DOWN, buff=0.22)
        up1 = CurvedArrow([X(5.6), Y1 + 0.25, 0], [X(6.75), Y2 - 0.05, 0], angle=-PI / 4, color=WARM, stroke_width=4)
        cal1 = Text("Cepheid brightness", **SMALL).set_color(WARM).next_to(up1, LEFT, buff=0.1).shift(UP * 0.15)
        self.play(Create(up1), FadeIn(cal1), run_time=0.9)
        self.play(FadeIn(r2), LaggedStart(*[GrowFromCenter(d) for d in host_dots], lag_ratio=0.05), FadeIn(l_h), run_time=0.9)
        self.wait(0.4)

        # 3. Rung 3: supernovae calibrated in those hosts are seen far out in the Hubble flow
        self.next_section("Rung 3: calibrated supernovae reach the Hubble flow at 100 to 650 Mpc")
        flow = Line([X(7.98), Y3, 0], [X(8.81), Y3, 0], color=COOL, stroke_width=14)
        r3 = Text("3  supernovae", **LABEL).set_color(COOL).move_to([RX, Y3 + 0.55, 0], aligned_edge=LEFT)
        l_f = Text("Hubble flow", **SMALL).set_color(COOL)
        l_f.next_to(flow, DOWN, buff=0.2)
        up2 = CurvedArrow([X(7.25), Y2 + 0.25, 0], [X(7.9), Y3 - 0.05, 0], angle=-PI / 4, color=WARM, stroke_width=4)
        cal2 = Text("supernova brightness", **SMALL).set_color(WARM).next_to(up2, LEFT, buff=0.1).shift(UP * 0.2)
        self.play(Create(up2), FadeIn(cal2), run_time=0.9)
        self.play(FadeIn(r3), Create(flow), FadeIn(l_f), run_time=0.9)
        self.wait(0.4)

        # 4. Output: redshift / distance in the Hubble flow gives H0
        self.next_section("Hubble flow: speed over distance gives H0 = 73.04 plus or minus 1.04")
        h0 = MathTex(r"H_0 = 73.04 \pm 1.04", font_size=34, color=COOL)
        h0.move_to([X(8.4) - 0.3, Y3 + 1.45, 0])
        up3 = Arrow([X(8.4), Y3 + 0.2, 0], h0.get_bottom() + DOWN * 0.08, buff=0, color=COOL, stroke_width=4,
                    max_tip_length_to_length_ratio=0.25)
        self.play(GrowArrow(up3), Write(h0), run_time=1.1)
        self.wait(0.4)
