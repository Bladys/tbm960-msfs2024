# essais : construit avec, selon l'environnement, le contour de pare-brise propose (PBCOR=1, en memoire seulement, fichiers communs intacts) et mon module en cours d'ecriture (DEV=1 : travail/vitrage/dev)
import sys, os, json, runpy, importlib.util
ICI=os.path.dirname(os.path.abspath(__file__)); SRC="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"
if os.environ.get("FINAL") == "1": SRC = SRC.replace("/fuselage/src", "/fuselage/final/src")      # essai avec les fichiers communs de l integration (lus seulement)
sys.path.insert(0, SRC); import cotes_fuselage as F
if os.environ.get("PBCOR") == "1": F.PARE_BRISE = [tuple(p) for p in json.load(open(os.path.join(ICI, "pare_brise_corrige2.json")))]; print("contour de pare-brise propose")
if os.environ.get("VERR") == "1":      # verriere proposee (couture lissee et creux de l'axe comble) : remplace AXE
    import numpy as np, surface_fuselage as SV
    _z = np.load(os.path.join(ICI, "verriere_propose.npz")); SV._V = (_z["th"], _z["a"], _z["R"], _z["sth"], _z["sa"]); print("verriere proposee, couture a x = 0 : %.2f" % float(SV.a_couture(0.0)))
if os.environ.get("AXE") == "1":
    import numpy as np, surface_fuselage as SV
    th, aa, R, sth, sa = SV._verriere(); R = R.copy(); M = 0.0
    for j, b in enumerate(aa):
        yc = float(SV.YC(b)); y = yc + R[:, j] * np.cos(th); x = R[:, j] * np.sin(th); i = int(np.where(x < 5.0, y, -1e9).argmax()); f = min(1.0, max(0.0, (float(sa[0]) - b) / .8))
        if i: d = (y[i] - y[:i]) * f; M = max(M, float(d.max())); R[:i, j] += d / np.cos(th[:i])
    SV._V = (th, aa, R, sth, sa); print("creux de la verriere comble a x = 0 : %.2f in au plus" % M)
if os.environ.get("COUT") == "1":
    import pieces_fus_peau as PQ, surface_fuselage as SQ
    _pa = PQ._pas_a; AC = float(SQ.a_couture(0.0))
    PQ._pas_a = lambda a, b, R, pas: _pa(a, b, [AC] if pas == 2.8 and min(a, b) < AC < max(a, b) else R, pas); print("point de couture ajoute au bord x = 0 de la peau")
    import tolerie as TT, numpy as np
    _tri = TT.triangule
    def triangule(C, H=(), maille=(1.4, 3.6), lignes=()):
        P, T_, bo, sur = _tri(C, H, maille, lignes)
        if len(lignes) and len(P) > 1500:
            B = np.array(bo[0]); e = np.array([l[i] for l in lignes for i in (0, -1)]); g = np.linalg.norm(P[B][:, None] - e[None], axis=2).min(1) < .32; sur = np.array(sur); sur[B[g]] = True; print("bouts de plis marques :", int(g.sum()))
        return P, T_, bo, sur
    TT.triangule = triangule
if os.environ.get("PEAUFIN") == "1":
    import numpy as np, surface_fuselage as S, tolerie as T, pieces_fus_peau as PP
    _tole = T.tole
    def tole(nom, carte, contour, trous=(), **k):
        if nom.split("_")[-1] in "GD" and "_AV_" in nom + "_" and len(k.get("pliures", ())):
            pl = k["pliures"][0]; ar = []
            for e in (-1.5, -.7, .7, 1.5):
                q = T.decale(pl, e, False); q = T.au_long(q, np.arange(.3, T.longueur(q, False)[-1], .9), False); g = T.dedans(q, contour) & (T.distance(q, contour) > .35)
                for t in trous: g &= ~T.dedans(q, t) & (T.distance(q, t) > .35)
                s = np.split(np.arange(len(q)), np.nonzero(np.diff(g.astype(int)))[0] + 1); ar += [q[i] for i in s if g[i[0]] and len(i) > 1]
            k["aretes"] = list(k.get("aretes", ())) + ar
        return _tole(nom, carte, contour, trous, **k)
    T.tole = tole; print("peau affinee le long de la couture")
if os.environ.get("DEV") == "1":
    for n in ("pieces_fus_vitrage", "mouv_fus_vitrage"):
        f = os.path.join(ICI, "dev", n + ".py")
        if os.path.exists(f): sp = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(sp); sys.modules[n] = m; sp.loader.exec_module(m); print("module en cours :", n)
runpy.run_path(SRC + "/construire_fus.py", run_name="__main__")
