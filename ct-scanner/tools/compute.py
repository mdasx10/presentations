"""Computes every number and image the talk shows (run: python3 tools/compute.py).

The 2x2 patient: checks the determinants, the inverse and the 'twin' patient.
The real slice: pydicom's CT_small.dcm (NEMA WG04 sample CT1_UNC, downsized to
128x128 by pydicom), converted to attenuation relative to water, then its
parallel-beam sinogram (scikit-image radon) and SART reconstructions
(scikit-image iradon_sart, an algebraic method that solves A x = p iteratively).
Also saves the 180-angle reconstruction after one round (round1.png).
Writes media/ct/*.png and media/ct/data.js.
"""
import json, os
import numpy as np
from fractions import Fraction
from PIL import Image
import pydicom
from pydicom.data import get_testdata_file
from skimage.transform import radon, iradon_sart

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "media", "ct")
os.makedirs(OUT, exist_ok=True)

# ---- the 2x2 patient: pixels in reading order (a, b, c, d)
x = np.array([1, 1, 1, 3])
twin = np.array([2, 0, 0, 4])
A0 = np.array([[1, 1, 0, 0],   # beam along row 1   (a + b)
               [0, 0, 1, 1],   # beam along row 2   (c + d)
               [1, 0, 1, 0],   # beam down column 1 (a + c)
               [0, 1, 0, 1]])  # beam down column 2 (b + d)
A = A0.copy(); A[3] = [1, 0, 0, 1]  # swap column 2 for the diagonal (a + d)
p0, p = A0 @ x, A @ x
assert list(A0 @ twin) == list(p0), "twin must give the same row/column readings"
detA0, detA = round(np.linalg.det(A0)), round(np.linalg.det(A))
Ainv = np.linalg.inv(A)
Ainv2 = np.rint(Ainv * 2).astype(int)          # A^-1 = (1/2) * integer matrix
assert np.allclose(Ainv2 / 2, Ainv)
assert np.allclose(Ainv @ p, x)
# two candidate patients that give exactly the same row and column readings as x,
# but differ from it and from each other on the diagonal
null = np.array([1, -1, -1, 1])                 # invisible to rows and columns: A0 @ null = 0
assert not (A0 @ null).any()
cands = [x - null, x + null]                     # (0,2,2,2) and (2,0,0,4)
for c in cands:
    assert list(A0 @ c) == list(p0) and (c >= 0).all()
small = dict(cands=[c.tolist() for c in cands], cand_diag=[int(c[0] + c[3]) for c in cands],
             null=null.tolist(), x=x.tolist(), twin=twin.tolist(), A0=A0.tolist(), A=A.tolist(), p0=p0.tolist(), p=p.tolist(),
             twin_p=(A @ twin).tolist(), detA0=detA0, detA=detA, Ainv2=Ainv2.tolist())
print("2x2:", small)

# ---- the real slice
ds = pydicom.dcmread(get_testdata_file("CT_small.dcm"))
hu = ds.pixel_array.astype(float) * float(ds.RescaleSlope) + float(ds.RescaleIntercept)
mu = np.clip((hu + 1000.0) / 1000.0, 0, None)          # attenuation relative to water (water = 1, air = 0)
n = mu.shape[0]

def window(img, lo=-160, hi=240):                        # soft-tissue window in Hounsfield units
    huimg = img * 1000.0 - 1000.0
    return (np.clip((huimg - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)

def save(arr, name):
    Image.fromarray(arr).save(os.path.join(OUT, name))

save(window(mu), "slice.png")
theta = np.arange(180.0)
sino = radon(mu, theta=theta, circle=False)               # (detectors, angles)
save((np.clip(sino / sino.max(), 0, 1) * 255).astype(np.uint8), "sinogram.png")

recon, rounds = {}, []
for k, iters in ((4, 8), (180, 3)):
    th = np.linspace(0, 180, k, endpoint=False)
    s = radon(mu, theta=th, circle=False)
    r = None
    for it in range(1, iters + 1):
        r = iradon_sart(s, theta=th, image=r)          # one round: guess -> compare its sums -> correct
        off = (r.shape[0] - n) // 2                      # radon(circle=False) pads the image; crop back
        rc = r[off:off + n, off:off + n]
        err = float(np.abs(rc - mu).mean() / mu.mean())
        print(f"{k} angles, after {it} SART round(s): mean error {err:.1%} of mean attenuation")
        if k == 180:
            rounds.append(dict(rounds=it, err=round(err, 3)))
            if it == 1:
                save(window(rc), "round1.png")
    recon[k] = rc
    save(window(rc), f"recon{k}.png")

big = dict(pixels=n * n, side=n, angles=len(theta), detectors=sino.shape[0], sums=int(sino.size),
           rounds=rounds, spacing_mm=float(ds.PixelSpacing[0]), thickness_mm=float(ds.SliceThickness), maker=str(ds.Manufacturer))
print("slice:", big)
with open(os.path.join(OUT, "data.js"), "w") as f:
    f.write("// written by tools/compute.py\nwindow.CT = " + json.dumps(dict(small=small, big=big)) + ";\n")
