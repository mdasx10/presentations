"""Build Day 2 (universe model, H0 ~ 67): fills placeholders in day2/src/index.src.html."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import Axis, COL, band, errbar, esc, fill, h0_axis, whisker  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "day2")
WORK = "/home/claude/work"
THETA = json.load(open(os.path.join(os.path.dirname(__file__), "data", "theta_grid.json")))
XI = json.load(open(os.path.join(os.path.dirname(__file__), "data", "xi.json")))


def early():
    ax = Axis(760, 1640, 64, 78)
    top, dy = 170, 76
    rows = [
        dict(label="Planck 2018 (temperature + polarization)", v=67.27, em=0.60, ep=0.60, color="rose"),
        dict(label="Planck 2018 + CMB lensing", v=67.36, em=0.54, ep=0.54, color="rose"),
        dict(label="ACT DR6 + Planck (Chile)", v=67.62, em=0.50, ep=0.50, color="rose", step=1),
        dict(label="SPT-3G alone (South Pole, no Planck)", v=66.66, em=0.60, ep=0.60, color="rose", step=1),
        dict(label="Planck + ACT + SPT combined", v=67.19, em=0.38, ep=0.38, color="rose", step=2, bold=True),
        dict(label="DESI BAO + BBN (no CMB at all)", v=68.51, em=0.58, ep=0.58, color="green", step=3),
        dict(label="DESI Lyman-α + BBN (no CMB, Jul 2026)", v=66.5, em=1.3, ep=1.3, color="green", step=3, dec=1),
    ]
    y_end = top + dy * (len(rows) - 1) + 50
    o = [band(ax, 73.50, 0.81, top - 50, y_end, "cool", 0.16, "local measurement (Day 1)", top - 66, size=26)]
    o.append(whisker(rows, ax, top, dy, ax.x0 - 40))
    o.append(h0_axis(ax, y_end + 10, range(64, 79, 2), size=26, label_dy=80))
    return "\n".join(o)


def bao():
    r = np.array(XI["r"]); y = np.array(XI["r2xi"])
    X0, X1, Y0, Y1 = 180, 980, 760, 240
    px = lambda v: X0 + (X1 - X0) * (v - 40) / 160
    lo, hi = -15, 85
    py = lambda v: Y0 - (Y0 - Y1) * (v - lo) / (hi - lo)
    pts = " ".join(f"{px(a):.1f},{py(b):.1f}" for a, b in zip(r, y))
    o = [f'<line x1="{X0}" y1="{py(0):.1f}" x2="{X1}" y2="{py(0):.1f}" stroke="var(--rule)" stroke-width="2"/>']
    o.append(f'<polyline points="{pts}" fill="none" stroke="var(--ink)" stroke-width="5"/>')
    o.append(f'<line x1="{X0}" y1="{Y0}" x2="{X1}" y2="{Y0}" stroke="var(--muted)" stroke-width="3"/>')
    o.append(f'<line x1="{X0}" y1="{Y0}" x2="{X0}" y2="{Y1 - 20}" stroke="var(--muted)" stroke-width="3"/>')
    for v in [50, 100, 150, 200]:
        o.append(f'<line x1="{px(v):.1f}" y1="{Y0}" x2="{px(v):.1f}" y2="{Y0 + 12}" stroke="var(--muted)" stroke-width="3"/>'
                 f'<text x="{px(v):.1f}" y="{Y0 + 44}" font-size="26" fill="var(--muted)" text-anchor="middle">{v}</text>')
    o.append(f'<text x="{(X0 + X1) / 2}" y="{Y0 + 90}" font-size="26" fill="var(--muted)" text-anchor="middle">separation between two galaxies (Mpc)</text>')
    o.append(f'<text x="{X0}" y="{Y1 - 46}" font-size="26" fill="var(--muted)">extra pairs above random, r² ξ(r)</text>')
    ypk = float(np.interp(151, r, y))
    o.append(f'<g data-step="1"><line x1="{px(147):.1f}" y1="{py(ypk) - 30:.1f}" x2="{px(147):.1f}" y2="{Y0}" stroke="var(--rose)" stroke-width="3" stroke-dasharray="10 8"/>'
             f'<text x="{px(147):.1f}" y="{py(ypk) - 48:.1f}" font-size="34" fill="var(--rose)" text-anchor="middle">r<tspan font-size="24" dy="8">d</tspan><tspan dy="-8"> ≈ 147 Mpc</tspan></text></g>')
    return "\n".join(o)


def gauss_path(ax, mu, s, ybase, height, n=240):
    xs = np.linspace(ax.lo, ax.hi, n)
    g = np.exp(-0.5 * ((xs - mu) / s) ** 2)
    pts = [f"{ax.x(x):.1f},{ybase - height * v:.1f}" for x, v in zip(xs, g)]
    return "M" + " L".join(pts)


def sigma():
    ax = Axis(160, 1180, 64, 76)
    yb = 600
    o = []
    for mu, s, c in [(67.19, 0.38, "rose"), (73.50, 0.81, "cool")]:
        h = 420 * 0.38 / s
        d = gauss_path(ax, mu, s, yb, h)
        o.append(f'<path d="{d} L{ax.x(ax.hi):.1f},{yb} L{ax.x(ax.lo):.1f},{yb} Z" fill="{COL[c]}" opacity="0.18"/>')
        o.append(f'<path d="{d}" fill="none" stroke="{COL[c]}" stroke-width="5"/>')
    o.append(f'<text x="{ax.x(67.19) - 30:.0f}" y="{yb - 440}" font-size="32" fill="var(--rose)" text-anchor="end">early: 67.19 ± 0.38</text>')
    o.append(f'<text x="{ax.x(73.50) + 70:.0f}" y="{yb - 230}" font-size="32" fill="var(--cool)">local: 73.50 ± 0.81</text>')
    o.append(h0_axis(ax, yb, range(64, 77, 2), size=26, label_dy=80))
    ya = yb + 140
    o.append(f'<g data-step="1"><line x1="{ax.x(67.19):.1f}" y1="{yb - 6}" x2="{ax.x(67.19):.1f}" y2="{ya + 12}" stroke="var(--warm)" stroke-width="2" stroke-dasharray="6 6"/>'
             f'<line x1="{ax.x(73.50):.1f}" y1="{yb - 6}" x2="{ax.x(73.50):.1f}" y2="{ya + 12}" stroke="var(--warm)" stroke-width="2" stroke-dasharray="6 6"/>'
             f'<path d="M{ax.x(67.19) + 16:.1f} {ya - 10} L{ax.x(67.19):.1f} {ya} L{ax.x(67.19) + 16:.1f} {ya + 10} M{ax.x(67.19):.1f} {ya} H{ax.x(73.50):.1f} M{ax.x(73.50) - 16:.1f} {ya - 10} L{ax.x(73.50):.1f} {ya} L{ax.x(73.50) - 16:.1f} {ya + 10}" fill="none" stroke="var(--warm)" stroke-width="4"/>'
             f'<text x="{(ax.x(67.19) + ax.x(73.50)) / 2:.1f}" y="{ya + 52}" font-size="36" fill="var(--warm)" text-anchor="middle">Δ = 6.31</text></g>')
    rows = [("SH0ES 2020 vs Planck", "4.1σ"), ("SH0ES 2022 vs Planck", "4.8σ"), ("H0DN vs Planck+ACT+SPT", "7.1σ"),
            ("CCHP (Freedman) vs Planck", "1.5σ")]
    g = ['<g data-step="3">', '']
    for k, (a, b) in enumerate(rows):
        y = 500 + 62 * k
        col = "var(--violet)" if "CCHP" in a else "var(--ink)"
        g.append(f'<text x="1250" y="{y}" font-size="30" fill="{col}">{a}</text><text x="1840" y="{y}" font-size="30" fill="{col}" text-anchor="end">{b}</text>')
    g.append('</g>')
    o.append("".join(g))
    return "\n".join(o)


def age():
    G = np.array(THETA)
    X0, X1, Y0, Y1 = 200, 1180, 800, 220
    px = lambda h: X0 + (X1 - X0) * (h - 55) / 30
    py = lambda a: Y0 - (Y0 - Y1) * (a - 12.0) / 3.5
    hh = np.linspace(55, 85, 121)
    aa = np.interp(hh, G[:, 0], G[:, 2])
    pts = " ".join(f"{px(h):.1f},{py(a):.1f}" for h, a in zip(hh, aa))
    o = []
    for a in [12, 13, 14, 15]:
        o.append(f'<line x1="{X0}" y1="{py(a):.1f}" x2="{X1}" y2="{py(a):.1f}" stroke="var(--rule)" stroke-width="1.5"/>'
                 f'<text x="{X0 - 18}" y="{py(a) + 9:.1f}" font-size="26" fill="var(--muted)" text-anchor="end">{a}</text>')
    o.append(f'<line x1="{X0}" y1="{Y0}" x2="{X1}" y2="{Y0}" stroke="var(--muted)" stroke-width="3"/>')
    for h in [55, 60, 65, 70, 75, 80, 85]:
        o.append(f'<text x="{px(h):.1f}" y="{Y0 + 44}" font-size="26" fill="var(--muted)" text-anchor="middle">{h}</text>')
    o.append(f'<text x="{(X0 + X1) / 2}" y="{Y0 + 92}" font-size="26" fill="var(--muted)" text-anchor="middle">H₀ (km/s per Mpc)</text>')
    o.append(f'<text x="{X0}" y="{Y1 - 34}" font-size="26" fill="var(--muted)">age (billion years)</text>')
    o.append(f'<polyline points="{pts}" fill="none" stroke="var(--ink)" stroke-width="5"/>')
    a67 = float(np.interp(67.36, G[:, 0], G[:, 2])); a73 = float(np.interp(73.0, G[:, 0], G[:, 2]))
    o.append(f'<circle cx="{px(67.36):.1f}" cy="{py(a67):.1f}" r="14" fill="var(--rose)"/>'
             f'<text x="{px(67.36) + 24:.1f}" y="{py(a67) - 22:.1f}" font-size="34" fill="var(--rose)">67.4 → {a67:.1f} billion yr</text>')
    o.append(f'<g data-step="1"><circle cx="{px(73):.1f}" cy="{py(a73):.1f}" r="14" fill="var(--cool)"/>'
             f'<text x="{px(73) + 24:.1f}" y="{py(a73) - 22:.1f}" font-size="34" fill="var(--cool)">73 → {a73:.1f} billion yr</text></g>')
    o.append(f'<g data-step="2"><line x1="{X0}" y1="{py(13.0):.1f}" x2="{X1}" y2="{py(13.0):.1f}" stroke="var(--warm)" stroke-width="4" stroke-dasharray="14 10"/>'
             f'<text x="{X1 + 20}" y="{py(13.0) + 10:.1f}" font-size="32" fill="var(--warm)">oldest stars ≈ 13</text></g>')
    return "\n".join(o)


def close():
    ax = Axis(260, 1660, 62, 78)
    y_pt, y_ax = 470, 600
    o = [h0_axis(ax, y_ax, range(62, 79, 2), size=28, label_dy=96)]
    o.append(errbar(ax, y_pt, 67.19, 0.38, 0.38, "rose", r=17, w=7, cap=26))
    o.append(f'<text x="{ax.x(67.19):.0f}" y="{y_pt - 50}" fill="var(--rose)" font-size="46" text-anchor="middle">67.19 ± 0.38</text>')
    o.append(errbar(ax, y_pt, 73.50, 0.81, 0.81, "cool", r=17, w=7, cap=26))
    o.append(f'<text x="{ax.x(73.50):.0f}" y="{y_pt - 50}" fill="var(--cool)" font-size="46" text-anchor="middle">73.50 ± 0.81</text>')
    xa, xb, yb = ax.x(67.19), ax.x(73.50), 310
    o.append(f'<path d="M{xa:.0f} {yb + 22} V{yb} H{xb:.0f} V{yb + 22}" fill="none" stroke="var(--warm)" stroke-width="4"/>'
             f'<text x="{(xa + xb) / 2:.0f}" y="{yb - 22}" fill="var(--warm)" font-size="44" text-anchor="middle">7.1σ</text>')
    o.append(f'<text x="{xa + 40:.0f}" y="770" fill="var(--rose)" font-size="34" text-anchor="end">CMB angle + ΛCDM</text>'
             )
    o.append(f'<text x="{xb - 40:.0f}" y="770" fill="var(--cool)" font-size="34">distance ladder</text>'
             )
    o.append('<g data-step="1"><text x="960" y="950" font-size="40" fill="var(--ink)" text-anchor="middle">measurement error?   ·   new physics?</text></g>')
    return "\n".join(o)


if __name__ == "__main__":
    grid = json.dumps(THETA)
    fill(os.path.join(ROOT, "src", "index.src.html"), os.path.join(ROOT, "index.html"), {
        "bao": bao(), "sigma": sigma(), "age": age(), "close": close(), "thetagrid": grid,
    })
    print("built day2/index.html")
