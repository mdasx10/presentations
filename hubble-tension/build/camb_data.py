import camb, numpy as np, json
def run(H0, ombh2=0.02237, omch2=0.1200, lmax=2600, ede=None):
    p = camb.CAMBparams()
    p.set_cosmology(H0=H0, ombh2=ombh2, omch2=omch2, mnu=0.06, omk=0, tau=0.0544)
    p.InitPower.set_params(As=2.1e-9, ns=0.9649)
    p.set_for_lmax(lmax, lens_potential_accuracy=1)
    p.set_matter_power(redshifts=[0.0], kmax=10.0)
    r = camb.get_results(p)
    return p, r
out = {}
for H0 in [67.36, 73.0]:
    p, r = run(H0)
    d = r.get_derived_params()
    cl = r.get_cmb_power_spectra(p, CMB_unit='muK')['total'][:, 0]
    out[str(H0)] = dict(theta100=d['thetastar'], rstar=d['rstar'], rdrag=d['rdrag'], zstar=d['zstar'],
                        DMstar=d['rstar']/ (d['thetastar']/100), age=d['age'], Om=(0.02237+0.12+0.06/93.14)/(H0/100)**2)
    np.save(f'cl_{H0}.npy', cl)
    print(H0, {k: round(v, 4) for k, v in out[str(H0)].items()})
    # first peak location
    ell = np.arange(len(cl)); m = (ell > 100) & (ell < 400)
    print('  first peak ell', ell[m][np.argmax(cl[m])])
    if H0 == 67.36:
        kh, z, pk = r.get_matter_power_spectrum(minkh=1e-4, maxkh=10, npoints=4000)
        np.save('pk.npy', np.vstack([kh, pk[0]]))
json.dump(out, open('camb_derived.json', 'w'), indent=1)
