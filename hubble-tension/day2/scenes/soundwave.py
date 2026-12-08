"""Day 2: a sound wave in the early plasma, frozen at recombination (schematic).

One overdensity launches a spherical pressure wave in the photon-baryon plasma. At recombination
(z ~ 1090, ~380,000 yr) photons stream free and the shell stops at the sound horizon r_s ~ 144 Mpc
(comoving, i.e. today's size). Many overdensities give rings of the same radius: a preferred scale.

Export from the talk folder:
    python3 <manim-skill>/scripts/manim_to_talk.py scenes/soundwave.py SoundWave --out media/manim --page index.html
"""
import numpy as np
from manim import *

from palette import GROUND, INK, MUTED, ROSE, RULE, WARM

config.background_color = GROUND
LABEL = dict(font="Fira Sans", font_size=17)
SMALL = dict(font="Fira Sans", font_size=14.5)
R = 2.6     # frozen radius in scene units


class SoundWave(Scene):
    def construct(self):
        rng = np.random.default_rng(4)
        plasma = VGroup(*[Dot([rng.uniform(-6.8, 6.8), rng.uniform(-3.8, 3.8), 0], radius=0.025, color=MUTED,
                              fill_opacity=0.35) for _ in range(420)])
        clump = Dot(ORIGIN, radius=0.22, color=INK)
        clump_lab = Text("dark matter", **SMALL).set_color(INK).next_to(clump, DOWN, buff=0.18)
        self.add(plasma, clump, clump_lab)

        # 1. Pressure pushes the plasma out as a spherical sound wave
        self.next_section("Photon pressure pushes plasma outward: a spherical sound wave")
        r = ValueTracker(0.05)
        ring = always_redraw(lambda: Circle(radius=r.get_value(), color=ROSE, stroke_width=9))
        self.add(ring)
        speed = Text("speed ≈ c / √3", **LABEL).set_color(ROSE).move_to([3.9, 2.9, 0])
        self.play(FadeIn(speed), r.animate.set_value(R), run_time=3.2, rate_func=rate_functions.ease_out_sine)
        self.wait(0.3)

        # 2. Recombination: the plasma turns transparent, light escapes, the wave stops
        self.next_section("At 380,000 years the gas turns transparent: light escapes and the wave stops")
        ring.clear_updaters()
        frozen = Circle(radius=R, color=ROSE, stroke_width=9)
        self.remove(ring)
        self.add(frozen)
        clock2 = Text("380,000 years", **LABEL).set_color(INK).to_corner(UL, buff=0.5)
        rays = VGroup(*[Arrow(R * np.array([np.cos(a), np.sin(a), 0]) * 1.05,
                              R * np.array([np.cos(a), np.sin(a), 0]) * 1.42, buff=0, color=WARM, stroke_width=3,
                              max_tip_length_to_length_ratio=0.3) for a in np.linspace(0, TAU, 16, endpoint=False)])
        self.play(FadeIn(clock2), FadeOut(speed), plasma.animate.set_opacity(0.12), run_time=0.7)
        self.play(LaggedStart(*[GrowArrow(a) for a in rays], lag_ratio=0.03), run_time=1.0)
        self.play(FadeOut(rays), run_time=0.5)
        self.wait(0.3)

        # 3. The frozen radius is the sound horizon
        self.next_section("The frozen radius is the sound horizon, about 144 Mpc today")
        rad = Line(ORIGIN, R * np.array([np.cos(0.6), np.sin(0.6), 0]), color=ROSE, stroke_width=5)
        rs_lab = MathTex(r"r_s \approx 144\ \mathrm{Mpc}", font_size=36, color=ROSE)
        rs_lab.move_to([-0.35, 1.25, 0])
        self.play(Create(rad), run_time=0.7)
        self.play(Write(rs_lab), run_time=0.8)
        self.wait(0.3)

        # 4. Many overdensities, the same ring size: a preferred scale on the sky
        self.next_section("Every overdensity leaves a ring of the same size: one preferred scale")
        group = VGroup(frozen, clump, rad)
        self.play(FadeOut(rs_lab), FadeOut(clump_lab), FadeOut(clock2), run_time=0.4)
        self.play(group.animate.scale(0.42).move_to([-4.6, 2.0, 0]), run_time=1.0)
        centres = [np.array([rng.uniform(-6.0, 6.0), rng.uniform(-2.75, 2.75), 0]) for _ in range(26)]
        rings = VGroup(*[Circle(radius=R * 0.42, color=ROSE, stroke_width=4, stroke_opacity=0.75).move_to(c)
                         for c in centres if np.linalg.norm(c - np.array([-4.6, 2.0, 0])) > 1.4])
        dots = VGroup(*[Dot(rg.get_center(), radius=0.07, color=INK, fill_opacity=0.7) for rg in rings])
        self.play(LaggedStart(*[AnimationGroup(Create(rg), FadeIn(d)) for rg, d in zip(rings, dots)], lag_ratio=0.06),
                  run_time=2.4)
        self.wait(0.3)
