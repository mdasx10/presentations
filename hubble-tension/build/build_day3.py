"""Build Day 3 (explanation 1: measurement error?): fills placeholders in day3/src/index.src.html."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import Axis, COL, band, errbar, esc, fill, h0_axis, whisker  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "day3")

import re


def shift_steps(svg, k=1):
    """Show a whole group one advance later: wrap it in data-step=k and push inner steps by k."""
    svg = re.sub(r'data-step="(\d+)"', lambda m: f'data-step="{int(m.group(1)) + k}"', svg)
    return f'<g data-step="{k}">' + svg + '</g>'

HUBBLE1929 = [(0.03, 45), (0.03, -20), (0.21, 55), (0.26, 10), (0.27, -55), (0.27, -110), (0.45, 385), (0.50, 450),
              (0.50, 410), (0.63, 330), (0.80, 360), (0.90, 580), (0.90, 420), (0.90, 230), (0.90, 120), (1.00, 820),
              (1.10, 710), (1.10, 560), (1.40, 600), (1.70, 1060), (2.00, 1120), (2.00, 890), (2.00, 845), (2.00, 540)]


def hubble1929():
    """Hubble's 1929 velocity-distance diagram, points digitized from Freedman & Madore 2010 Fig. 1."""
    X0, X1, Y0, Y1 = 420, 1500, 880, 170
    px = lambda d: X0 + (X1 - X0) * d / 2.2
    py = lambda v: Y0 - (Y0 - Y1) * (v + 300) / 1500
    o = ['<g data-exit="1">']
    for v in [0, 500, 1000]:
        o.append(f'<line x1="{X0}" y1="{py(v):.1f}" x2="{X1}" y2="{py(v):.1f}" stroke="var(--rule)" stroke-width="1.5"/>'
                 f'<text x="{X0 - 16}" y="{py(v) + 9:.1f}" font-size="26" fill="var(--muted)" text-anchor="end">{v:,}</text>')
    o.append(f'<line x1="{X0}" y1="{Y0}" x2="{X1}" y2="{Y0}" stroke="var(--muted)" stroke-width="3"/>')
    for d in [0, 0.5, 1.0, 1.5, 2.0]:
        o.append(f'<line x1="{px(d):.1f}" y1="{Y0}" x2="{px(d):.1f}" y2="{Y0 + 12}" stroke="var(--muted)" stroke-width="3"/>'
                 f'<text x="{px(d):.1f}" y="{Y0 + 46}" font-size="26" fill="var(--muted)" text-anchor="middle">{d:g}</text>')
    o.append(f'<text x="{(X0 + X1) / 2:.0f}" y="{Y0 + 96}" font-size="26" fill="var(--muted)" text-anchor="middle">distance (Mpc), as Hubble estimated it</text>')
    o.append(f'<text x="{X0}" y="{Y1 - 30}" font-size="26" fill="var(--muted)">velocity (km/s)</text>')
    o.append(f'<line x1="{px(0):.1f}" y1="{py(0):.1f}" x2="{px(2.15):.1f}" y2="{py(500 * 2.15):.1f}" stroke="var(--warm)" stroke-width="4"/>'
             f'<text x="{px(2.15) + 18:.1f}" y="{py(1075) + 10:.1f}" font-size="32" fill="var(--warm)">≈ 500 km/s per Mpc</text>')
    for d, v in HUBBLE1929:
        o.append(f'<circle cx="{px(d):.1f}" cy="{py(v):.1f}" r="11" fill="var(--ink)"/>')
    o.append(f'<circle cx="{px(1.4):.1f}" cy="{py(600):.1f}" r="11" fill="var(--cool)"/>'
             f'<text x="{px(1.4) + 24:.1f}" y="{py(600) + 2:.1f}" font-size="28" fill="var(--cool)">NGC 4258</text>'
             f'<text x="{px(1.4) + 24:.1f}" y="{py(600) + 34:.1f}" font-size="24" fill="var(--muted)">today: 7.6 Mpc</text>')
    o.append('</g>')
    return "\n".join(o)


def history():
    X0, X1, Y0, Y1 = 210, 1180, 860, 170
    px = lambda yr: X0 + (X1 - X0) * (yr - 1920) / 110
    LO, HI = math.log10(35), math.log10(700)
    py = lambda h: Y0 - (Y0 - Y1) * (math.log10(h) - LO) / (HI - LO)
    o = []
    for h in [50, 100, 200, 500]:
        o.append(f'<line x1="{X0}" y1="{py(h):.1f}" x2="{X1}" y2="{py(h):.1f}" stroke="var(--rule)" stroke-width="1.5"/>'
                 f'<text x="{X0 - 16}" y="{py(h) + 9:.1f}" font-size="26" fill="var(--muted)" text-anchor="end">{h}</text>')
    o.append(f'<line x1="{X0}" y1="{Y0}" x2="{X1}" y2="{Y0}" stroke="var(--muted)" stroke-width="3"/>')
    for yr in range(1920, 2031, 20):
        o.append(f'<text x="{px(yr):.1f}" y="{Y0 + 42}" font-size="26" fill="var(--muted)" text-anchor="middle">{yr}</text>')
    o.append(f'<text x="{X0}" y="{Y1 - 40}" font-size="26" fill="var(--muted)">H₀ estimate (km/s per Mpc, log scale)</text>')
    # 1929
    o.append(f'<circle cx="{px(1929):.1f}" cy="{py(500):.1f}" r="13" fill="var(--ink)"/>'
             f'<text x="{px(1929) + 26:.1f}" y="{py(500) + 4:.1f}" font-size="32" fill="var(--ink)">Hubble 1929: ≈ 500</text>'
             )
    # 50 vs 100
    o.append(f'<g data-step="1"><line x1="{px(1974):.1f}" y1="{py(52):.1f}" x2="{px(1995):.1f}" y2="{py(52):.1f}" stroke="var(--ink)" stroke-width="9" stroke-linecap="round"/>'
             f'<line x1="{px(1974):.1f}" y1="{py(100):.1f}" x2="{px(1995):.1f}" y2="{py(100):.1f}" stroke="var(--ink)" stroke-width="9" stroke-linecap="round"/>'
             f'<text x="{px(1984.5):.1f}" y="{py(52) + 44:.1f}" font-size="26" fill="var(--muted)" text-anchor="middle">Sandage ≈ 50</text>'
             f'<text x="{px(1984.5):.1f}" y="{py(100) - 20:.1f}" font-size="26" fill="var(--muted)" text-anchor="middle">de Vaucouleurs ≈ 100</text></g>')
    # Key Project
    o.append(f'<g data-step="2"><line x1="{px(2001):.1f}" y1="{py(64):.1f}" x2="{px(2001):.1f}" y2="{py(80):.1f}" stroke="var(--green)" stroke-width="5"/>'
             f'<circle cx="{px(2001):.1f}" cy="{py(72):.1f}" r="12" fill="var(--green)"/>'
             f'<text x="{px(2001) - 20:.1f}" y="{py(80) - 22:.1f}" font-size="28" fill="var(--green)" text-anchor="middle">Key Project 72 ± 8</text></g>')
    # modern
    g = ['<g data-step="3">']
    for yr, v, c in [(2013, 67.3, "rose"), (2016, 73.24, "cool"), (2018, 67.4, "rose"), (2022, 73.04, "cool"),
                     (2026, 67.19, "rose"), (2026, 73.5, "cool")]:
        g.append(f'<circle cx="{px(yr):.1f}" cy="{py(v):.1f}" r="8" fill="{COL[c]}"/>')
    g.append(f'<rect x="{px(2010):.1f}" y="{py(80):.1f}" width="{px(2029) - px(2010):.1f}" height="{py(62) - py(80):.1f}" fill="none" stroke="var(--warm)" stroke-width="3"/>')
    # inset: linear zoom on 2012-2027, H0 64-76
    IX0, IX1, IY0, IY1 = 1340, 1800, 760, 250
    ix = lambda yr: IX0 + (IX1 - IX0) * (yr - 2011) / 17
    iy = lambda h: IY0 - (IY0 - IY1) * (h - 64) / 12
    g.append(f'<line x1="{px(2029):.1f}" y1="{py(80):.1f}" x2="{IX0}" y2="{IY1}" stroke="var(--warm)" stroke-width="2" stroke-dasharray="8 8"/>')
    g.append(f'<line x1="{px(2029):.1f}" y1="{py(62):.1f}" x2="{IX0}" y2="{IY0}" stroke="var(--warm)" stroke-width="2" stroke-dasharray="8 8"/>')
    g.append(f'<rect x="{IX0}" y="{IY1}" width="{IX1 - IX0}" height="{IY0 - IY1}" fill="#151515" stroke="var(--warm)" stroke-width="3"/>')
    for h in [66, 70, 74]:
        g.append(f'<line x1="{IX0}" y1="{iy(h):.1f}" x2="{IX1}" y2="{iy(h):.1f}" stroke="var(--rule)" stroke-width="1.5"/>'
                 f'<text x="{IX1 + 14}" y="{iy(h) + 9:.1f}" font-size="26" fill="var(--muted)">{h}</text>')
    for yr in [2013, 2019, 2025]:
        g.append(f'<text x="{ix(yr):.1f}" y="{IY0 + 38}" font-size="26" fill="var(--muted)" text-anchor="middle">{yr}</text>')
    for yr, v, e, c in [(2013, 67.3, 1.2, "rose"), (2016, 73.24, 1.74, "cool"), (2018, 67.4, 0.5, "rose"),
                        (2022, 73.04, 1.04, "cool"), (2026, 67.19, 0.38, "rose"), (2026.4, 73.5, 0.81, "cool")]:
        g.append(f'<line x1="{ix(yr):.1f}" y1="{iy(v - e):.1f}" x2="{ix(yr):.1f}" y2="{iy(v + e):.1f}" stroke="{COL[c]}" stroke-width="5"/>'
                 f'<circle cx="{ix(yr):.1f}" cy="{iy(v):.1f}" r="10" fill="{COL[c]}"/>')
    g.append(f'<text x="{IX0 + 16}" y="{iy(75.2):.1f}" font-size="28" fill="var(--cool)">ladder</text>'
             f'<text x="{IX0 + 16}" y="{iy(64.7):.1f}" font-size="28" fill="var(--rose)">CMB + ΛCDM</text>')
    g.append('</g>')
    o.append("".join(g))
    return "\n".join(o)


def knockout():
    ax = Axis(820, 1660, 64, 78)
    top, dy = 150, 92
    rows = [
        dict(label="CMB: Planck + ACT + SPT", v=67.19, em=0.38, ep=0.38, color="rose", bold=True),
        dict(label="local: H0DN", v=73.50, em=0.81, ep=0.81, color="cool", bold=True),
        dict(label="no Planck (SPT-3G)", v=66.66, em=0.60, ep=0.60, color="rose", step=1),
        dict(label="no CMB (DESI BAO + BBN)", v=68.51, em=0.58, ep=0.58, color="rose", step=2),
        dict(label="no supernovae (two rungs)", v=73.1, em=2.3, ep=2.6, color="cool", step=3, dec=1),
        dict(label="no Cepheids (red giants)", v=72.7, em=1.8, ep=1.8, color="cool", step=4,
             val_text="72.1–73.3 ± 1.8"),
        dict(label="no Cepheids, no SNe (masers)", v=73.9, em=3.0, ep=3.0, color="cool", step=4, dec=1),
    ]
    y_end = top + dy * (len(rows) - 1) + 50
    o = [band(ax, 67.19, 0.38, top - 40, y_end, "rose", 0.12), band(ax, 73.50, 0.81, top - 40, y_end, "cool", 0.10)]
    o.append(whisker(rows, ax, top, dy, ax.x0 - 40, size=30))
    o.append(h0_axis(ax, y_end + 10, range(64, 79, 2), size=26, label_dy=80))
    return "\n".join(o)


def crowd():
    X0, X1 = 260, 1660
    lo, hi = -0.25, 0.10
    px = lambda v: X0 + (X1 - X0) * (v - lo) / (hi - lo)
    y = 560
    o = [f'<line x1="{X0}" y1="{y}" x2="{X1}" y2="{y}" stroke="var(--muted)" stroke-width="3"/>']
    for v in [-0.25, -0.20, -0.15, -0.10, -0.05, 0.0, 0.05, 0.10]:
        o.append(f'<line x1="{px(v):.1f}" y1="{y}" x2="{px(v):.1f}" y2="{y + 12}" stroke="var(--muted)" stroke-width="3"/>'
                 f'<text x="{px(v):.1f}" y="{y + 46}" font-size="26" fill="var(--muted)" text-anchor="middle">{v:+.2f}</text>'.replace("+0.00", "0"))
    o.append(f'<text x="{(X0 + X1) / 2}" y="{y + 96}" font-size="28" fill="var(--muted)" text-anchor="middle">Hubble − JWST (mag)</text>')
    o.append(f'<line x1="{px(0):.1f}" y1="{y - 300}" x2="{px(0):.1f}" y2="{y}" stroke="var(--rule)" stroke-width="2"/>')
    o.append(f'<text x="{px(0):.1f}" y="{y - 314}" font-size="26" fill="var(--muted)" text-anchor="middle">no difference</text>')
    o.append(f'<line x1="{px(-0.18):.1f}" y1="{y - 300}" x2="{px(-0.18):.1f}" y2="{y}" stroke="var(--warm)" stroke-width="5" stroke-dasharray="16 10"/>'
             f'<text x="{px(-0.18):.1f}" y="{y - 314}" font-size="34" fill="var(--warm)" text-anchor="middle">needed: −0.18</text>')
    yy = y - 150
    o.append(f'<g data-step="1"><line x1="{px(-0.04):.1f}" y1="{yy}" x2="{px(0.02):.1f}" y2="{yy}" stroke="var(--green)" stroke-width="7"/>'
             f'<line x1="{px(-0.04):.1f}" y1="{yy - 13}" x2="{px(-0.04):.1f}" y2="{yy + 13}" stroke="var(--green)" stroke-width="6"/>'
             f'<line x1="{px(0.02):.1f}" y1="{yy - 13}" x2="{px(0.02):.1f}" y2="{yy + 13}" stroke="var(--green)" stroke-width="6"/>'
             f'<circle cx="{px(-0.01):.1f}" cy="{yy}" r="16" fill="var(--green)"/>'
             f'<text x="{px(0.035):.1f}" y="{yy + 12}" font-size="36" fill="var(--green)">JWST: −0.01 ± 0.03</text></g>')
    return "\n".join(o)


def dispute():
    ax = Axis(820, 1660, 64, 78)
    top, dy = 160, 94
    rows = [
        dict(label="CCHP 2021 (Hubble)", v=69.8, em=1.7, ep=1.7, color="violet", dec=1),
        dict(label="CCHP 2025 (JWST)", v=70.39, em=1.9, ep=1.9, color="violet", val_text="70.4 ± 1.9"),
        dict(label="SH0ES 2026, all 35 hosts", v=72.7, em=1.8, ep=1.8, color="cool", step=1, val_text="72.1–73.3 ± 1.8"),
        dict(label="CCHP\u2019s hosts only", v=70.2, em=0, ep=0, color="violet", step=2, sub=None),
        dict(label="SH0ES\u2019s hosts only", v=73.6, em=0, ep=0, color="cool", step=2),
        dict(label="the 11 CCHP left out", v=74.1, em=0, ep=0, color="cool", step=2),
    ]
    y_end = top + dy * (len(rows) - 1) + 50
    o = [band(ax, 67.19, 0.38, top - 50, y_end, "rose", 0.12, "CMB", top - 64),
         band(ax, 73.50, 0.81, top - 50, y_end, "cool", 0.10, "H0DN", top - 64)]
    o.append(f'<g data-step="2"><text x="{ax.x0 - 40}" y="{top + 3 * dy - 38}" font-size="26" fill="var(--muted)" text-anchor="end">same method, different galaxies</text></g>')
    o.append(whisker(rows, ax, top, dy, ax.x0 - 40, size=30))
    o.append(h0_axis(ax, y_end + 10, range(64, 79, 2), size=26, label_dy=80))
    return "\n".join(o)


def camps():
    ax = Axis(640, 1280, 66, 78)
    top, dy = 640, 80
    rows = [
        dict(label="", v=71.1, em=2.3, ep=2.4, color="ink", dec=1, step=2),
        dict(label="", v=73.9, em=3.0, ep=3.0, color="ink", dec=1, step=2),
        dict(label="", v=70.0, em=8.0, ep=12.0, color="ink", step=2, val_text="70 +12/−8"),
    ]
    names = ["lensing time delays", "water megamasers", "gravitational waves"]
    o = [band(ax, 73.50, 0.81, 150, 880, "cool", 0.16, "Riess / SH0ES  73.5", 138, size=30),
         band(ax, 70.39, 1.9, 150, 880, "violet", 0.12).replace('<g class="">', '<g data-step="1">')]
    o.append('<g data-step="1">' + f'<text x="{ax.x(70.39) - 40:.0f}" y="138" font-size="30" fill="var(--violet)" text-anchor="end">Freedman / CCHP  70.4</text>' + '</g>')
    o.append(f'<g data-step="2"><text x="{(ax.x0 + ax.x1) / 2:.0f}" y="{top - 70}" font-size="30" fill="var(--ink)" text-anchor="middle">independent checks</text></g>')
    for k, (r, n) in enumerate(zip(rows, names)):
        y = top + k * dy
        o.append(f'<g data-step="2">{errbar(ax, y, r["v"], r["em"], r["ep"], "ink", r=10)}'
                 f'<text x="{ax.x0 - 14}" y="{y + 9}" font-size="26" fill="var(--muted)" text-anchor="end">{n}</text></g>')
    o.append(h0_axis(ax, 890, range(66, 79, 2), size=26, label_dy=76))
    return "\n".join(o)


def verdict():
    ax = Axis(260, 1660, 64, 76)
    y_pt, y_ax = 300, 400
    o = [h0_axis(ax, y_ax, range(64, 77, 2), size=26, label_dy=80)]
    for v, e, c, lab in [(67.19, 0.38, "rose", "67.2"), (70.39, 1.9, "violet", "70.4"), (73.50, 0.81, "cool", "73.5")]:
        o.append(errbar(ax, y_pt, v, e, e, c, r=15, w=6, cap=22))
        o.append(f'<text x="{ax.x(v):.0f}" y="{y_pt - 40}" font-size="40" fill="{COL[c]}" text-anchor="middle">{lab}</text>')
    lines = [(1, "survives every knockout", "ink"),
             (2, "crowding, photometry, void, Planck: cleared", "green"),
             (3, "open: red giants, 70 or 73?", "warm"),
             (4, "→ Day 4: new physics?", "ink")]
    for k, (st, t, c) in enumerate(lines):
        o.append(f'<g data-step="{st}"><text x="260" y="{620 + 82 * k}" font-size="40" fill="{COL[c]}">{esc(t)}</text></g>')
    return "\n".join(o)


if __name__ == "__main__":
    fill(os.path.join(ROOT, "src", "index.src.html"), os.path.join(ROOT, "index.html"), {
        "history": hubble1929() + "\n" + shift_steps(history()), "knockout": knockout(), "crowd": crowd(), "dispute": dispute(), "camps": camps(),
        "verdict": verdict(),
    })
    print("built day3/index.html")
