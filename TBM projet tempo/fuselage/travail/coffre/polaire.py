# petite table de la peau du capot (cote gauche, bas), en polaire autour de (8, -12) : a recopier dans mouv_fus_coffre.py
from camera import *
from camera import _c
A = _c["s"]; ph = np.radians(np.arange(5, -86, -2.5)); st = np.arange(61.5, 73.01, 1.5)
L = []
for s in st:
    i = int(np.clip(np.searchsorted(A, s) - 1, 0, len(A) - 2)); t = (s - A[i]) / (A[i + 1] - A[i]); d = _c["D"][i] * (1 - t) + _c["D"][i + 1] * t; q = d - [8, -12]; r = np.hypot(*q.T); an = np.arctan2(q[:, 1], q[:, 0]); m = (d[:, 0] > 8.5) & (d[:, 1] < -5); o = np.argsort(an[m]); L.append(np.interp(ph, an[m][o], r[m][o])); print(s, "angles couverts %.0f a %.0f" % (np.degrees(an[m].min()), np.degrees(an[m].max())), np.round(np.diff(np.degrees(an[m][o])).max(), 1))
R = np.array(L); print(R.shape); print(np.round(R * 1000).astype(int).tolist())
# controle : ecart de la table interpolee lineairement avec la vraie peau
e = []
for s in np.arange(63.2, 69, .4):
    for y in np.arange(-23.6, -15, .4):
        p = capot(s, y); q = p[:2] - [8, -12]; an = np.arctan2(q[1], q[0]); k = (s - 61.5) / 1.5; i = int(k); f = k - i; j = (np.radians(5) - an) / np.radians(2.5); b = int(j); g = j - b; r = (R[i, b] * (1 - g) + R[i, b + 1] * g) * (1 - f) + (R[i + 1, b] * (1 - g) + R[i + 1, b + 1] * g) * f; e.append(r - np.hypot(*q))
print("ecart max %.4f moyen %.4f" % (np.abs(e).max(), np.mean(np.abs(e))))
