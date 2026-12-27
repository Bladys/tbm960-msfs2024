# -*- coding: utf-8 -*-
"""Essai de la tuile avec la VRAIE taille de grain partout : chaque ilot de la planche recoit l'echelle qui convient a sa densite (comme deux ou trois matieres jumelles). Usage : essai_densite.py tuile mm niveau [force]"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from essai_filtre import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def decoupe(S):
    L = []
    for s in S:
        u, V = s["UV"], s["V"]; a, b = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; au = abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2; ar = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2; k = np.round(u.reshape(-1, 2) * 65536).astype(np.int64); _, inv = np.unique(k[:, 0] * 200000 + k[:, 1], return_inverse=True); inv = inv.reshape(-1, 3); n = inv.max() + 1
        _, c = connected_components(coo_matrix((np.ones(len(inv) * 2), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), (n, n)), False); il = c[inv[:, 0]]; de = np.zeros(len(u))
        for i in np.unique(il): m = il == i; de[m] = max(.3, round(4096 * np.sqrt(au[m].sum() / max(ar[m].sum(), 1e-12)) / 1000 * 4) / 4)
        for d in np.unique(de): m = de == d; L.append(dict(s, V=V[m], UV=u[m], N=s["N"][m], den=d))
    return L
SD = decoupe(S)
def tuile(nom, mm, n, e=1.): a, c = (reduit(np.asarray(Image.open(O + "%s_%s.png" % (nom, q))), n) for q in ("NORM", "COMP")); return lambda s: dict(norm=a, comp=c, uvscale=4096 / (s["den"] * mm), scale=e, masque=cuir)
Z["bourrelet"] = (430, 330, 760, 352)
if __name__ == "__main__":
    nom, mm, n = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); e = float(sys.argv[4]) if len(sys.argv) > 4 else 1.
    for t, f in ((noir, "noir"), (None, "beige")):
        for q, d in (("sans", None), ("avec", tuile(nom, mm, n, e))): im, _, _ = rend(SD, K, 1247, 871, None, x2=2, teinte=t, force=.25 if t else .6, detail=d); im.save(O + "tmp_dens_%s_%s.png" % (f, q)); print(nom, "niveau", n, f, q, {k: float(round(contraste(im, z), 1)) for k, z in Z.items()})
