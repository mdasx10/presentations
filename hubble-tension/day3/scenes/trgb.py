"""Day 3: finding the tip of the red giant branch (TRGB) in one galaxy (simulated stars).

Simulated halo population of a galaxy at 10 Mpc (distance modulus 30.0): red giants fainter than the
tip at I = 25.95 with luminosity function N ~ 10^(0.3 (I - I_tip)), a sparse AGB population above the tip,
photometric errors growing toward faint magnitudes. An edge detector (Sobel kernel [-1, 0, 1] on the
binned, smoothed luminosity function) peaks at the tip. Tip calibration M_I = -4.05 (Freedman et al.).

Export from the talk folder:
    python3 <manim-skill>/scripts/manim_to_talk.py scenes/trgb.py TRGB --out media/manim --page index.html
"""
import numpy as np
from manim import *

from palette import GROUND, INK, MUTED, RULE, VIOLET, WARM

config.background_color = GROUND
LABEL = dict(font="Fira Sans", font_size=17)
SMALL = dict(font="Fira Sans", font_size=14.5)
TEX = 34

I_TIP = 25.95
rng = np.random.default_rng(21)


def sample():
    # RGB: inverse-CDF sampling of N ~ 10^(0.3 dm) on dm in [0, 1.6]
    n = 1100
    u = rng.uniform(size=n)
    a = 0.3 * np.log(10)
    dm = np.log(1 + u * (np.exp(a * 1.6) - 1)) / a
    I = I_TIP + 1.6 - dm
    col = 1.15 + 0.42 * (I_TIP + 1.6 - I) / 1.6 + rng.normal(0, 0.06, n)
    err = 0.02 + 0.05 * (I - I_TIP)
    I = I + rng.normal(0, 1, n) * err
    # AGB above the tip
    m = 90
    Ia = rng.uniform(I_TIP - 0.9, I_TIP, m)
    ca = rng.uniform(1.3, 2.1, m)
    return np.concatenate([I, Ia]), np.concatenate([col, ca])


class TRGB(Scene):
    def construct(self):
        I, C = sample()
        ax = Axes(x_range=[0.9, 2.3, 0.2], y_range=[-27.6, -24.9, 0.5], x_length=6.2, y_length=6.2, tips=False,
                  axis_config={"color": MUTED, "stroke_width": 3, "include_ticks": False}).move_to([-2.85, -0.05, 0])
        xl = Text("colour (redder →)", **SMALL).set_color(MUTED).next_to(ax, DOWN, buff=0.25)
        yl = VGroup(*[Text(f"{v:.1f}", **SMALL).set_color(MUTED).next_to(ax.c2p(0.9, -v), LEFT, buff=0.15)
                      for v in [25.0, 26.0, 27.0]])
        yt = Text("brightness I (brighter ↑)", **SMALL).set_color(MUTED).rotate(PI / 2).next_to(yl, LEFT, buff=0.25)
        left = Line(ax.c2p(0.9, -27.6), ax.c2p(0.9, -24.9), color=MUTED, stroke_width=3)
        bottom = Line(ax.c2p(0.9, -27.6), ax.c2p(2.3, -27.6), color=MUTED, stroke_width=3)
        self.add(left, bottom, xl, yl, yt)

        # 1. Stars in a galaxy's halo: many red giants below a sharp ceiling
        self.next_section("Stars in one galaxy's halo: red giants pile up below a sharp ceiling")
        keep = (C > 0.9) & (C < 2.3) & (I < 27.6) & (I > 24.9)
        dots = VGroup(*[Dot(ax.c2p(c, -i), radius=0.028, color=INK, fill_opacity=0.75) for i, c in zip(I[keep], C[keep])])
        self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.0015), run_time=2.0)
        self.wait(0.3)

        # 2. Count stars per brightness bin: the counts jump at the tip
        self.next_section("Counting stars in brightness bins: the counts jump at one brightness")
        edges = np.arange(24.9, 27.61, 0.05)
        cnt, _ = np.histogram(I[keep], bins=edges)
        hx0 = 0.9
        scale = 3.6 / cnt.max()
        bars = VGroup()
        for k, n_ in enumerate(cnt):
            y0, y1 = ax.c2p(0.9, -edges[k])[1], ax.c2p(0.9, -edges[k + 1])[1]
            if n_ == 0:
                continue
            bars.add(Rectangle(width=n_ * scale, height=abs(y1 - y0), stroke_width=0, fill_color=VIOLET,
                               fill_opacity=0.75).move_to([hx0 + n_ * scale / 2, (y0 + y1) / 2, 0]))
        base = Line([hx0, ax.c2p(0, -24.9)[1], 0], [hx0, ax.c2p(0, -27.6)[1], 0], color=MUTED, stroke_width=3)
        h_lab = Text("number of stars →", **SMALL).set_color(VIOLET).next_to(base, DOWN, buff=0.25).align_to(base, LEFT)
        self.play(Create(base), FadeIn(h_lab), run_time=0.4)
        self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars], lag_ratio=0.02), run_time=1.6)
        self.wait(0.3)

        # 3. An edge detector finds where the counts jump: the tip
        self.next_section("An edge detector peaks at the jump: the tip of the red giant branch")
        sm = np.convolve(cnt, np.exp(-0.5 * (np.arange(-3, 4) / 1.2) ** 2), mode="same")
        resp = np.zeros_like(sm)
        resp[1:-1] = sm[2:] - sm[:-2]
        resp = np.clip(resp, 0, None)
        mid = 0.5 * (edges[:-1] + edges[1:])
        k_tip = int(np.argmax(resp))
        tip = mid[k_tip]
        rx0 = 5.0
        rscale = 1.6 / resp.max()
        pts = [[rx0 + r * rscale, ax.c2p(0, -m)[1], 0] for m, r in zip(mid, resp)]
        curve = VMobject(color=WARM, stroke_width=5).set_points_smoothly(pts)
        rbase = Line([rx0, ax.c2p(0, -24.9)[1], 0], [rx0, ax.c2p(0, -27.6)[1], 0], color=MUTED, stroke_width=3)
        r_lab = Text("edge\ndetector", **SMALL, line_spacing=0.8).set_color(WARM).next_to(rbase, DOWN, buff=0.2)
        tline = DashedLine([ax.c2p(0.9, -tip)[0], ax.c2p(0, -tip)[1], 0], [rx0 + 1.75, ax.c2p(0, -tip)[1], 0],
                           color=WARM, stroke_width=4, dash_length=0.14)
        t_lab = MathTex(rf"I_{{\rm tip}} = {tip:.2f}", font_size=TEX, color=WARM).move_to([2.9, ax.c2p(0, -tip)[1] + 0.38, 0])
        self.play(Create(rbase), FadeIn(r_lab), Create(curve), run_time=1.2)
        self.play(Create(tline), Write(t_lab), run_time=0.9)
        self.wait(0.3)

        # 4. Every tip star has the same true brightness, so the tip gives the distance
        self.next_section("Tip stars share one true brightness, so the tip gives the distance")
        eq = MathTex(rf"\mu = I_{{\rm tip}} - M_{{\rm tip}} = {tip:.2f} - (-4.05) = {tip + 4.05:.2f}", font_size=TEX, color=INK)
        eq2 = MathTex(rf"\Rightarrow\ d = {10 ** ((tip + 4.05) / 5 + 1) / 1e6:.1f}\ \mathrm{{Mpc}}", font_size=TEX, color=WARM)
        grp = VGroup(eq, eq2).arrange(RIGHT, buff=0.35).move_to([0.6, 3.62, 0])
        self.play(Write(eq), run_time=1.0)
        self.play(FadeIn(eq2, shift=UP * 0.1), run_time=0.6)
        self.wait(0.3)
