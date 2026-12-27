# -*- coding: utf-8 -*-
"""Ne garde que les vrais tubes (section ronde reguliere le long d'un axe) : fils, durites, tuyaux, tringles. Donne pour chaque bout la distance a la piece la plus proche, et ce que le tube traverse en le prolongeant."""
from durites import *
def ronds(L, lmin=.03, rap=5., rmax=.016):
    R = []
    for k, Lg, r, i, j, d, G in tuyaux(L, lmin, rap):
        c = L[k]; V = c["V"]
        if r > rmax * 1.6: continue
        pas = max(1.2 * r, Lg / 60); b = np.clip((d / pas).astype(int), 0, int(Lg / pas)); C, D, S = [], [], []
        for q in range(b.max() + 1):
            g = V[b == q]
            if len(g) < 4: continue
            m = g.mean(0); C.append(m); a = g - m; u, s, vt = np.linalg.svd(a, full_matrices=False)
            D.append(g); S.append(s)
        if len(C) < 3: continue
        C = np.array(C); t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12; q = []; ry = []
        for m, g, u in zip(C, D, t):
            a = g - m; a = a - (a @ u)[:, None] * u; x = np.linalg.norm(a, axis=1); q.append(x.std() / (x.mean() + 1e-12)); ry.append(x.mean())
        rond = float(np.median(q[1:-1] if len(q) > 4 else q)); rm = float(np.median(ry)); lc = float(np.linalg.norm(np.diff(C, axis=0), axis=1).sum())
        if rond < .30 and rm < rmax and lc > .75 * Lg and .5 < rm / r < 1.8: R.append(dict(k=k, L=Lg, r=rm, i=i, j=j, d=d, axe=C, rond=rond))
    return R
def rapport(L, n0, titre, seuil=.0015, fichier=None):
    V = Voisins(L); R = ronds(L[:n0]); print("== %s : %d tubes et fils" % (titre, len(R))); mal = []
    for t in sorted(R, key=lambda e: -e["L"]):
        c = L[t["k"]]; O = bouts(c, t["i"], t["j"], t["d"], t["r"]); S = []
        for a, u, p in O:
            idx = np.linspace(0, len(p) - 1, min(len(p), 16)).astype(int); q = np.concatenate([p[idx], a[None], (a + u * .002)[None]]); dist, kv = V.proche(q, [t["k"]]); S.append((dist, kv, a, u))
        t["bouts"] = S; libre = max(s[0] for s in S) > seuil; ligne = "%s %-24s L %4.0f  d %4.1f mm %5d t  " % ("LIBRE" if libre else "     ", c["noeud"].replace("_MESH", "")[:24], 1e3 * t["L"], 2e3 * t["r"], len(c["T"])) + " | ".join("(%.3f %.3f %.3f) %4.1f mm %s" % (*s[2], 1e3 * s[0], "RIEN" if s[1] is None else L[s[1]]["noeud"].replace("_MESH", "") + "#%d" % len(L[s[1]]["T"])) for s in S)
        t["ligne"] = ligne; print(ligne)
        if libre: mal.append(t)
    print("tubes avec un bout a plus de %.1f mm de toute autre piece : %d" % (1e3 * seuil, len(mal))); return R, mal
def charge_comp(modules, voisins=(), temps=None):
    L = []
    for m in modules: L += composantes(m, (temps or {}).get(m))
    n0 = len(L)
    for m in voisins: L += composantes(m, (temps or {}).get(m))
    return L, n0
if __name__ == "__main__":
    L, n0 = charge_comp(["TRAIN"], ["CAPOT", "MOTEUR"]); rapport(L, n0, "TRAIN AVANT, sorti")
