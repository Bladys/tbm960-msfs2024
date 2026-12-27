import numpy as np
from matiere import *
import matiere
for num, v, B in (((15, 16), 55.4, 3), ((17,), 78.9, 3), ((18,), 94.6, 3), ((19,), 77.9, 3), ((4,), 54.5, 3), ((5,), 54.7, 3), ((7,), 78.7, 3), ((8,), 94.1, 4), ((9,), 94.6, 3), ((10,), 76.6, 3), ((6,), None, 0), ((2,), None, 0), ((13,), None, 0)):
    x = boucle(*num); d = np.abs(np.diff(x.sum(1))); s = np.abs(x[0].sum() - x[-1].sum()) / np.percentile(d, 99.9); t = "%-7s %.2f s raccords %s, saut au bord %.2f x le 99,9e centile" % (num, len(x) / FE, ["%.2f" % r for r in NOTES["-".join("%02d" % n for n in num)]], s)
    q = int(.2 * FE); y = np.vstack([x, x]).sum(1); e = np.array([10 * np.log10((y[i:i + q] ** 2).mean()) for i in range(0, len(y) - q, q // 2)]); t += " ; RMS 0,2 s %.1f..%.1f" % (e.min(), e.max())
    if v:
        f0 = f0_de(x, v); H, R, vus = separe(x, f0, 24 if num == (8,) else 12); h = np.fft.irfft(H, len(x), axis=0); t += "\n        f0 %.2f Hz -> %.0f tr/min (%d pales) ; raies %s ; part des raies %.0f %%" % (f0, f0 * 60 / B, B, vus, 100 * (h ** 2).sum() / (x ** 2).sum())
    print(t)
