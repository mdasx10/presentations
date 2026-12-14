"""One sodium atom, one laser beam, drawn in velocity space.

Each scattered photon is an absorption (kick of v_r = 2.946 cm/s along the beam, here
towards -x) and a spontaneous emission (kick of v_r in a random 3D direction; the plane
shows its x and y parts). The atom starts at +2 m/s, moving towards the laser.

Sections:
  1. absorb one photon: 2.9 cm/s slower
  2. emit it again in a random direction
  3. zoom out: 68 photons later the atom is stopped (and wobbles)
  4. 68 more: the same beam has it moving left at 2 m/s
"""
import numpy as np
from manim import *
from palette import GROUND, INK, MUTED, RULE, WARM, COOL
from stage import P, sw, R, LABEL, SMALL, label, PLANE_CX, PLANE_CY, PLANE_S, VR

config.background_color = GROUND

V_START = 200.0          # cm/s
N_PHOTONS = 136

# the photon-by-photon velocity history: points after each half-event
rng = np.random.default_rng(9470)
pts = [np.array([V_START, 0.0])]
for i in range(N_PHOTONS):
    v = pts[-1] + np.array([-VR, 0.0])                      # absorption from the laser (travelling -x)
    pts.append(v)
    if i == 0:
        d = np.array([np.cos(np.radians(115)), np.sin(np.radians(115))])   # first emission: shown in the plane
    else:
        cz = rng.uniform(-1, 1); ph = rng.uniform(0, 2 * np.pi); s = np.sqrt(1 - cz * cz)
        d = np.array([s * np.cos(ph), s * np.sin(ph)])     # isotropic 3D, x and y parts
    pts.append(v + VR * d)
PTS = np.array(pts)      # 2 * N_PHOTONS + 1 points


class PhotonKicks(Scene):
    def construct(self):
        S_IN, X_IN = 70.0, 1000.0           # zoomed in: px per cm/s, stage x of the starting velocity
        u = ValueTracker(0.0)               # zoom progress, 0 = in, 1 = out
        n = ValueTracker(0.0)               # half-events shown
        VA = PTS[2][0]                      # the atom's vx when the zoom happens: it stays in view throughout

        def scale():
            return S_IN ** (1 - u.get_value()) * PLANE_S ** u.get_value()

        def centre():
            xin = X_IN + (VA - V_START) * S_IN
            xout = PLANE_CX + VA * PLANE_S
            xa = xin + (xout - xin) * u.get_value()
            return VA - (xa - PLANE_CX) / scale()

        def X(vx):
            return PLANE_CX + (vx - centre()) * scale()

        def Y(vy):
            return PLANE_CY - vy * scale()

        def at(v):
            return P(X(v[0]), Y(v[1]))

        def current():
            k = n.get_value(); i = int(np.floor(k)); f = k - i
            if i >= len(PTS) - 1:
                return PTS[-1]
            return PTS[i] * (1 - f) + PTS[i + 1] * f

        # ---------- scaffolding: axes of the velocity plane, drawn from the trackers
        def axes():
            g = VGroup()
            g.add(Line(P(330, Y(0)), P(1390, Y(0)), stroke_color=RULE, stroke_width=sw(2)))
            x0 = X(0)
            if 330 <= x0 <= 1390:
                g.add(Line(P(x0, 120), P(x0, 1000), stroke_color=RULE, stroke_width=sw(2)))
            if scale() < 4:
                for m in range(-3, 4):
                    x = X(100 * m)
                    if 330 <= x <= 1390:
                        g.add(Line(P(x, Y(0) + 6), P(x, Y(0) + 18), stroke_color=MUTED, stroke_width=sw(2)))
                        g.add(label(f"{m:+d}" if m else "0", MUTED, SMALL).move_to(P(x, Y(0) + 44)))
            return g

        grid = always_redraw(axes)
        vlab = label("velocity (m/s)", MUTED, SMALL).move_to(P(1290, 652))
        vlab.set_opacity(0)

        # laser: comes in from the right, travelling left
        beam = Arrow(P(1860, 150), P(1560, 150), buff=0, color=COOL, stroke_width=sw(6),
                     max_tip_length_to_length_ratio=0.12)
        beam_lab = label("laser", COOL).move_to(P(1710, 104))

        trail = always_redraw(lambda: VMobject(stroke_color=INK, stroke_width=sw(2.5), stroke_opacity=0.55)
                              .set_points_as_corners([at(p) for p in list(PTS[:int(np.floor(n.get_value())) + 1]) + [current()]]))
        atom = always_redraw(lambda: Dot(at(current()), radius=R(15), color=INK))

        def readout():
            v = current()
            k = n.get_value()
            g = VGroup(label(f"velocity  {v[0] / 100:+.3f} m/s", INK).move_to(P(140, 170), aligned_edge=LEFT),
                       label(f"photons  {int(np.ceil(k / 2 - 1e-9))}", MUTED).move_to(P(140, 222), aligned_edge=LEFT))
            return g
        read = always_redraw(readout)
        self.add(grid, vlab, trail, atom, read, beam, beam_lab)

        # ---------- 1. absorb
        self.next_section("Absorb one photon from the laser: the atom is 2.9 cm/s slower")
        a0, a1 = PTS[0], PTS[1]
        kick = Arrow(at(a0), at(a1), buff=0, color=COOL, stroke_width=sw(6), max_tip_length_to_length_ratio=0.25)
        kick_lab = label("−2.9 cm/s", COOL).next_to(kick, DOWN, buff=0.22)
        self.play(GrowArrow(kick), FadeIn(kick_lab), n.animate.set_value(1), run_time=1.2)
        self.wait(0.4)

        # ---------- 2. emit
        self.next_section("Spit the photon back out in a random direction: a kick the same size, any way")
        e1 = PTS[2]
        emit = Arrow(at(a1), at(e1), buff=0, color=MUTED, stroke_width=sw(6), max_tip_length_to_length_ratio=0.25)
        emit_lab = label("random direction", MUTED).next_to(at(e1), LEFT, buff=0.3)
        self.play(GrowArrow(emit), FadeIn(emit_lab), n.animate.set_value(2), run_time=1.2)
        self.wait(0.4)

        # ---------- 3. zoom out, 68 photons
        self.next_section("Zoom out: 68 photons later the atom is stopped, give or take a wobble")
        self.play(FadeOut(kick), FadeOut(kick_lab), FadeOut(emit), FadeOut(emit_lab), run_time=0.4)
        self.play(u.animate.set_value(1.0), vlab.animate.set_opacity(1),
                  run_time=1.6, rate_func=smooth)
        self.play(n.animate.set_value(2 * 68), run_time=3.2, rate_func=linear)
        self.wait(0.4)

        # ---------- 4. keeps pushing
        self.next_section("68 more photons: the same beam now has the atom moving left at 2 m/s")
        self.play(n.animate.set_value(2 * N_PHOTONS), run_time=3.0, rate_func=linear)
        self.wait(0.5)
