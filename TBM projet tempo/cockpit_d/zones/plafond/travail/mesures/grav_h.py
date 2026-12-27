"""Hauteur de chaque gravure au-dessus de la surface qui la porte (mm), forme basse ou haute (argument BAS ou HAUT). Une gravure sous la surface disparait. Une ligne par gravure en defaut."""
import sys, runpy, io, contextlib, json, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); QUI = sys.argv[1] if len(sys.argv) > 1 else "BAS"; SEUIL = .03; b = io.StringIO(); sys.argv = ["apercu.py", QUI.lower(), "textes"]
APPELS = []
def branche():
    import geo; vrai = geo.Piece.ajoute
    def aj(self, V, F, U, m, *a, **k):
        if isinstance(m, str) and m == "CKP_GRAVURES": APPELS.append((id(self), len(getattr(self, "f", [])), len(F)))
        return vrai(self, V, F, U, m, *a, **k)
    geo.Piece.ajoute = aj
import builtins; _imp = builtins.__import__
def imp(n, *a, **k):
    m = _imp(n, *a, **k)
    if n == "geo" and not hasattr(sys.modules["geo"], "_vu") and hasattr(sys.modules["geo"], "Piece"): sys.modules["geo"]._vu = True; branche()
    return m
builtins.__import__ = imp
with contextlib.redirect_stdout(b): E = runpy.run_path("apercu.py", run_name="__main__")
builtins.__import__ = _imp
UVG = E["UVG"]; X = []; REG = E["REG"]
for nom, ou, V, T, F in E["SCENE"]:
    if nom in UVG or not len(T) or "VITRE" in nom: continue
    if ou == QUI or QUI == "HAUT" and ou == "BAS" and not any(k.startswith(nom + "__") for k in REG): X.append((np.asarray(V, float) * 25.4)[T])
X = np.concatenate(X); lo, hi = X.min(1), X.max(1); G_ = json.load(open("../sortie/gravures.json", encoding="utf-8")); G_ = G_["gravures"] if isinstance(G_, dict) else G_; print(len(X), "triangles porteurs ;", len(G_), "gravures ;", len(APPELS), "appels")
W = np.vstack([np.random.default_rng(0).dirichlet((1, 1, 1), 24), np.eye(3) * .96 + .0133]); W = W / W.sum(1)[:, None]; tot = {}
par = {}                                                 # noeud -> liste (gravure, premiere face, nombre)
for e, (i, f0, n) in zip(G_, APPELS): par.setdefault(e.get("noeud"), []).append((e, f0, n))
for nom, ou, V, T, F in E["SCENE"]:
    if nom not in UVG: continue
    V = np.asarray(V, float) * 25.4; cle = None if nom.endswith("_GRAVURES") else nom[:-5]
    for e, f0, n in par.get(cle, []):
        H = []
        for t in T[2 * f0: 2 * (f0 + n)]:
            P = W @ V[t]; nn = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]); l = np.linalg.norm(nn)
            if l < 1e-9: continue
            nn /= l; m = ((lo <= P.max(0) + 2) & (hi >= P.min(0) - 2)).all(1); Q = X[m]
            if not len(Q): H += [9.0]; continue
            e1, e2 = Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]; h = np.cross(nn, e2); d = (e1 * h).sum(1); ok = np.abs(d) > 1e-9; f = np.where(ok, 1 / np.where(ok, d, 1), 0)
            for p in P:
                s = p - Q[:, 0]; u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (q @ nn); tt = f * (e2 * q).sum(1); k = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (np.abs(tt) < 2) & (np.abs((np.cross(e1, e2) / np.maximum(np.linalg.norm(np.cross(e1, e2), axis=1), 1e-12)[:, None]) @ nn) > .8); H.append(-tt[k][np.argmin(np.abs(tt[k]))] if k.any() else 9.0)
        H = np.array(H); a, z = float(H.min()), float(H[H < 8].max()) if (H < 8).any() else 9.0; vide = float((H > 8).mean())
        if a < SEUIL or z > .3 or vide > 0: print("%-18s %-9s %-34s n %.2f : de %6.3f a %6.3f, sans rien dessous %3.0f %%, sous 0 : %3.0f %%" % (nom[:18], e["genre"], (str(e.get("texte") or [f_.get("texte") or f_.get("couleur") for f_ in e.get("formes", [])][:3] or e.get("couleur")) + " u%.0f v%.0f" % (e.get("u", 0), e.get("v", 0)))[:34], e["n"], a, z, 100 * vide, 100 * float((H < 0).mean())))
