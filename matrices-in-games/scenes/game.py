"""Manim scenes for "Moving Pictures: the matrices behind a video game frame".

Each next_section is one presenter advance in the talk.
Export each scene with manim_to_talk.py (see the --region used for each scene below).
"""
from manim import *

config.background_color = "#111111"

# Talk palette (from lib/talk.css)
INK = "#EDEDED"
MUTED = "#9A9A9A"
RULE = "#3A3A3A"
WARM = "#E8A33D"
COOL = "#5FB3D9"
GREEN = "#7BC67E"
ROSE = "#E27D7D"
VIOLET = "#B392F0"
FONT = "Fira Sans"
LBL = 17     # = 32 px CSS label on the 1920x1080 stage
SMALL = 15   # ~28 px


def txt(s, color=INK, size=LBL):
    return Text(s, font=FONT, font_size=size, color=color)


def num(v):
    v = int(v) if float(v).is_integer() else v
    return ("−" if v < 0 else "") + str(abs(v))


def coord(p):
    return f"({num(p[0])}, {num(p[1])})"


def grid(xr, yr, unit, color=RULE, width=1.5, opacity=1.0, axis_color=MUTED, axis_opacity=1.0):
    return NumberPlane(
        x_range=[xr[0], xr[1], 1], y_range=[yr[0], yr[1], 1],
        x_length=(xr[1] - xr[0]) * unit, y_length=(yr[1] - yr[0]) * unit,
        background_line_style={"stroke_color": color, "stroke_width": width, "stroke_opacity": opacity},
        faded_line_ratio=1, faded_line_style={"stroke_opacity": 0},
        axis_config={"stroke_color": axis_color, "stroke_width": 2.5, "stroke_opacity": axis_opacity,
                     "include_ticks": False},
    )


def ship(pl, pts, color=COOL):
    poly = Polygon(*[pl.c2p(*p) for p in pts], color=color, stroke_width=4,
                   fill_color=color, fill_opacity=0.22)
    dots = VGroup(*[Dot(pl.c2p(*p), radius=0.065, color=INK) for p in pts])
    return poly, dots


def vlabels(pl, pts, dirs, color=INK, names="ABC"):
    out = VGroup()
    for n, p, d in zip(names, pts, dirs):
        lab = txt(f"{n} {coord(p)}", color=color)
        lab.next_to(pl.c2p(*p), d, buff=0.14)
        out.add(lab)
    return out


# --------------------------------------------------------------------------
# Slide 1 - a game object is a mesh of points.  --region 900x900
# --------------------------------------------------------------------------
MESH_V = {"nose": (0, 3), "cL": (-1, 1), "cR": (1, 1), "wL": (-3, -1), "wR": (3, -1),
          "ctr": (0, -1), "tL": (-1, -2), "tR": (1, -2)}
MESH_T = [("nose", "cL", "cR"), ("cL", "cR", "ctr"), ("cL", "wL", "ctr"), ("cR", "ctr", "wR"),
          ("wL", "tL", "ctr"), ("wR", "ctr", "tR"), ("tL", "tR", "ctr")]


class ShipMesh(Scene):
    def construct(self):
        pl = grid((-4, 4), (-3, 4), 0.75)
        pl.move_to(ORIGIN)
        tris = VGroup(*[
            Polygon(*[pl.c2p(*MESH_V[k]) for k in t], color=COOL, stroke_width=3,
                    fill_color=COOL, fill_opacity=0.13)
            for t in MESH_T])
        self.add(pl, tris)                       # state 0: the wireframe ship

        self.next_section("Every corner of the mesh is a point with coordinates")
        dots = VGroup(*[Dot(pl.c2p(*p), radius=0.07, color=WARM) for p in MESH_V.values()])
        labs = VGroup()
        for key, d in [("nose", UP), ("wL", DOWN), ("wR", DOWN), ("tL", DOWN), ("tR", DOWN)]:
            labs.add(txt(coord(MESH_V[key]), color=WARM).next_to(pl.c2p(*MESH_V[key]), d, buff=0.14))
        self.play(LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.08), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(l, shift=0.1 * UP) for l in labs], lag_ratio=0.12), run_time=1.0)
        self.wait(0.4)


# --------------------------------------------------------------------------
# Slide 3 - a matrix is a move: columns = where i-hat and j-hat land.  --region 1040x1000
# --------------------------------------------------------------------------
class GridMove(Scene):
    def construct(self):
        shift = np.array([-0.4, -0.9, 0])
        bg = grid((-9, 9), (-9, 9), 1.0).shift(shift)
        mv = grid((-9, 9), (-9, 9), 1.0, color=COOL, width=2, opacity=0.38,
                  axis_color=COOL, axis_opacity=0.75).shift(shift)
        O = bg.c2p(0, 0)
        c = bg.c2p

        def arrow(a, b, color, w=7):
            return Arrow(c(*a), c(*b), buff=0, color=color, stroke_width=w,
                         max_tip_length_to_length_ratio=0.3, max_stroke_width_to_length_ratio=12)

        i_hat = arrow((0, 0), (1, 0), GREEN)
        j_hat = arrow((0, 0), (0, 1), ROSE)
        v_dot = Dot(c(2, 1), radius=0.09, color=WARM)
        i_lab = MathTex(r"\hat{\imath}", color=GREEN, font_size=40).next_to(c(0.5, 0), DOWN, buff=0.15)
        j_lab = MathTex(r"\hat{\jmath}", color=ROSE, font_size=40).next_to(c(0, 0.5), LEFT, buff=0.15)
        v_lab = txt("v = (2, 1)", color=WARM).next_to(c(2, 1), UR, buff=0.1)
        self.add(bg, mv, i_hat, j_hat, v_dot, i_lab, j_lab, v_lab)   # state 0

        self.next_section("v is two steps of i-hat then one step of j-hat")
        step2 = arrow((1, 0), (2, 0), GREEN, w=5)
        step3 = arrow((2, 0), (2, 1), ROSE, w=5)
        self.play(GrowArrow(step2), run_time=0.7)
        self.play(GrowArrow(step3), run_time=0.7)
        self.wait(0.4)

        self.next_section("The whole grid turns 90 degrees left and every arrow rides along")
        self.play(FadeOut(i_lab), FadeOut(j_lab), FadeOut(v_lab), run_time=0.35)
        movers = VGroup(mv, i_hat, j_hat, step2, step3, v_dot)
        self.play(Rotate(movers, angle=PI / 2, about_point=O), run_time=2.2)
        i_new = MathTex(r"\hat{\imath} \to (0,\,1)", color=GREEN, font_size=34).next_to(c(0, 0.5), RIGHT, buff=0.2)
        j_new = MathTex(r"\hat{\jmath} \to (-1,\,0)", color=ROSE, font_size=34).next_to(c(-0.5, 0), DOWN, buff=0.25)
        v_new = txt("v → (−1, 2)", color=WARM).next_to(c(-1, 2), LEFT, buff=0.2)
        self.play(FadeIn(i_new), FadeIn(j_new), FadeIn(v_new), run_time=0.6)
        self.wait(0.4)


# --------------------------------------------------------------------------
# Slide 4 - the demonstration: turn, combine, grow, move.  --region 1100x760
# --------------------------------------------------------------------------
P = [(0, 2), (-1, -1), (1, -1)]
RP = [(-2, 0), (1, -1), (1, 1)]
MP = [(-4, 0), (2, -2), (2, 2)]
FP = [(1, 2), (7, 0), (7, 4)]


class ShipDemo(Scene):
    def construct(self):
        pl = grid((-5, 8), (-3, 5), 0.6)
        pl.move_to(ORIGIN)
        O = pl.c2p(0, 0)
        poly, dots = ship(pl, P)
        labs = vlabels(pl, P, [UP, DL, DR])
        self.add(pl, poly, dots, labs)           # state 0: the ship matrix P

        # 1 ---- turn
        self.next_section("The ship turns 90 degrees left about the origin")
        ghost = DashedVMobject(poly.copy().set_fill(opacity=0).set_stroke(MUTED, 2.5), num_dashes=36)
        turn = Arc(radius=pl.x_axis.unit_size * 2.6, start_angle=PI / 2 + 0.15, angle=PI / 2 - 0.3,
                   arc_center=O, color=MUTED, stroke_width=4).add_tip(tip_length=0.22)
        self.play(FadeOut(labs), FadeIn(ghost), run_time=0.4)
        self.play(Create(turn), Rotate(VGroup(poly, dots), angle=PI / 2, about_point=O), run_time=1.8)
        labs = vlabels(pl, RP, [DOWN, RIGHT, RIGHT], color=WARM)
        self.play(FadeIn(labs), run_time=0.5)
        self.wait(0.4)

        # 2 ---- combine (no motion: tidy up while M is computed)
        self.next_section("Turn and grow are combined into one matrix M")
        self.play(FadeOut(ghost), FadeOut(turn), labs.animate.set_color(INK), run_time=0.6)
        self.wait(0.3)

        # 3 ---- grow
        self.next_section("The power-up doubles the ship's size")
        ghost = DashedVMobject(poly.copy().set_fill(opacity=0).set_stroke(MUTED, 2.5), num_dashes=36)
        self.play(FadeOut(labs), FadeIn(ghost), run_time=0.4)
        self.play(poly.animate.scale(2, about_point=O),
                  *[d.animate.move_to(pl.c2p(*p)) for d, p in zip(dots, MP)], run_time=1.6)
        labs = vlabels(pl, MP, [UP, RIGHT, RIGHT], color=WARM)
        self.play(FadeIn(labs), run_time=0.5)
        self.wait(0.4)

        # 4 ---- move
        self.next_section("The ship slides to its place in the world, plus (5, 2)")
        # one arrow: the ship's centre (0, 0) moves to its world position (5, 2)
        centre = Dot(O, radius=0.07, color=WARM)
        shift_arrow = Arrow(O, pl.c2p(5, 2), buff=0, color=WARM, stroke_width=5,
                            max_tip_length_to_length_ratio=0.1)
        plus = txt("+ (5, 2)", color=WARM).move_to(pl.c2p(3.7, 0.5))
        for m in (centre, shift_arrow, plus):
            m.set_z_index(3)
        self.play(FadeOut(labs), FadeOut(ghost), run_time=0.4)
        ghost = DashedVMobject(poly.copy().set_fill(opacity=0).set_stroke(MUTED, 2.5), num_dashes=40)
        self.play(FadeIn(ghost), FadeIn(centre), GrowArrow(shift_arrow), FadeIn(plus), run_time=0.9)
        offset = pl.c2p(5, 2) - O
        self.play(VGroup(poly, dots).animate.shift(offset), run_time=1.6)
        labs = vlabels(pl, FP, [UP, DOWN, UP], color=WARM)
        self.play(FadeIn(labs), run_time=0.6)
        self.wait(0.4)


# --------------------------------------------------------------------------
# Slide 5 - the determinant is the area scale factor.  --region 1000x860
# --------------------------------------------------------------------------
class AreaCheck(Scene):
    def construct(self):
        pl = grid((-5, 3), (-3, 3), 0.85)
        pl.move_to(ORIGIN)
        O = pl.c2p(0, 0)
        c = pl.c2p
        sq = Polygon(c(0, 0), c(1, 0), c(1, 1), c(0, 1), color=WARM, stroke_width=4,
                     fill_color=WARM, fill_opacity=0.35)
        sh = Polygon(*[c(*p) for p in P], color=COOL, stroke_width=4, fill_color=COOL, fill_opacity=0.22)
        sh.set_z_index(0)
        sq.set_z_index(1)

        def labels(sq_at, sh_at, sq_text, sh_text):
            a = txt(sq_text, color=WARM).move_to(c(*sq_at))
            b = txt(sh_text, color=COOL).move_to(c(*sh_at))
            return a, b

        la, lb = labels((1.75, 1.35), (0, -1.55), "area 1", "area 3")
        self.add(pl, sh, sq, la, lb)             # state 0

        self.next_section("Turning by R: both areas stay the same")
        self.play(FadeOut(la), FadeOut(lb), run_time=0.3)
        self.play(Rotate(VGroup(sh, sq), angle=PI / 2, about_point=O), run_time=1.6)
        la, lb = labels((-0.5, 1.55), (-0.4, -1.45), "area 1", "area 3")
        self.play(FadeIn(la), FadeIn(lb), run_time=0.5)
        self.wait(0.4)

        self.next_section("Growing by S: every area becomes 4 times bigger")
        self.play(FadeOut(la), FadeOut(lb), run_time=0.3)
        self.play(VGroup(sh, sq).animate.scale(2, about_point=O), run_time=1.6)
        la, lb = labels((-1, 2.45), (-0.6, -2.35), "area 4", "area 12")
        self.play(FadeIn(la, scale=1.15), FadeIn(lb, scale=1.15), run_time=0.6)
        self.wait(0.4)


# --------------------------------------------------------------------------
# Title slide - just for fun: the grid turns inside out under z -> 0.75 / z,
# so every straight line becomes a circle.  --region 1060x1080
# --------------------------------------------------------------------------
def fun_grid(extent=3.25, step=0.5):
    # lines sit at +-0.25, +-0.75, ... so none passes through the origin (1/z would blow up there)
    g = VGroup()
    xs = list(np.arange(-extent, extent + 1e-6, step))
    cv = color_gradient([COOL, VIOLET, ROSE], len(xs))
    ch = color_gradient([GREEN, COOL, VIOLET], len(xs))
    for i, x in enumerate(xs):
        g.add(Line([x, -extent, 0], [x, extent, 0], stroke_width=2.6, color=cv[i]).insert_n_curves(140))
    for i, y in enumerate(xs):
        g.add(Line([-extent, y, 0], [extent, y, 0], stroke_width=2.6, color=ch[i]).insert_n_curves(140))
    return g


class TitleWarp(Scene):
    def construct(self):
        g = fun_grid()
        self.add(g)                              # state 0: a calm square grid

        self.next_section("The grid turns inside out and every straight line becomes a circle")
        self.play(ApplyComplexFunction(lambda z: 0.75 / z, g), run_time=3.2, rate_func=smooth)
        self.play(Rotate(g, angle=PI / 2, about_point=ORIGIN), run_time=2.4, rate_func=smooth)
        self.wait(0.5)
