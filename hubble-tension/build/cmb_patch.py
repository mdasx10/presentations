import numpy as np, json
from PIL import Image
cl = np.load('cl_67.36.npy')            # D_ell? CAMB 'total' returns D_ell = l(l+1)C_l/2pi by default
ell = np.arange(len(cl)).astype(float)
Cl = np.zeros_like(cl); Cl[2:] = cl[2:] * 2*np.pi / (ell[2:]*(ell[2:]+1))
W, H = 1920, 1080; deg_w = 16.0
pix = np.deg2rad(deg_w)/W
rng = np.random.default_rng(7)
kx = np.fft.fftfreq(W, d=pix)*2*np.pi; ky = np.fft.fftfreq(H, d=pix)*2*np.pi
L = np.sqrt(kx[None,:]**2 + ky[:,None]**2)
beam = np.exp(-0.5*L**2*(np.deg2rad(5/60)/2.355)**2)
amp = np.interp(L, ell, Cl, right=0.0)
amp = np.sqrt(amp)*beam
noise = np.fft.fft2(rng.standard_normal((H, W)))
T = np.real(np.fft.ifft2(noise*amp)); T -= T.mean(); T /= T.std()
# Planck-like diverging map
stops = [(-3.0,(16,36,96)),(-1.6,(40,90,190)),(-0.5,(140,180,230)),(0.0,(236,230,214)),(0.6,(250,180,90)),(1.6,(225,90,40)),(3.0,(120,20,20))]
xs = np.array([s[0] for s in stops]); cols = np.array([s[1] for s in stops], float)
t = np.clip(T, -3, 3)
rgb = np.stack([np.interp(t, xs, cols[:,i]) for i in range(3)], -1).astype(np.uint8)
Image.fromarray(rgb).save('cmb_patch.jpg', quality=90)
print('saved', T.shape, 'deg per px', deg_w/W)
