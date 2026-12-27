# -*- coding: utf-8 -*-
"""remet.py (sans Blender) : apres une retouche locale, garde la place de tous les ilots inchanges et ne range que les nouveaux dans les trous de la texture. python remet.py [echelle] : lit basses.npz et l'ancien rangement.json, ecrit rangement.json, noeuds.npz et travail/retouche.json (ilots a repeindre)."""
import sys, json, math
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import sans_blender, numpy as np
import construire as K, rangement as RG, noeuds_np as NN
from scipy.ndimage import binary_dilation
REFAIT = ("jupe", "coupelle", "boitier_masque", "cuir:harnais", "cuir:ventrale", "cuir:positionneur", "languette", "reglage")      # retouche du 26/12 (M1, L2, L5)
T, TX, CASE, G = RG.T, RG.TX, RG.CASE, RG.G


def cases(tri):
    """Cases touchees par un ilot deja place (triangles en pixels, y vers le haut)."""
    M = np.zeros((G, G), bool); m, o = RG.forme(tri / 1.0, 1.0, 0); x, y = np.round(tri.reshape(-1, 2).min(0) / CASE - .0).astype(int) * 0 + np.floor(tri.reshape(-1, 2).min(0) / CASE).astype(int); m = np.pad(m, ((0, 1), (0, 1))); m = m | np.roll(m, 1, 0) | np.roll(m, 1, 1) | np.roll(np.roll(m, 1, 0), 1, 1); h, w = m.shape; h, w = min(h, G - y), min(w, G - x); M[y:y + h, x:x + w] = m[:h, :w]; return M


def main(e=3.952):
    K.finitions(); N = K.tous(); U = RG.uniques(N); V = json.load(open(T + "sauve_1000/rangement.json")); neuf = [k for k in U if k not in V or k.startswith(REFAIT)]; ote = [k for k in V if k not in U]; print("ilots", len(U), "; nouveaux", neuf, "; retires", ote)
    occ = np.zeros((G, G), np.float32); occ[:1] = occ[-1:] = 1; occ[:, :1] = occ[:, -1:] = 1; O = {}
    for k, (t, d) in U.items():
        if k in neuf: continue
        A, b = map(np.array, V[k]); O[k] = (A, b); M = cases((t @ A.T + b) * TX); occ = np.maximum(occ, M)
    print("occupe avant %.0f %%" % (100 * occ.mean())); I = []
    for k in neuf: t, d = U[k]; a = RG.redresse(t); c, s = math.cos(a), math.sin(a); R = np.array([[c, -s], [s, c]]); I.append((k, t @ R.T, d, R))
    I.sort(key=lambda x: (x[0] not in ("dos_ar#0", "cuir:dossier_haut"), -np.prod(np.ptp(x[1].reshape(-1, 2), axis=0)) * x[2] ** 2)); L = RG.next_fast_len(G)
    for k, tri, d, R in I:
        for f in (1, .97, .94, .9, .86, .82, .78, .74, .7, .65, .6, .5):
            s = e * d * f; M, o = RG.forme(tri, s); best = None; Fo = RG.rfft2(occ, (L, L), workers=4)
            for q in range(4):
                m = np.rot90(M, q); h, w = m.shape
                if h > G or w > G: continue
                c = RG.irfft2(Fo * np.conj(RG.rfft2(m.astype(np.float32), (L, L), workers=4)), (L, L), workers=4)[:G - h + 1, :G - w + 1] < .5; j = c.any(1)
                if j.any(): y = int(np.argmax(j)); best = (q, int(np.argmax(c[y])), y, m); break
            if best: break
        else: raise SystemExit("pas de place pour " + k)
        q, x, y, m = best; h, w = m.shape; occ[y:y + h, x:x + w] = np.maximum(occ[y:y + h, x:x + w], m); A = R * s; t = -o; h, w = M.shape
        for _ in range(q): A = np.array([[0, 1.0], [-1, 0]]) @ A; t = np.array([t[1], w * CASE - t[0]]); h, w = w, h
        t = t + np.array([x, y]) * CASE; O[k] = (A / TX, t / TX); print("  %-28s part %.2f : %.2f px/mm, quart %d, case %d %d" % (k, f, s, q, x, y), flush=True)
    json.dump({k: [A.tolist(), t.tolist()] for k, (A, t) in O.items()}, open(T + "rangement.json", "w")); json.dump(dict(neuf=neuf, ote=ote), open(T + "retouche.json", "w")); NN.ecrit(N, O, T + "noeuds"); tot = sum(len(getattr(n, "cotes", (1, -1))) * K.tris(n) for n in N); print("TOTAL", tot, "triangles hors gravures ; dossier", [K.tris(n) for n in N if n.nom == "SIE_005_01_DOSSIER"])


if __name__ == "__main__": main(*[float(a) for a in sys.argv[1:]])
