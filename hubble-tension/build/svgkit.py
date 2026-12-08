"""Shared SVG builders for the Hubble-tension talks (stage px on the 1920x1080 stage).

Colour meaning, kept across all four days:
  cool  = late-universe / local measurements (~73)
  rose  = early-universe / LambdaCDM prediction (~67)
  violet= TRGB/JAGB route of Freedman's CCHP (~70)
  green = independent geometric or Cepheid-free methods
  warm  = the pivotal quantity on a slide (H0, the gap)
"""
import html

COL = dict(ink="var(--ink)", muted="var(--muted)", rule="var(--rule)", cool="var(--cool)", rose="var(--rose)",
           violet="var(--violet)", green="var(--green)", warm="var(--warm)")


def esc(s):
    return html.escape(str(s), quote=False)


class Axis:
    """Linear H0 axis from lo to hi mapped to x0..x1."""
    def __init__(self, x0, x1, lo, hi):
        self.x0, self.x1, self.lo, self.hi = x0, x1, lo, hi

    def x(self, v):
        return self.x0 + (self.x1 - self.x0) * (v - self.lo) / (self.hi - self.lo)


def h0_axis(ax, y, ticks, label="H₀  (km/s per Mpc)", size=26, label_dy=78, color="muted", grid_to=None):
    out = [f'<line x1="{ax.x0}" y1="{y}" x2="{ax.x1}" y2="{y}" stroke="{COL[color]}" stroke-width="3"/>']
    for t in ticks:
        X = ax.x(t)
        if grid_to is not None:
            out.append(f'<line x1="{X:.1f}" y1="{grid_to}" x2="{X:.1f}" y2="{y}" stroke="var(--rule)" stroke-width="1.5"/>')
        out.append(f'<line x1="{X:.1f}" y1="{y}" x2="{X:.1f}" y2="{y + 12}" stroke="{COL[color]}" stroke-width="3"/>')
        out.append(f'<text x="{X:.1f}" y="{y + 12 + size + 4}" fill="{COL[color]}" font-size="{size}" text-anchor="middle">{t}</text>')
    if label:
        out.append(f'<text x="{(ax.x0 + ax.x1) / 2:.1f}" y="{y + label_dy}" fill="{COL[color]}" font-size="{size}" text-anchor="middle">{esc(label)}</text>')
    return "\n".join(out)


def errbar(ax, y, v, em, ep, color, r=11, w=5, cap=12, clip=True):
    """Point with asymmetric error bar; arrows mark bars that leave the axis."""
    lo, hi = v - em, v + ep
    out = []
    if em == 0 and ep == 0:
        return f'<circle cx="{ax.x(v):.1f}" cy="{y}" r="{r}" fill="{COL[color]}"/>'
    xl, xr = ax.x(max(lo, ax.lo)), ax.x(min(hi, ax.hi))
    out.append(f'<line x1="{xl:.1f}" y1="{y}" x2="{xr:.1f}" y2="{y}" stroke="{COL[color]}" stroke-width="{w}" stroke-linecap="round"/>')
    for val, xx, d in [(lo, xl, -1), (hi, xr, 1)]:
        if (d < 0 and lo < ax.lo) or (d > 0 and hi > ax.hi):
            out.append(f'<path d="M{xx + d * 14:.1f} {y} L{xx:.1f} {y - 9} L{xx:.1f} {y + 9} Z" fill="{COL[color]}"/>')
        else:
            out.append(f'<line x1="{xx:.1f}" y1="{y - cap / 2}" x2="{xx:.1f}" y2="{y + cap / 2}" stroke="{COL[color]}" stroke-width="{w - 1}"/>')
    out.append(f'<circle cx="{ax.x(v):.1f}" cy="{y}" r="{r}" fill="{COL[color]}"/>')
    return "\n".join(out)


def fmt_val(v, em, ep, dec=2):
    if abs(em - ep) < 1e-9:
        return f"{v:.{dec}f} ± {em:.{dec}f}"
    return f"{v:.{dec}f}  +{ep:.{dec}f} / −{em:.{dec}f}"


def band(ax, v, e, y0, y1, color, opacity=0.16, label=None, label_y=None, anchor="middle", size=26, cls=""):
    X0, X1 = ax.x(v - e), ax.x(v + e)
    out = [f'<g class="{cls}">',
           f'<rect x="{X0:.1f}" y="{y0}" width="{X1 - X0:.1f}" height="{y1 - y0}" fill="{COL[color]}" opacity="{opacity}"/>']
    if label:
        ly = label_y if label_y is not None else y0 - 14
        out.append(f'<text x="{(X0 + X1) / 2:.1f}" y="{ly}" fill="{COL[color]}" font-size="{size}" text-anchor="{anchor}">{esc(label)}</text>')
    out.append('</g>')
    return "\n".join(out)


def whisker(rows, ax, top, dy, label_x, size=28, val_size=26, dec=2):
    """rows: dicts with label, v, em, ep, color, step (optional), sub (optional small grey text), bold."""
    out = []
    for k, r in enumerate(rows):
        y = top + k * dy
        attrs = []
        if r.get("step") is not None:
            attrs.append(f'data-step="{r["step"]}"')
        if r.get("dim") is not None:
            attrs.append(f'data-dim-at="{r["dim"]}"')
        out.append(f'<g {" ".join(attrs)}>')
        weight = ' font-weight="600"' if r.get("bold") else ""
        lab_col = COL.get(r.get("label_color", "ink"))
        out.append(f'<text x="{label_x}" y="{y + 10}" fill="{lab_col}" font-size="{size}" text-anchor="end"{weight}>{esc(r["label"])}</text>')
        out.append(errbar(ax, y, r["v"], r["em"], r["ep"], r["color"], r=12 if r.get("bold") else 10))
        xr = ax.x(min(r["v"] + r["ep"], ax.hi))
        val = r.get("val_text") or (f"{r['v']:.1f}" if r["em"] == 0 and r["ep"] == 0 else fmt_val(r["v"], r["em"], r["ep"], r.get("dec", dec)))
        tx = xr + 22 if r["v"] + r["ep"] <= ax.hi else xr + 26
        out.append(f'<text x="{tx:.1f}" y="{y + 9}" fill="{COL[r["color"]]}" font-size="{val_size}"{weight}>{val}</text>')
        if r.get("sub"):
            out.append(f'<text x="{label_x}" y="{y + 40}" fill="var(--muted)" font-size="24" text-anchor="end">{esc(r["sub"])}</text>')
        out.append('</g>')
    return "\n".join(out)


def fill(template_path, out_path, parts):
    s = open(template_path).read()
    for k, v in parts.items():
        tag = f"<!--SVG:{k}-->"
        assert tag in s, f"missing placeholder {tag}"
        s = s.replace(tag, v)
    assert "<!--SVG:" not in s, "unfilled placeholder"
    open(out_path, "w").write(s)
