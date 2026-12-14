"""Manim scenes for "Moving Pictures with Matrices: Linear Algebra in Video Games".

Each next_section is one presenter advance in the talk. A section whose name
starts with "intro:" is not an advance: it plays by itself when the slide is
entered going forward (split_intro.py moves it into the manifest's "intro").

Continuity between slides: a scene that continues the previous slide's picture
first rebuilds that picture exactly (replay_previous, not rendered), shifted
into its own region, and its intro animates from there. So the last frame of
one clip and the first frame of the next are the same picture on the stage.

Regions on the 1920x1080 stage (left, top, width x height), see build.sh:
  TitleWarp  860, 0     1060x1080
  ShipMesh   860, 0     1060x1080   (same region: continues TitleWarp)
  GridMove    40, 40    1040x1000
  ShipDemo    30, 40    1100x1000   (covers GridMove's region: continues it)
  AreaCheck   30, 40    1100x1000   (same region: continues ShipDemo)
"""
from manim import *

config.background_color = "#111111"

# Talk palette (from lib/talk.css)
GROUND = "#111111"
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
PX = 1 / 135  # one stage pixel in Manim units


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


def ghost_of(poly, dashes=36):
    """A dashed copy of the ship's outline. Added under the ship, it is hidden
    until the ship moves away, so it is left behind rather than faded in."""
    g = DashedVMobject(poly.copy().set_fill(opacity=0).set_stroke(MUTED, 2.5), num_dashes=dashes)
    g.set_z_index(1)
    return g


def follow(label, start_anchor, anchor_at):
    """Keep a label's offset from a moving point. anchor_at(alpha) gives the point."""
    off = label.get_center() - start_anchor
    return UpdateFromAlphaFunc(label, lambda m, a: m.move_to(anchor_at(a) + off))


def orbit(label, about, angle):
    """Carry a label around a point with the object it names, keeping the text upright."""
    c0 = label.get_center()
    return UpdateFromAlphaFunc(label, lambda m, a: m.move_to(about + rotate_vector(c0 - about, a * angle)))


def frame_masks(keep_left, keep_right, keep_bottom=-10.0, keep_top=10.0):
    """Ground-coloured blocks that hide everything outside a window, so a picture
    rebuilt from a smaller region shows exactly what that region showed."""
    big = 20
    kw = dict(fill_color=GROUND, fill_opacity=1, stroke_width=0)
    left = Rectangle(width=big, height=2 * big, **kw).next_to([keep_left, 0, 0], LEFT, buff=0)
    right = Rectangle(width=big, height=2 * big, **kw).next_to([keep_right, 0, 0], RIGHT, buff=0)
    bottom = Rectangle(width=2 * big, height=big, **kw).next_to([0, keep_bottom, 0], DOWN, buff=0)
    top = Rectangle(width=2 * big, height=big, **kw).next_to([0, keep_top, 0], UP, buff=0)
    m = VGroup(left, right, bottom, top)
    m.set_z_index(100)
    return m


def grid_lines(pl):
    """A plane's visible lines as plain Lines keyed by grid coordinate:
    ({x: vertical}, {y: horizontal}, x_axis, y_axis)."""
    def style(m):
        return dict(stroke_color=m.get_stroke_color(), stroke_width=m.get_stroke_width(),
                    stroke_opacity=m.get_stroke_opacity())
    vert, hor = {}, {}
    for l in pl.background_lines:
        a, b = l.get_start(), l.get_end()
        u = pl.p2c(l.get_center())
        if abs(a[0] - b[0]) < 1e-6:
            vert[round(u[0])] = Line(a, b, **style(l))
        else:
            hor[round(u[1])] = Line(a, b, **style(l))
    ax = Line(pl.x_axis.get_start(), pl.x_axis.get_end(), **style(pl.x_axis))
    ay = Line(pl.y_axis.get_start(), pl.y_axis.get_end(), **style(pl.y_axis))
    return vert, hor, ax, ay


def vanishing(line, at=None):
    """A zero-length copy of a line (at its centre, or at a point): a line that
    morphs into it shrinks away to nothing instead of fading."""
    p = line.get_center() if at is None else at
    z = Line(p, p + 1e-4 * RIGHT, stroke_color=line.get_stroke_color(),
             stroke_width=line.get_stroke_width(), stroke_opacity=line.get_stroke_opacity())
    z.set_cap_style(CapStyleType.BUTT)
    return z


def zoom_grid(src, dst, end_opacity=None):
    """Morph plane src into plane dst line by line, like a camera zoom: the line
    at grid coordinate u goes to dst's line at u. Lines outside dst's range
    head for where u would be and shrink away there. Returns (lines drawn like
    src, their targets)."""
    sv, sh, sx, sy = grid_lines(src)
    dv, dh, dx, dy = grid_lines(dst)
    a, b = VGroup(), VGroup()
    for s_lines, d_lines, vertical in ((sv, dv, True), (sh, dh, False)):
        lo, hi = min(d_lines), max(d_lines)
        for u in sorted(s_lines):
            a.add(s_lines[u])
            if lo <= u <= hi:
                b.add(d_lines[u].copy())
            else:
                at = (np.array([dst.c2p(u, 0)[0], dy.get_center()[1], 0]) if vertical
                      else np.array([dx.get_center()[0], dst.c2p(0, u)[1], 0]))
                b.add(vanishing(d_lines[lo], at))
    a.add(sx, sy)
    b.add(dx.copy(), dy.copy())
    if end_opacity is not None:
        b.set_stroke(opacity=end_opacity)
    return a, b


class TalkScene(Scene):
    _skip_depth = 0

    def sec(self, name):
        self.next_section(name, skip_animations=self._skip_depth > 0)

    def replay_previous(self, build, shift=ORIGIN):
        """Rebuild the previous slide's final picture without rendering it."""
        if self._skip_depth == 0:
            self.next_section("previous slide (not rendered)", skip_animations=True)
        self._skip_depth += 1
        out = build(self)
        self._skip_depth -= 1
        if self._skip_depth == 0 and np.any(shift):
            for m in self.mobjects:
                m.shift(shift)
        return out


# --------------------------------------------------------------------------
# Title slide - just for fun: the grid turns inside out under z -> 0.75 / z,
# so every straight line becomes a circle.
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


def build_titlewarp(s):
    g = fun_grid()
    s.add(g)                                     # state 0: a calm square grid

    s.sec("The grid turns inside out and every straight line becomes a circle")
    s.play(ApplyComplexFunction(lambda z: 0.75 / z, g), run_time=3.2, rate_func=smooth)
    s.play(Rotate(g, angle=PI / 2, about_point=ORIGIN), run_time=2.4, rate_func=smooth)
    s.wait(0.5)
    return {"g": g}


class TitleWarp(TalkScene):
    def construct(self):
        build_titlewarp(self)


# --------------------------------------------------------------------------
# Slide 2 - a game object is a mesh of points.
# Intro: the title's circles straighten back out and become the ship's grid.
# --------------------------------------------------------------------------
MESH_V = {"nose": (0, 3), "cL": (-1, 1), "cR": (1, 1), "wL": (-3, -1), "wR": (3, -1),
          "ctr": (0, -1), "tL": (-1, -2), "tR": (1, -2)}
MESH_T = [("nose", "cL", "cR"), ("cL", "cR", "ctr"), ("cL", "wL", "ctr"), ("cR", "ctr", "wR"),
          ("wL", "tL", "ctr"), ("wR", "ctr", "tR"), ("tL", "tR", "ctr")]
MESH_SHIFT = RIGHT * 20 * PX   # keeps the ship where it was on the stage in its old 900x900 region


def plane_lines(pl):
    """The plane's visible lines as plain Lines (verticals, horizontals), styled like the plane."""
    vert, hor = [], []
    for l in pl.background_lines:
        a, b = l.get_start(), l.get_end()
        (vert if abs(a[0] - b[0]) < 1e-6 else hor).append(
            Line(a, b, stroke_color=RULE, stroke_width=1.5))
    vert.append(Line(pl.y_axis.get_start(), pl.y_axis.get_end(), stroke_color=MUTED, stroke_width=2.5))
    hor.append(Line(pl.x_axis.get_start(), pl.x_axis.get_end(), stroke_color=MUTED, stroke_width=2.5))
    vert.sort(key=lambda l: l.get_center()[0])
    hor.sort(key=lambda l: l.get_center()[1])
    return vert, hor


def build_shipmesh(s):
    tw = s.replay_previous(build_titlewarp)
    g = tw["g"]
    pl = grid((-4, 4), (-3, 4), 0.75)
    pl.move_to(ORIGIN).shift(MESH_SHIFT)
    tris = VGroup(*[
        Polygon(*[pl.c2p(*MESH_V[k]) for k in t], color=COOL, stroke_width=3,
                fill_color=COOL, fill_opacity=0.13)
        for t in MESH_T])

    s.sec("intro: the circles straighten out into the ship's grid and the mesh draws in")
    # w = i * 0.75 / z  ->  0.75 i / w = z: the same map undoes the warp and the turn
    s.play(ApplyComplexFunction(lambda w: 0.75j / w, g), run_time=2.0, rate_func=smooth)
    vert, hor = plane_lines(pl)
    n = len(g) // 2
    tgt = VGroup()
    for lines in (vert, hor):              # 14 rainbow lines onto 8: the spare ones shrink away
        used = set()
        for k in range(n):
            i = round(k * (len(lines) - 1) / (n - 1))
            tgt.add(vanishing(lines[i]) if i in used else lines[i].copy())
            used.add(i)
    s.play(Transform(g, tgt), run_time=1.3, rate_func=smooth)
    s.remove(g)
    s.add(pl)
    s.play(LaggedStart(*[Create(t) for t in tris], lag_ratio=0.18), run_time=1.5)
    s.wait(0.3)                                  # state 0: the wireframe ship

    s.sec("Every corner of the mesh is a point with coordinates")
    dots = VGroup(*[Dot(pl.c2p(*p), radius=0.07, color=WARM) for p in MESH_V.values()])
    labs = VGroup()
    for key, d in [("nose", UP), ("wL", DOWN), ("wR", DOWN), ("tL", DOWN), ("tR", DOWN)]:
        labs.add(txt(coord(MESH_V[key]), color=WARM).next_to(pl.c2p(*MESH_V[key]), d, buff=0.14))
    s.play(LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.08), run_time=1.2)
    s.play(LaggedStart(*[Write(l) for l in labs], lag_ratio=0.12), run_time=1.0)
    s.wait(0.4)
    return {"pl": pl, "tris": tris, "dots": dots, "labs": labs}


class ShipMesh(TalkScene):
    def construct(self):
        build_shipmesh(self)


# --------------------------------------------------------------------------
# Slide 4 - a matrix is a move: columns = where i-hat and j-hat land.
# Intro: drawn from an empty board (the slide before has no picture).
# --------------------------------------------------------------------------
GM_SHIFT = np.array([-0.4, -0.9, 0])


def build_gridmove(s):
    bg = grid((-9, 9), (-9, 9), 1.0).shift(GM_SHIFT)
    mv = grid((-9, 9), (-9, 9), 1.0, color=COOL, width=2, opacity=0.38,
              axis_color=COOL, axis_opacity=0.75).shift(GM_SHIFT)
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
    for m in (v_dot, i_lab, j_lab, v_lab):
        m.set_z_index(1)

    s.sec("intro: the grid and the two arrows draw in")
    s.play(Create(bg, lag_ratio=0), Create(mv, lag_ratio=0), run_time=1.3)
    s.play(GrowArrow(i_hat), GrowArrow(j_hat), run_time=0.6)
    s.play(GrowFromCenter(v_dot), Write(i_lab), Write(j_lab), Write(v_lab), run_time=0.7)
    s.wait(0.3)                                  # state 0

    s.sec("v is two steps of i-hat then one step of j-hat")
    step2 = arrow((1, 0), (2, 0), GREEN, w=5)
    step3 = arrow((2, 0), (2, 1), ROSE, w=5)
    s.play(GrowArrow(step2), run_time=0.7)
    s.play(GrowArrow(step3), run_time=0.7)
    s.wait(0.4)

    s.sec("The whole grid turns 90 degrees left and every arrow rides along")
    movers = VGroup(mv, i_hat, j_hat, step2, step3, v_dot)
    # the labels travel with their arrows and stay upright
    s.play(Rotate(movers, angle=PI / 2, about_point=O),
           orbit(i_lab, O, PI / 2), orbit(j_lab, O, PI / 2), orbit(v_lab, O, PI / 2), run_time=2.2)
    i_new = MathTex(r"\hat{\imath}", r"\to (0,\,1)", color=GREEN, font_size=34).next_to(c(0, 0.5), RIGHT, buff=0.2)
    j_new = MathTex(r"\hat{\jmath}", r"\to (-1,\,0)", color=ROSE, font_size=34).next_to(c(-0.5, 0), DOWN, buff=0.25)
    v_new = txt("v → (−1, 2)", color=WARM).next_to(c(-1, 2), LEFT, buff=0.2)
    for m in (i_new, j_new, v_new):
        m.set_z_index(1)
    s.play(ReplacementTransform(i_lab, i_new[0]), Write(i_new[1]),
           ReplacementTransform(j_lab, j_new[0]), Write(j_new[1]),
           ReplacementTransform(v_lab, v_new), run_time=0.8)
    s.wait(0.4)
    return {"bg": bg, "mv": mv, "O": O, "arrows": VGroup(i_hat, j_hat, step2, step3), "v_dot": v_dot,
            "labels": VGroup(i_new, j_new, v_new)}


class GridMove(TalkScene):
    def construct(self):
        build_gridmove(self)


# --------------------------------------------------------------------------
# Slide 5 - the demonstration: turn, combine, grow, move.
# Intro: the turned grid from slide 4 turns back, zooms out into this grid,
# and the ship draws in.
# --------------------------------------------------------------------------
P = [(0, 2), (-1, -1), (1, -1)]
RP = [(-2, 0), (1, -1), (1, 1)]
MP = [(-4, 0), (2, -2), (2, 2)]
FP = [(1, 2), (7, 0), (7, 4)]
DEMO_SHIFT = DOWN * 10 * PX      # keeps the picture where it was in its old 1100x760 region
GM_IN_DEMO = LEFT * 20 * PX      # GridMove's region centre, seen from ShipDemo's


def build_shipdemo(s):
    gm = s.replay_previous(build_gridmove, shift=GM_IN_DEMO)
    # GridMove's region is 1040 wide at x = 40; this one is 1100 wide at x = 30
    masks = frame_masks(-540 * PX, 500 * PX)
    s.add(masks)

    pl = grid((-5, 8), (-3, 5), 0.6)
    pl.move_to(ORIGIN).shift(DEMO_SHIFT)
    O = pl.c2p(0, 0)
    poly, dots = ship(pl, P)
    labs = vlabels(pl, P, [UP, DL, DR])
    poly.set_z_index(2)
    dots.set_z_index(3)
    labs.set_z_index(4)

    s.sec("intro: the turned grid turns back, zooms out, and the ship draws in")
    O1 = gm["bg"].c2p(0, 0)                      # after the shift into this region
    s.play(Unwrite(gm["labels"]), Uncreate(gm["arrows"]), ShrinkToCenter(gm["v_dot"]),
           Rotate(gm["mv"], angle=-PI / 2, about_point=O1), run_time=1.0)
    bg_a, bg_b = zoom_grid(gm["bg"], pl)
    mv_a, mv_b = zoom_grid(gm["mv"], pl, end_opacity=0)   # the blue grid merges into the grey one
    s.remove(gm["bg"], gm["mv"])
    s.add(bg_a, mv_a)
    s.play(Transform(bg_a, bg_b), Transform(mv_a, mv_b),
           masks[0].animate.shift(LEFT * 2), masks[1].animate.shift(RIGHT * 2), run_time=1.4)
    s.remove(bg_a, mv_a, masks)
    s.add(pl)
    s.play(Create(poly), LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.2), run_time=0.9)
    s.play(LaggedStart(*[Write(l) for l in labs], lag_ratio=0.15), run_time=0.7)
    s.wait(0.3)                                  # state 0: the ship matrix P

    # 1 ---- turn
    s.sec("The ship turns 90 degrees left about the origin")
    ghost = ghost_of(poly)
    s.add(ghost)                                 # under the ship: shows once the ship has moved
    turn = Arc(radius=pl.x_axis.unit_size * 2.6, start_angle=PI / 2 + 0.15, angle=PI / 2 - 0.3,
               arc_center=O, color=MUTED, stroke_width=4).add_tip(tip_length=0.22)
    s.play(Create(turn), Rotate(VGroup(poly, dots), angle=PI / 2, about_point=O),
           *[orbit(l, O, PI / 2) for l in labs], run_time=1.8)
    new = vlabels(pl, RP, [DOWN, RIGHT, RIGHT], color=WARM).set_z_index(4)
    s.play(*[ReplacementTransform(a, b) for a, b in zip(labs, new)], run_time=0.6)
    labs = new
    s.wait(0.4)

    # 2 ---- combine (no motion: tidy up while M is computed)
    s.sec("Turn and grow are combined into one matrix M")
    s.play(Uncreate(ghost), Uncreate(turn), labs.animate.set_color(INK), run_time=0.6)
    s.wait(0.3)

    # 3 ---- grow
    s.sec("The power-up doubles the ship's size")
    ghost = ghost_of(poly)
    s.add(ghost)
    starts = [pl.c2p(*p) for p in RP]
    ends = [pl.c2p(*p) for p in MP]
    s.play(poly.animate.scale(2, about_point=O),
           *[d.animate.move_to(e) for d, e in zip(dots, ends)],
           *[follow(l, a, lambda t, a=a, e=e: a + t * (e - a)) for l, a, e in zip(labs, starts, ends)],
           run_time=1.6)
    new = vlabels(pl, MP, [UP, RIGHT, RIGHT], color=WARM).set_z_index(4)
    s.play(*[ReplacementTransform(a, b) for a, b in zip(labs, new)], run_time=0.6)
    labs = new
    s.wait(0.4)

    # 4 ---- move
    s.sec("The ship slides to its place in the world, plus (5, 2)")
    # one arrow: the ship's centre (0, 0) moves to its world position (5, 2)
    centre = Dot(O, radius=0.07, color=WARM)
    shift_arrow = Arrow(O, pl.c2p(5, 2), buff=0, color=WARM, stroke_width=5,
                        max_tip_length_to_length_ratio=0.1)
    plus = txt("+ (5, 2)", color=WARM).move_to(pl.c2p(3.7, 0.5))
    for m in (centre, shift_arrow, plus):
        m.set_z_index(3)
    old_ghost = ghost
    ghost = ghost_of(poly, dashes=40)
    s.add(ghost)
    s.play(Uncreate(old_ghost), GrowFromCenter(centre), GrowArrow(shift_arrow), Write(plus), run_time=0.9)
    offset = pl.c2p(5, 2) - O
    s.play(VGroup(poly, dots).animate.shift(offset),
           *[follow(l, ORIGIN, lambda t: t * offset) for l in labs], run_time=1.6)
    new = vlabels(pl, FP, [UP, DOWN, UP], color=WARM).set_z_index(4)
    s.play(*[ReplacementTransform(a, b) for a, b in zip(labs, new)], run_time=0.6)
    labs = new
    s.wait(0.4)
    return {"pl": pl, "O": O, "poly": poly, "dots": dots, "labs": labs, "ghost": ghost,
            "centre": centre, "shift_arrow": shift_arrow, "plus": plus}


class ShipDemo(TalkScene):
    def construct(self):
        build_shipdemo(self)


# --------------------------------------------------------------------------
# Slide 6 - the determinant is the area scale factor.
# Intro: the demo ship rewinds (back, smaller, un-turned) to P, the grid
# zooms in, and the unit square grows out of the origin.
# --------------------------------------------------------------------------
AREA_SHIFT = (LEFT * 20 + DOWN * 40) * PX   # keeps the picture where it was in its old 1000x860 region


def build_areacheck(s):
    sd = s.replay_previous(build_shipdemo)      # same region: no shift
    pl1, O1, poly, dots = sd["pl"], sd["O"], sd["poly"], sd["dots"]

    pl = grid((-5, 3), (-3, 3), 0.85)
    pl.move_to(ORIGIN).shift(AREA_SHIFT)
    O = pl.c2p(0, 0)
    c = pl.c2p
    sq = Polygon(c(0, 0), c(1, 0), c(1, 1), c(0, 1), color=WARM, stroke_width=4,
                 fill_color=WARM, fill_opacity=0.35)
    sq.set_z_index(3)

    def labels(sq_at, sh_at, sq_text, sh_text):
        a = txt(sq_text, color=WARM).move_to(c(*sq_at))
        b = txt(sh_text, color=COOL).move_to(c(*sh_at))
        a.set_z_index(4)
        b.set_z_index(4)
        return a, b

    s.sec("intro: the ship rewinds to P, the grid zooms in, and the unit square grows")
    s.play(Unwrite(sd["labs"]), Unwrite(sd["plus"]), Uncreate(sd["ghost"]), Uncreate(sd["shift_arrow"]),
           ShrinkToCenter(sd["centre"]), run_time=0.7)
    back = O1 - pl1.c2p(5, 2)
    s.play(VGroup(poly, dots).animate.shift(back), run_time=0.6)
    s.play(poly.animate.scale(0.5, about_point=O1),
           *[d.animate.move_to(pl1.c2p(*p)) for d, p in zip(dots, RP)], run_time=0.6)
    s.play(Rotate(VGroup(poly, dots), angle=-PI / 2, about_point=O1), run_time=0.7)
    sh = Polygon(*[c(*p) for p in P], color=COOL, stroke_width=4, fill_color=COOL, fill_opacity=0.22)
    sh.set_z_index(2)
    za, zb = zoom_grid(pl1, pl)
    s.remove(pl1)
    s.add(za)
    s.play(Transform(za, zb), ReplacementTransform(poly, sh),
           *[d.animate.move_to(c(*p)) for d, p in zip(dots, P)], run_time=1.2)
    s.remove(za)
    s.add(pl)
    la, lb = labels((1.75, 1.35), (0, -1.55), "area 1", "area 3")
    s.play(GrowFromPoint(sq, O), ShrinkToCenter(dots), Write(la), Write(lb), run_time=0.8)
    s.wait(0.3)                                  # state 0

    s.sec("Turning by R: both areas stay the same")
    na, nb = labels((-0.5, 1.55), (-0.4, -1.45), "area 1", "area 3")
    s.play(Rotate(VGroup(sh, sq), angle=PI / 2, about_point=O),
           la.animate.move_to(na), lb.animate.move_to(nb), run_time=1.6)
    s.wait(0.4)

    s.sec("Growing by S: every area becomes 4 times bigger")
    na, nb = labels((-1, 2.45), (-0.6, -2.35), "area 4", "area 12")
    s.play(VGroup(sh, sq).animate.scale(2, about_point=O),
           la.animate.move_to(na), lb.animate.move_to(nb), run_time=1.6)
    s.play(ReplacementTransform(la, na), ReplacementTransform(lb, nb), run_time=0.6)
    s.wait(0.4)


class AreaCheck(TalkScene):
    def construct(self):
        build_areacheck(self)
