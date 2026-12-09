"""Build Day 1 (local measurement, H0 ~ 73): fills SVG placeholders in day1/src/index.src.html."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from svgkit import Axis, COL, band, errbar, esc, fill, h0_axis, whisker  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "day1")


def numberline(step_labels=True, close=False):
    ax = Axis(260, 1660, 62, 78)
    y_pt, y_ax = 470, 600
    o = [h0_axis(ax, y_ax, range(62, 79, 2), size=28, label_dy=96)]
    rose_dim = ' data-dim-at="0"' if close else ""
    o.append(f'<g>{errbar(ax, y_pt, 67.4, 0.5, 0.5, "rose", r=17, w=7, cap=26)}'
             f'<text x="{ax.x(67.4):.0f}" y="{y_pt - 50}" fill="var(--rose)" font-size="46" text-anchor="middle">67.4 ± 0.5</text></g>')
    o.append(f'<g>{errbar(ax, y_pt, 73.0, 1.0, 1.0, "cool", r=17, w=7, cap=26)}'
             f'<text x="{ax.x(73.0):.0f}" y="{y_pt - 50}" fill="var(--cool)" font-size="46" text-anchor="middle">73.0 ± 1.0</text></g>')
    if not close:
        o.append(f'<g data-step="1"><text x="{ax.x(67.4) + 40:.0f}" y="770" fill="var(--rose)" font-size="34" text-anchor="end">predicted from the infant universe</text>'
                 f'<text x="{ax.x(73.0) - 40:.0f}" y="770" fill="var(--cool)" font-size="34" text-anchor="start">measured in today\'s universe</text>'
                 '</g>')
        xa, xb, yb = ax.x(67.4), ax.x(73.0), 300
        o.append(f'<g data-step="2"><path d="M{xa:.0f} {yb + 22} V{yb} H{xb:.0f} V{yb + 22}" fill="none" stroke="var(--warm)" stroke-width="4"/>'
                 f'<text x="{(xa + xb) / 2:.0f}" y="{yb - 22}" fill="var(--warm)" font-size="44" text-anchor="middle">9%</text></g>')
        items = [("Day 1", "the 73", "cool"), ("Day 2", "the 67", "rose"), ("Day 3", "a measurement error?", "ink"),
                 ("Day 4", "new physics?", "ink")]
        xs = [250, 640, 1030, 1500]
        g = ['<g data-step="3">']
        for (d, t, c), x in zip(items, xs):
            g.append(f'<text x="{x}" y="955" font-size="32" fill="var(--muted)">{d}  <tspan fill="{COL[c]}">{esc(t)}</tspan></text>')
        g.append('</g>')
        o.append("".join(g))
    else:
        o.append(f'<g><text x="{ax.x(73.0) - 40:.0f}" y="770" fill="var(--cool)" font-size="34">parallax → Cepheids → supernovae</text></g>')
        o.append(f'<g data-step="1"><text x="{ax.x(67.4) + 40:.0f}" y="770" fill="var(--rose)" font-size="34" text-anchor="end">tomorrow</text></g>')
    return "\n".join(o)


def spectrum():
    L0, L1, X0, X1 = 450, 700, 210, 1710
    x = lambda lam: X0 + (X1 - X0) * (lam - L0) / (L1 - L0)
    z = 0.0243
    lines = [("Hβ", 486.1), ("Mg", 517.5), ("Na", 589.3), ("Hα", 656.3)]
    stops = [(450, "#4a2bd6"), (470, "#2f6fe0"), (495, "#2bb5c9"), (520, "#3fc45a"), (560, "#c9d93a"),
             (585, "#f0b83a"), (610, "#ef7a32"), (640, "#e0452e"), (680, "#b52222"), (700, "#7d1818")]
    o = ['<defs><linearGradient id="rainbow" x1="0" x2="1" y1="0" y2="0">']
    for lam, c in stops:
        o.append(f'<stop offset="{(lam - L0) / (L1 - L0):.3f}" stop-color="{c}"/>')
    o.append('</linearGradient></defs>')
    def strip(y, h, shift, label, step=None):
        g = [f'<g{" data-step=%s" % chr(34) + str(step) + chr(34) if step is not None else ""}>',
             f'<rect x="{X0}" y="{y}" width="{X1 - X0}" height="{h}" fill="url(#rainbow)" opacity="0.92" rx="6"/>']
        for name, lam in lines:
            g.append(f'<rect x="{x(lam * (1 + shift)) - 3:.1f}" y="{y}" width="7" height="{h}" fill="#111"/>')
        g.append(f'<text x="{X0 - 22}" y="{y + h / 2 + 11}" font-size="32" fill="var(--ink)" text-anchor="end">{label}</text>')
        g.append('</g>')
        return "".join(g)
    o.append(strip(240, 130, 0.0, "lab"))
    for name, lam in lines:
        o.append(f'<text x="{x(lam):.1f}" y="222" font-size="30" fill="var(--ink)" text-anchor="middle">{name}</text>')
    o.append(strip(560, 130, z, "galaxy", step=1))
    g = ['<g data-step="2">']
    for name, lam in lines:
        g.append(f'<line x1="{x(lam):.1f}" y1="378" x2="{x(lam * (1 + z)):.1f}" y2="552" stroke="var(--warm)" stroke-width="3"/>')
    g.append('</g>')
    o.append("".join(g))
    ya = 730
    o.append(f'<line x1="{X0}" y1="{ya}" x2="{X1}" y2="{ya}" stroke="var(--muted)" stroke-width="3"/>')
    for lam in range(450, 701, 50):
        o.append(f'<line x1="{x(lam):.1f}" y1="{ya}" x2="{x(lam):.1f}" y2="{ya + 12}" stroke="var(--muted)" stroke-width="3"/>'
                 f'<text x="{x(lam):.1f}" y="{ya + 44}" font-size="26" fill="var(--muted)" text-anchor="middle">{lam}</text>')
    o.append(f'<text x="{(X0 + X1) / 2}" y="{ya + 84}" font-size="26" fill="var(--muted)" text-anchor="middle">wavelength (nm)</text>')
    return "\n".join(o)


def cepheid():
    # left: light curve, 2 cycles of P = 30 d around m = 26.0 (illustrative, Fourier-smoothed sawtooth)
    LX0, LX1, LY0, LY1 = 170, 880, 620, 270          # plot box (y0 bottom)
    P, m0, amp = 30.0, 26.0, 0.42
    phi = np.linspace(0, 1, 2000, endpoint=False)
    saw = np.where(phi < 0.22, phi / 0.22, (1 - phi) / 0.78)
    F = np.fft.rfft(saw); F[5:] = 0; sm = np.fft.irfft(F, len(phi)); sm = (sm - sm.mean()) / (sm.max() - sm.min())
    tx = lambda t: LX0 + (LX1 - LX0) * t / 60.0
    my = lambda m: LY0 - (LY0 - LY1) * (26.6 - m) / 1.2           # 26.6 bottom, 25.4 top
    pts = []
    for t in np.linspace(0, 60, 600):
        b = np.interp((t / P + 0.6) % 1.0, phi, sm)
        pts.append(f"{tx(t):.1f},{my(m0 - 2 * amp * b):.1f}")
    o = [f'<polyline points="{" ".join(pts)}" fill="none" stroke="var(--ink)" stroke-width="5"/>']
    o.append(f'<line x1="{LX0}" y1="{LY0}" x2="{LX1}" y2="{LY0}" stroke="var(--muted)" stroke-width="3"/>')
    o.append(f'<line x1="{LX0}" y1="{LY0}" x2="{LX0}" y2="{LY1 - 20}" stroke="var(--muted)" stroke-width="3"/>')
    for t in [0, 15, 30, 45, 60]:
        o.append(f'<text x="{tx(t):.1f}" y="{LY0 + 40}" font-size="26" fill="var(--muted)" text-anchor="middle">{t}</text>')
    o.append(f'<text x="{(LX0 + LX1) / 2}" y="{LY0 + 84}" font-size="26" fill="var(--muted)" text-anchor="middle">time (days)</text>')
    for m in [25.6, 26.0, 26.4]:
        o.append(f'<text x="{LX0 - 14}" y="{my(m) + 9:.1f}" font-size="26" fill="var(--muted)" text-anchor="end">{m:.1f}</text>')
    o.append(f'<text x="{LX0}" y="{LY1 - 96}" font-size="26" fill="var(--muted)">apparent magnitude m (mag, brighter ↑)</text>')
    o.append(f'<line x1="{LX0}" y1="{my(m0):.1f}" x2="{LX1}" y2="{my(m0):.1f}" stroke="var(--muted)" stroke-width="2" stroke-dasharray="10 10"/>')
    o.append(f'<text x="{LX1 + 14}" y="{my(m0) + 9:.1f}" font-size="28" fill="var(--muted)">average</text>')
    # period bracket between successive maxima
    tmax = [((0.0 - 0.6) % 1.0) * P]
    b = np.array([np.interp((t / P + 0.6) % 1.0, phi, sm) for t in np.linspace(0, 60, 6001)])
    tt = np.linspace(0, 60, 6001)
    t1 = tt[np.argmax(b[:3000])]; t2 = t1 + P
    yb = LY1 - 6
    o.append(f'<path d="M{tx(t1):.1f} {yb + 16} V{yb} H{tx(t2):.1f} V{yb + 16}" fill="none" stroke="var(--warm)" stroke-width="4"/>'
             f'<text x="{(tx(t1) + tx(t2)) / 2:.1f}" y="{yb - 14}" font-size="34" fill="var(--warm)" text-anchor="middle">P = 30 days</text>')
    # right: Leavitt law
    RX0, RX1, RY0, RY1 = 1150, 1790, 620, 270
    lx = lambda lp: RX0 + (RX1 - RX0) * (lp - 0.4) / 1.4
    My = lambda M: RY0 - (RY0 - RY1) * (-M - 2.0) / 5.0               # -2 bottom, -7 top
    law = lambda lp: -2.43 * (lp - 1) - 4.05
    o.append(f'<line x1="{RX0}" y1="{RY0}" x2="{RX1}" y2="{RY0}" stroke="var(--muted)" stroke-width="3"/>')
    o.append(f'<line x1="{RX0}" y1="{RY0}" x2="{RX0}" y2="{RY1 - 20}" stroke="var(--muted)" stroke-width="3"/>')
    for Pd in [3, 10, 30]:
        o.append(f'<text x="{lx(math.log10(Pd)):.1f}" y="{RY0 + 40}" font-size="26" fill="var(--muted)" text-anchor="middle">{Pd}</text>'
                 f'<line x1="{lx(math.log10(Pd)):.1f}" y1="{RY0}" x2="{lx(math.log10(Pd)):.1f}" y2="{RY0 + 10}" stroke="var(--muted)" stroke-width="3"/>')
    o.append(f'<text x="{(RX0 + RX1) / 2}" y="{RY0 + 84}" font-size="26" fill="var(--muted)" text-anchor="middle">period (days, log scale)</text>')
    for M in [-3, -5, -7]:
        o.append(f'<text x="{RX0 - 14}" y="{My(M) + 9:.1f}" font-size="26" fill="var(--muted)" text-anchor="end">−{-M}</text>')
    o.append(f'<text x="{RX0}" y="{RY1 - 96}" font-size="26" fill="var(--muted)">absolute magnitude M (mag, brighter ↑)</text>')
    o.append(f'<line x1="{lx(0.45):.1f}" y1="{My(law(0.45)):.1f}" x2="{lx(1.78):.1f}" y2="{My(law(1.78)):.1f}" stroke="var(--ink)" stroke-width="6"/>')
    o.append(f'<text x="{lx(0.62):.1f}" y="{My(law(0.62)) + 52:.1f}" font-size="30" fill="var(--ink)">Leavitt law</text>')
    lp = math.log10(30); M30 = law(lp)
    o.append(f'<g data-step="2"><line x1="{lx(lp):.1f}" y1="{RY0}" x2="{lx(lp):.1f}" y2="{My(M30):.1f}" stroke="var(--warm)" stroke-width="3" stroke-dasharray="10 8"/>'
             f'<line x1="{lx(lp):.1f}" y1="{My(M30):.1f}" x2="{RX0}" y2="{My(M30):.1f}" stroke="var(--warm)" stroke-width="3" stroke-dasharray="10 8"/>'
             f'<circle cx="{lx(lp):.1f}" cy="{My(M30):.1f}" r="12" fill="var(--warm)"/>'
             f'<text x="{RX0 + 18}" y="{My(M30) - 18:.1f}" font-size="34" fill="var(--warm)">M = −5.2</text></g>')
    return "\n".join(o)


def calibrate():
    X0, X1, Y0, Y1 = 200, 960, 720, 230
    mpk = 12.0
    def shape(t):
        f = lambda x: np.exp(-(x + 5) / 11.0) / (1 + np.exp(-(x + 5) / 3.0))
        T = np.linspace(-20, 60, 4001)
        return -2.5 * np.log10(f(t) / f(T).max())
    tx = lambda t: X0 + (X1 - X0) * (t + 15) / 60.0
    my = lambda m: Y0 - (Y0 - Y1) * (15.0 - m) / 3.4                  # 15.0 bottom, 11.6 top
    pts = []
    for t in np.linspace(-15, 45, 300):
        m = mpk + shape(t)
        if m <= 15.0:
            pts.append(f"{tx(t):.1f},{my(m):.1f}")
    o = [f'<polyline points="{" ".join(pts)}" fill="none" stroke="var(--cool)" stroke-width="5"/>']
    o.append(f'<line x1="{X0}" y1="{Y0}" x2="{X1}" y2="{Y0}" stroke="var(--muted)" stroke-width="3"/>')
    o.append(f'<line x1="{X0}" y1="{Y0}" x2="{X0}" y2="{Y1 - 20}" stroke="var(--muted)" stroke-width="3"/>')
    for t in [-15, 0, 15, 30, 45]:
        o.append(f'<text x="{tx(t):.1f}" y="{Y0 + 40}" font-size="26" fill="var(--muted)" text-anchor="middle">{t:+d}</text>'.replace("+0", "0"))
    o.append(f'<text x="{(X0 + X1) / 2}" y="{Y0 + 84}" font-size="26" fill="var(--muted)" text-anchor="middle">time from peak (days)</text>')
    for m in [12, 13, 14, 15]:
        o.append(f'<text x="{X0 - 14}" y="{my(m) + 9:.1f}" font-size="26" fill="var(--muted)" text-anchor="end">{m}</text>')
    o.append(f'<text x="{X0}" y="{Y1 - 46}" font-size="26" fill="var(--muted)">apparent magnitude m (mag, brighter ↑)</text>')
    o.append(f'<text x="{tx(18):.1f}" y="{my(13.6):.1f}" font-size="30" fill="var(--cool)">Type Ia supernova</text>')
    t_pk = np.linspace(-15, 45, 6001)[np.argmin(shape(np.linspace(-15, 45, 6001)))]
    o.append(f'<g data-step="1"><line x1="{tx(t_pk):.1f}" y1="{my(mpk):.1f}" x2="{X1 + 60}" y2="{my(mpk):.1f}" stroke="var(--warm)" stroke-width="3" stroke-dasharray="10 8"/>'
             f'<circle cx="{tx(t_pk):.1f}" cy="{my(mpk):.1f}" r="12" fill="var(--warm)"/></g>')
    return "\n".join(o)


def late():
    ax = Axis(760, 1640, 64, 78)
    top, dy = 150, 64
    rows = [
        dict(label="SH0ES 2022 (HST Cepheids)", v=73.04, em=1.04, ep=1.04, color="cool", step=None),
        dict(label="+ SMC as 4th anchor", v=73.17, em=0.86, ep=0.86, color="cool", step=1),
        dict(label="JWST “perfect host” + HST", v=73.49, em=0.93, ep=0.93, color="cool", step=1),
        dict(label="+ 35 red-giant calibrations", v=73.18, em=0.88, ep=0.88, color="cool", step=1),
        dict(label="no supernovae (two rungs)", v=73.1, em=2.3, ep=2.6, color="green", step=2, dec=1),
        dict(label="megamasers", v=73.9, em=3.0, ep=3.0, color="green", step=2, dec=1),
        dict(label="surface-brightness fluctuations", v=73.8, em=2.4, ep=2.4, color="green", step=2, dec=1),
        dict(label="lensing time delays", v=71.1, em=2.3, ep=2.4, color="ink", step=3, dec=1),
        dict(label="GW170817 siren", v=70.0, em=8.0, ep=12.0, color="ink", step=3, dec=0,
             val_text="70  +12 / −8"),
        dict(label="H0DN (all combined)", v=73.50, em=0.81, ep=0.81, color="cool", step=4, bold=True),
        dict(label="CCHP (JWST red giants)", v=70.39, em=1.9, ep=1.9, color="violet", step=5,
             val_text="70.4 ± 1.9"),
    ]
    y_end = top + dy * (len(rows) - 1) + 40
    o = [band(ax, 67.19, 0.38, top - 50, y_end, "rose", 0.18, "early universe", top - 66, size=26)]
    o.append(band(ax, 73.50, 0.81, top - 50, y_end, "cool", 0.12, cls="").replace("<g class=\"\">", '<g data-step="4">'))
    o.append(whisker(rows, ax, top, dy, ax.x0 - 40, size=28, val_size=26))
    o.append(h0_axis(ax, y_end + 10, range(64, 79, 2), size=26, label_dy=80))
    return "\n".join(o)


if __name__ == "__main__":
    fill(os.path.join(ROOT, "src", "index.src.html"), os.path.join(ROOT, "index.html"), {
        "hook": numberline(), "spectrum": spectrum(), "cepheid": cepheid(), "calibrate": calibrate(),
        "late": late(), "close": numberline(close=True),
    })
    print("built day1/index.html")
