"""Simulated crowded star field around a Cepheid, imaged with an HST-like and a JWST-like PSF.
Same stars, same positions (registered); only the blur differs (JWST PSF ~4x narrower).
Illustrative only: not real data."""
import numpy as np
from PIL import Image

N = 820
rng = np.random.default_rng(12)
yy, xx = np.mgrid[0:N, 0:N]
stars = []
for _ in range(1400):                       # field stars, power-law brightness
    stars.append((rng.uniform(0, N), rng.uniform(0, N), 10 ** rng.uniform(-1.6, 0.25)))
c = N / 2
for dx, dy, f in [(10, -7, 1.1), (-8, 11, 0.9), (14, 10, 0.7), (-12, -9, 0.6)]:   # close neighbours of the Cepheid
    stars.append((c + dx, c + dy, f))
stars.append((c, c, 3.0))                   # the Cepheid

def image(sigma):
    img = np.zeros((N, N))
    for x, y, f in stars:
        r = int(6 * sigma) + 3
        x0, x1, y0, y1 = max(0, int(x) - r), min(N, int(x) + r), max(0, int(y) - r), min(N, int(y) + r)
        sub = np.exp(-((xx[y0:y1, x0:x1] - x) ** 2 + (yy[y0:y1, x0:x1] - y) ** 2) / (2 * sigma ** 2))
        img[y0:y1, x0:x1] += f * sub / (2 * np.pi * sigma ** 2)
    img += 0.0005 * rng.standard_normal(img.shape)
    return img

for name, s in [("hst", 6.0), ("jwst", 1.5)]:
    im = image(s)
    v = np.arcsinh(im / 0.004) / np.arcsinh(0.12 / 0.004)
    v = np.clip(v, 0, 1)
    rgb = np.stack([v * 236 + 17 * (1 - v)] * 3, -1).astype(np.uint8)
    Image.fromarray(rgb).save(f"day3/media/field_{name}.png")
    # aperture flux within r = 14 px around the Cepheid, relative to the Cepheid's own flux
    m = (xx - c) ** 2 + (yy - c) ** 2 < 14 ** 2
    print(name, "aperture flux / true =", round(float((im[m]).sum()) / 3.0, 2))

# zoomed, registered crops around the Cepheid for the slide (780 x 780 px each)
for name in ["hst", "jwst"]:
    im = Image.open(f"day3/media/field_{name}.png")
    h = 160
    im.crop((int(c) - h, int(c) - h, int(c) + h, int(c) + h)).resize((780, 780), Image.LANCZOS).save(f"day3/media/field_{name}_zoom.png")
