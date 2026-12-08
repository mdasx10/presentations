"""Build Day 4 (explanation 2: new physics?): fills placeholders in day4/src/index.src.html."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import Axis, COL, band, errbar, esc, fill, h0_axis  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "day4")


def neff():
    ax = Axis(1220, 1800, 2.5, 4.2)
    y = 640
    o = ['<g data-step="2">']
    o.append(f'<text x="1220" y="300" font-size="32" fill="var(--ink)">extra light particles?</text>')
    o.append(f'<text x="1220" y="342" font-size="26" fill="var(--muted)">number of neutrino-like species, N<tspan font-size="26" dy="6">eff</tspan></text>')
    o.append(f'<line x1="{ax.x0}" y1="{y}" x2="{ax.x1}" y2="{y}" stroke="var(--muted)" stroke-width="3"/>')
    for v in [2.5, 3.0, 3.5, 4.0]:
        o.append(f'<line x1="{ax.x(v):.1f}" y1="{y}" x2="{ax.x(v):.1f}" y2="{y + 12}" stroke="var(--muted)" stroke-width="3"/>'
                 f'<text x="{ax.x(v):.1f}" y="{y + 44}" font-size="26" fill="var(--muted)" text-anchor="middle">{v}</text>')
    o.append(f'<line x1="{ax.x(3.044):.1f}" y1="{y - 150}" x2="{ax.x(3.044):.1f}" y2="{y}" stroke="var(--ink)" stroke-width="4"/>'
             f'<text x="{ax.x(3.044):.1f}" y="{y - 164}" font-size="28" fill="var(--ink)" text-anchor="middle">standard 3.044</text>')
    o.append(errbar(ax, y - 70, 2.86, 0.13, 0.13, "rose", r=12))
    o.append(f'<text x="{ax.x(2.86):.1f}" y="{y - 100}" font-size="28" fill="var(--rose)" text-anchor="end" dx="-14">ACT 2.86 ± 0.13</text>')
    o.append(f'<line x1="{ax.x(3.95):.1f}" y1="{y - 150}" x2="{ax.x(3.95):.1f}" y2="{y}" stroke="var(--warm)" stroke-width="4" stroke-dasharray="12 8"/>'
             f'<text x="{ax.x(3.95):.1f}" y="{y - 200}" font-size="28" fill="var(--warm)" text-anchor="middle">needed for</text>'
             f'<text x="{ax.x(3.95):.1f}" y="{y - 164}" font-size="28" fill="var(--warm)" text-anchor="middle">a full fix ≈ 3.95</text>')
    o.append('</g>')
    return "\n".join(o)


def room():
    X0, Y = 200, 330
    scale = 150  # px per percent
    o = [f'<text x="{X0}" y="{Y - 40}" font-size="32" fill="var(--ink)">change in supernova distances a late fix must produce</text>',
         f'<rect x="{X0}" y="{Y}" width="{9 * scale}" height="70" rx="6" fill="var(--warm)" opacity="0.9"/>',
         f'<text x="{X0 + 9 * scale + 20}" y="{Y + 48}" font-size="40" fill="var(--warm)">≈ 9%</text>',
         f'<text x="{X0}" y="{Y + 112}" font-size="26" fill="var(--muted)">0.18 mag: the whole 67 → 73 gap</text>']
    Y2 = Y + 250
    o.append(f'<g data-step="1"><text x="{X0}" y="{Y2 - 40}" font-size="32" fill="var(--ink)">room left once both ladders and BAO agree on the supernova curve</text>'
             f'<rect x="{X0}" y="{Y2}" width="{0.6 * scale}" height="70" rx="6" fill="var(--green)"/>'
             f'<text x="{X0 + 0.6 * scale + 20}" y="{Y2 + 48}" font-size="40" fill="var(--green)">≈ 0.6%</text>'
             f'<text x="{X0}" y="{Y2 + 112}" font-size="26" fill="var(--muted)">CW26 eq. 3.6: (73/67) × 10^(−0.2/5) − 1</text></g>')
    o.append('<g data-step="2"><text x="200" y="880" font-size="34" fill="var(--ink)">Escape routes: change the supernovae themselves (e.g. Newton\'s G shifting within ≈ 20–50 Mpc),</text>'
             '<text x="200" y="926" font-size="34" fill="var(--ink)">or physics that is not the same everywhere. Clever, testable, contrived.</text></g>')
    o.append('<g data-step="3"><text x="200" y="1000" font-size="32" fill="var(--muted)">DESI\'s evolving dark energy? It keeps H₀ at or below Planck. A separate puzzle.</text></g>')
    return "\n".join(o)


def score():
    ax = Axis(260, 1660, 64, 76)
    y_pt, y_ax = 360, 470
    o = ['<text x="260" y="140" font-size="32" fill="var(--muted)">H₀ World Cup 2026: 14 proposed fixes</text>']
    o.append(h0_axis(ax, y_ax, range(64, 77, 2), size=26, label_dy=80))
    o.append(errbar(ax, y_pt, 67.19, 0.38, 0.38, "rose", r=15, w=6, cap=22) +
             f'<text x="{ax.x(67.19):.0f}" y="{y_pt - 40}" font-size="34" fill="var(--rose)" text-anchor="middle">ΛCDM 67.2</text>')
    o.append(errbar(ax, y_pt, 73.50, 0.81, 0.81, "cool", r=15, w=6, cap=22) +
             f'<text x="{ax.x(73.50):.0f}" y="{y_pt - 40}" font-size="34" fill="var(--cool)" text-anchor="middle">local 73.5</text>')
    ya = y_pt + 0
    o.append(f'<g data-step="1"><path d="M{ax.x(67.6):.1f} {ya - 70} C {ax.x(68.5):.1f} {ya - 150}, {ax.x(69.3):.1f} {ya - 150}, {ax.x(70.0):.1f} {ya - 80}" '
             f'fill="none" stroke="var(--warm)" stroke-width="5"/>'
             f'<path d="M{ax.x(70.0) - 6:.1f} {ya - 100} L{ax.x(70.0) + 4:.1f} {ya - 74} L{ax.x(70.0) + 18:.1f} {ya - 98}" fill="none" stroke="var(--warm)" stroke-width="5"/>'
             f'<circle cx="{ax.x(70.0):.1f}" cy="{y_pt}" r="15" fill="var(--warm)"/>'
             f'<text x="{ax.x(68.8):.0f}" y="{ya - 168}" font-size="32" fill="var(--warm)" text-anchor="middle">best: ≈ 70</text></g>')
    rows = [(1, "early dark energy, early modified gravity", "≈ 70 (2.5–3.6σ short)", "warm"),
            (2, "heavier electron", "in between", "ink"),
            (2, "extra radiation, late-time only", "no better than ΛCDM", "muted")]
    for k, (st, a, b, c) in enumerate(rows):
        y = 680 + 70 * k
        o.append(f'<g data-step="{st}"><text x="260" y="{y}" font-size="34" fill="var(--ink)">{esc(a)}</text>'
                 f'<text x="1660" y="{y}" font-size="34" fill="{COL[c]}" text-anchor="end">{esc(b)}</text></g>')
    return "\n".join(o)


def deciders():
    X0, X1 = 640, 1700
    lo, hi = math.log10(0.3), math.log10(20)
    px = lambda p: X0 + (X1 - X0) * (math.log10(p) - lo) / (hi - lo)
    rows = [("CMB: Planck + ACT + SPT", 0.57, "rose"), ("H0DN local network", 1.10, "cool"), ("SH0ES 2022", 1.42, "cool"),
            ("lensing time delays (TDCOSMO)", 3.3, "ink"), ("water megamasers", 4.1, "ink"), ("gravitational-wave siren", 14.0, "ink")]
    o = ['<text x="640" y="230" font-size="28" fill="var(--muted)">today\'s uncertainty on H₀ (percent, log scale)</text>']
    top, dy = 330, 84
    yb = top + len(rows) * dy - 30
    # threshold line first, so the value labels (with a ground-coloured halo) sit on top of it
    o.append(f'<g data-step="1"><line x1="{px(1.7):.1f}" y1="{top - 50}" x2="{px(1.7):.1f}" y2="{yb}" stroke="var(--warm)" stroke-width="4" stroke-dasharray="12 8"/>'
             f'<text x="{px(1.7) + 12:.1f}" y="{top - 40}" font-size="28" fill="var(--warm)">1.7%: decisive on its own</text></g>')
    for k, (n, p, c) in enumerate(rows):
        y = top + k * dy
        o.append(f'<text x="{X0 - 30}" y="{y + 12}" font-size="30" fill="var(--ink)" text-anchor="end">{esc(n)}</text>'
                 f'<rect x="{X0}" y="{y - 20}" width="{px(p) - X0:.1f}" height="40" rx="5" fill="{COL[c]}" opacity="0.85"/>'
                 f'<text x="{px(p) + 14:.1f}" y="{y + 11}" font-size="28" fill="{COL[c]}" stroke="#111" stroke-width="8" paint-order="stroke">{p:g}%</text>')
    o.append(f'<line x1="{X0}" y1="{yb}" x2="{X1}" y2="{yb}" stroke="var(--muted)" stroke-width="3"/>')
    for p in [0.5, 1, 2, 5, 10, 20]:
        o.append(f'<line x1="{px(p):.1f}" y1="{yb}" x2="{px(p):.1f}" y2="{yb + 12}" stroke="var(--muted)" stroke-width="3"/>'
                 f'<text x="{px(p):.1f}" y="{yb + 44}" font-size="26" fill="var(--muted)" text-anchor="middle">{p:g}%</text>')
    return "\n".join(o)


def close():
    ax = Axis(260, 1660, 64, 76)
    y_pt, y_ax = 500, 620
    o = [h0_axis(ax, y_ax, range(64, 77, 2), size=28, label_dy=84)]
    for v, e, c, lab, sub in [(67.19, 0.38, "rose", "67.2", "CMB + ΛCDM"), (70.39, 1.9, "violet", "70.4", "red giants"),
                              (73.50, 0.81, "cool", "73.5", "distance ladder")]:
        o.append(errbar(ax, y_pt, v, e, e, c, r=15, w=6, cap=22))
        o.append(f'<text x="{ax.x(v):.0f}" y="{y_pt - 84}" font-size="54" fill="{COL[c]}" text-anchor="middle">{lab}</text>'
                 f'<text x="{ax.x(v):.0f}" y="{y_pt - 40}" font-size="28" fill="var(--muted)" text-anchor="middle">{sub}</text>')
    o.append(f'<path d="M{ax.x(67.4):.1f} {y_pt + 30} Q {ax.x(68.7):.1f} {y_pt + 70}, {ax.x(69.9):.1f} {y_pt + 32}" fill="none" stroke="var(--warm)" stroke-width="4"/>'
             f'<text x="{ax.x(68.7):.1f}" y="{y_pt + 82}" font-size="28" fill="var(--warm)" text-anchor="middle" dy="18">best new physics ≈ 70</text>')
    return "\n".join(o)


if __name__ == "__main__":
    fill(os.path.join(ROOT, "src", "index.src.html"), os.path.join(ROOT, "index.html"), {
        "score": score(), "deciders": deciders(), "close": close(),
    })
    print("built day4/index.html")
