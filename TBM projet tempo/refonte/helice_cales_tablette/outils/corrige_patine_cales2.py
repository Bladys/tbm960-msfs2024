# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
remplace("H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/cales/patine_cales.py", [
 ('''def RELIEF_P(F):
    """relief de la corde : galbe rond des trois torons (le maillage n'a que neuf ou douze pans) et fils tordus de chaque toron"""
    m, d, _, th, z = _fils(F); h = np.zeros(m.shape, np.float32)
    if d is None: return h
''', '''_B = {}


def _blocs(F):
    """caoutchouc dans le repere de son bloc : masque, faces sciees, usure 0..1 (cretes des nervures, tour des bouts, sommet et pied), en images"""
    if _B.get("n") == F.n: return _B["v"]
    c = F.est("cale_caoutchouc"); P, N = F.P[c].astype(float), F.N[c]; X = np.zeros((len(P), 3)); d0 = np.full(len(P), 1e9)
    for cle in ("PR", "AV"):
        for b in (1, -1):
            M = np.linalg.inv(G.place(cle, b)); Q = (P @ M[:3, :3].T + M[:3, 3]) * G.IN; d = np.abs(Q[:, 2]) + 3 * np.maximum(np.abs(Q[:, 0]) - G.LONG / 2, 0); m = d < d0; X[m] = Q[m]; d0[m] = d[m]
    p = np.c_[np.abs(X[:, 2]), X[:, 1]]; b = G.L_CREUX + 5.8; C = [G.flanc(s * (b + k * G.PAS_NERV) + e * 3.6, G.SAILLIE - (G.BAS if s > 0 else 0) - .1) for s in (1, -1) for k in (0, 1, 2) for e in (1, -1)] + [np.array([69.9, 11.5]), np.array([7.0, G.HAUT - 2.8])]      # aretes vives du profil
    dc = cKDTree(np.array(C)).query(p, workers=-1)[0]; D = G._demi(); t = np.linspace(0, len(D) - 1, 4000); tour = np.c_[np.interp(t, np.arange(len(D)), D[:, 0]), np.interp(t, np.arange(len(D)), D[:, 1])]; db = cKDTree(tour).query(p, workers=-1)[0]; scie = np.abs(N[:, 0]) > .9; de = np.where(scie, db, G.LONG / 2 - np.abs(X[:, 0]))      # distance a l'arete sciee, vue du bout ou du flanc
    img = lambda v: (lambda a: (a.__setitem__(c, v), a)[1])(np.zeros(c.shape, np.float32)); n1, n2 = br(F, c, (.55, .14, .14), 4, 660)[c], br(F, c, (.09, .07, .07), 3, 661)[c]
    u = np.where(scie, 0, np.exp(-(dc / 1.25) ** 2)) * np.clip(.42 + .34 * n1 + .22 * n2, 0, 1) + np.exp(-(de / 1.7) ** 2) * np.clip(.62 + .30 * n1 + .26 * n2, 0, 1); _B.update(n=F.n, v=(c, img(scie) > .5, img(np.clip(u, 0, 1)))); return _B["v"]


def RELIEF_P(F):
    """relief de la corde : galbe rond des trois torons (le maillage n'a que neuf ou douze pans) et fils tordus de chaque toron ; relief du caoutchouc : barre extrudee puis sciee, donc filets dans la longueur, grain mat, bulles crevees, traces de scie aux bouts, aretes mangees"""
    m, d, _, th, z = _fils(F); h = np.zeros(m.shape, np.float32); c, scie, use = _blocs(F); fl = c & ~scie
    k = .0013 * br(F, c, (.050, .050, .050), 2, 651) * c + .0010 * br(F, fl, (4.0, .040, .040), 2, 650) * fl + .0017 * br(F, scie, (.05, .70, .034), 3, 600) * scie - .0055 * np.clip((br(F, c, (.050, .050, .050), 1, 652) - 2.1) / .5, 0, 1) * c - .0085 * use * np.clip(.7 + .5 * br(F, c, (.10, .05, .05), 3, 662), 0, 1.6) * c
    i = ndi_plus_proche(c); g = (k[i[0], i[1]] * dilate(c, 3)).astype(np.float32)
    if d is None: return g
'''),
 ('''i = ndi_plus_proche(m); return h[i[0], i[1]] * (dilate(m, 3))''', '''i = ndi_plus_proche(m); return np.where(dilate(m, 3), h[i[0], i[1]], g)'''),
 ('''    dessous = c & (F.N[..., 1] < -.8);''', '''    _, _, use = _blocs(F); F.teinte(use * .62, (.0470, .0450, .0415), .80); g_ = br(F, c, (.050, .050, .050), 2, 651); F.fonce(c * np.clip(.05 - .07 * g_, 0, .30)); F.orm[..., 1][c] = np.clip(F.orm[..., 1][c] + .020 * g_[c], .60, .88)      # aretes et cretes blanchies par le beton ; le grain se voit aussi un peu dans la teinte et le mat
    dessous = c & (F.N[..., 1] < -.8);'''),
])
