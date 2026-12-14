"""What the Doppler theory left out: sublevels and polarization gradients (Sisyphus cooling).

Schematic, after Dalibard & Cohen-Tannoudji (1989): in counter-propagating beams with crossed
linear polarizations, the light's polarization changes every eighth of a wavelength, and the
light shift of each ground sublevel rises and falls with it, out of phase (period lambda/2).
Optical pumping happens mostly near the hilltops and drops the atom into the other sublevel's
valley; the emitted photon carries away the difference. Here two sublevels stand in for
sodium's eight, the hill height and energies are in arbitrary units, and the atom's speed
follows dz/dt proportional to sqrt(E - U).

Sections:
  1. real sodium: the ground level is several sublevels
  2. in the molasses the light shifts each sublevel up and down in space
  3. an atom climbs, is pumped to the other valley near each top, and ends too slow to climb
"""
import numpy as np
from manim import *
from palette import GROUND, INK, MUTED, RULE, WARM, GREEN, VIOLET
from stage import P, sw, R, LABEL, SMALL, label

config.background_color = GROUND

# right panel: position z in wavelengths from 0 to 1
ZX0, ZX1, Y0, A = 780, 1820, 640, 90.0


def zx(z):
    return ZX0 + (ZX1 - ZX0) * z


def Ua(z):
    return -np.cos(4 * np.pi * z)     # period lambda/2


def Ub(z):
    return np.cos(4 * np.pi * z)


def uy(u):
    return Y0 - A * u


# the atom's path: integrate dz/dt = c sqrt(E - U), pump at each hilltop
def path():
    E, branch, z, dt, c = 4.6, "a", 0.0, 0.0005, 0.16
    out = [(z, E, branch)]
    direction = 1
    while True:
        U = Ua if branch == "a" else Ub
        ke = E - U(z)
        z_new = z + direction * c * np.sqrt(max(ke, 1e-6)) * dt
        # turning point: cannot climb further
        if E - U(z_new) < 0:
            break
        z = z_new
        # near the top of the current curve: pumped to the other sublevel's valley
        if U(z) > 0.985 and branch == "a" and z > 0.2:
            E -= 2.0; branch = "b"
        elif U(z) > 0.985 and branch == "b" and z > 0.45:
            E -= 2.0; branch = "a"
        out.append((z, E, branch))
        if len(out) > 20000:
            break
    return out


PATH = path()


class Sisyphus(Scene):
    def construct(self):
        # ---------- state 0: the two-level model
        e = Line(P(160, 300), P(560, 300), stroke_color=INK, stroke_width=sw(5))
        g = Line(P(160, 720), P(560, 720), stroke_color=INK, stroke_width=sw(5))
        arr = DoubleArrow(P(360, 700), P(360, 320), buff=0, color=MUTED, stroke_width=sw(4), tip_length=0.2)
        e_lab = label("excited", MUTED).next_to(e, UP, buff=0.15)
        g_lab = label("ground", MUTED).next_to(g, DOWN, buff=0.2)
        model = label("the model: 2 levels", INK).move_to(P(160, 170), aligned_edge=LEFT)
        self.add(e, g, arr, e_lab, g_lab, model)

        # ---------- 1. sublevels
        self.next_section("Real sodium: the ground level is really several sublevels")
        ga = Line(P(160, 700), P(560, 700), stroke_color=VIOLET, stroke_width=sw(5))
        gb = Line(P(160, 740), P(560, 740), stroke_color=GREEN, stroke_width=sw(5))
        real = label("real sodium: sublevels", INK).move_to(P(160, 170), aligned_edge=LEFT)
        self.play(FadeOut(model), run_time=0.3)
        self.play(ReplacementTransform(g, VGroup(ga, gb)), g_lab.animate.next_to(gb, DOWN, buff=0.2),
                  FadeIn(real), arr.animate.put_start_and_end_on(P(360, 680), P(360, 320)), run_time=1.2)
        self.wait(0.4)

        # ---------- 2. the hills
        self.next_section("In the molasses, the light shifts each sublevel up and down every quarter wavelength")
        zs = np.linspace(0, 1, 400)
        ca = VMobject(stroke_color=VIOLET, stroke_width=sw(5)).set_points_smoothly([P(zx(z), uy(Ua(z))) for z in zs])
        cb = VMobject(stroke_color=GREEN, stroke_width=sw(5)).set_points_smoothly([P(zx(z), uy(Ub(z))) for z in zs])
        axis = VGroup(Line(P(ZX0, 900), P(ZX1, 900), stroke_color=MUTED, stroke_width=sw(3)))
        for k in range(5):
            axis.add(Line(P(zx(k / 4), 894), P(zx(k / 4), 906), stroke_color=MUTED, stroke_width=sw(2)))
        axis.add(label("position →", MUTED, SMALL).move_to(P(ZX1, 944), aligned_edge=RIGHT))
        axis.add(label("λ/4", MUTED, SMALL).move_to(P((zx(0) + zx(0.25)) / 2, 944)))
        elab = label("energy ↑", MUTED, SMALL).move_to(P(ZX0 - 20, 260), aligned_edge=RIGHT)
        self.play(FadeOut(VGroup(e, arr, e_lab, g_lab)), run_time=0.5)
        self.play(ReplacementTransform(ga, ca), ReplacementTransform(gb, cb), FadeIn(axis), FadeIn(elab), run_time=1.8)
        self.wait(0.4)

        # ---------- 3. climb, pump, repeat
        self.next_section("An atom climbs a hill, gets pumped to the bottom of the other near the top, and ends too slow to climb")
        s = ValueTracker(0.0)

        def state():
            i = min(int(s.get_value()), len(PATH) - 1)
            return PATH[i]

        def atom():
            z, E, br = state()
            u = Ua(z) if br == "a" else Ub(z)
            return Dot(P(zx(z), uy(u)), radius=R(15), color=INK).set_z_index(5)
        dot = always_redraw(atom)

        def energy():
            z, E, br = state()
            return DashedLine(P(zx(max(z - 0.12, 0)), uy(E)), P(zx(min(z + 0.12, 1)), uy(E)),
                              dash_length=0.1, stroke_color=WARM, stroke_width=sw(3))
        en = always_redraw(energy)
        en_lab = always_redraw(lambda: label("its energy", WARM, SMALL).move_to(P(zx(max(state()[0] - 0.12, 0)), uy(state()[1]) - 30), aligned_edge=LEFT))
        self.play(FadeIn(dot), FadeIn(en), FadeIn(en_lab), run_time=0.4)

        # mark each pump as it happens: a drop arrow that stays
        jumps = [i for i in range(1, len(PATH)) if PATH[i][2] != PATH[i - 1][2]]
        last = 0
        drops = VGroup()
        for j in jumps:
            self.play(s.animate.set_value(j - 1), run_time=max(0.6, (j - last) / len(PATH) * 9), rate_func=linear)
            z = PATH[j][0]
            drop = Arrow(P(zx(z), uy(0.97)), P(zx(z), uy(-0.97)), buff=0, color=WARM, stroke_width=sw(4),
                         max_tip_length_to_length_ratio=0.12)
            ph = label("photon out", WARM, SMALL).move_to(P(zx(z), uy(-1.0) + 42))
            self.play(s.animate.set_value(j), GrowArrow(drop), FadeIn(ph), run_time=0.5)
            drops.add(drop, ph)
            last = j
        self.play(s.animate.set_value(len(PATH) - 1), run_time=max(0.8, (len(PATH) - last) / len(PATH) * 9), rate_func=linear)
        self.wait(0.6)
