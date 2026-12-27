import numpy as np, sys
from trc import *
from cotes_aile import PEAU, uv, y_haut, y_bas
from local_eb import corrige
A, B = cam("hegm"), cam("eb554")
def deux(pa, pb):
    da, db = rayon(A, pa)[0], rayon(B, pb)[0]; w = A["pos"] - B["pos"]; a, b, c = da @ da, da @ db, db @ db; d, e = da @ w, db @ w; D = a * c - b * b; s, t = (b * e - c * d) / D, (a * e - b * d) / D; P, Q = A["pos"] + s * da, B["pos"] + t * db; return (P + Q) / 2, np.linalg.norm(P - Q), P, Q
eb = lambda x, y: corrige((1560 + x / 4.5, 1150 + y / 4.5))
oreille = lambda x, y: (3300 + x / 2, 1200 + y / 2)
paires = {"coin bas de l'oreille": (oreille(240, 1040), eb(262, 360)), "coin haut arriere": (oreille(590, 150), eb(505, 170)), "vis ring 90 (dist)": (None, None)}
def haut(P):
    v = np.linspace(-14, 9, 6001); S = PEAU.point(np.stack([np.full(len(v), -P[0]), v], 1)); k = np.argmin(np.hypot(S[:, 1] - P[1], S[:, 2] - P[2])); n = PEAU.normale(np.array([[-P[0], v[k]]]))[0]; return v[k], (P - S[k]) @ n
for n, (p, q) in paires.items():
    if p is None: continue
    M, e, P, Q = deux(p, q); print("%-24s H (%.2f %.2f %.2f) ecart des rayons %.2f in ; s = %.2f ; sur la peau v %.2f hauteur %.2f ; a_ba %.2f" % (n, *M, e, M[0] - 178, *haut(M), G.a_ba(M[0])), "P", P.round(2), "Q", Q.round(2))
# points intermediaires de l'arete : meme abscisse curviligne supposee, on cherche pour chaque pixel HEGM le point de la courbe EBACE la plus proche
E1 = [oreille(*q) for q in [(240,1040),(243,1000),(260,900),(300,740),(350,600),(400,460),(450,355),(520,250),(590,150)]]
E2 = np.array([eb(*q) for q in [(262,360),(290,325),(320,293),(350,264),(385,235),(420,211),(460,190),(505,170)]]); t = np.linspace(0, 1, 200); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E2, axis=0), axis=1))]; C2 = np.stack([np.interp(t * s[-1], s, E2[:, i]) for i in (0, 1)], 1)
print("arete de l'oreille (HEGM + EBACE)")
for p in E1:
    r = [deux(p, q) for q in C2]; k = int(np.argmin([x[1] for x in r])); M = r[k][0]; print("  px (%.0f %.0f) H (%.2f %.2f %.2f) s %.2f ecart %.3f | v %.2f hauteur %.2f | t %.2f" % (*p, *M, M[0] - 178, r[k][1], *haut(M), t[k]))
# le pli interieur : EBACE (280,270)->(440,170)

print("pli interieur sur EBACE : rayon coupe le plan x = 178 + s")
for q in [(280,270),(320,235),(360,210),(400,190),(440,170)]:
    d = rayon(B, eb(*q))[0]
    for s_ in (3.5, 4.5): x = 178 + s_; k = (x - B["pos"][0]) / d[0]; P = B["pos"] + k * d; print("  px", q, "s %.1f H (%.2f %.2f %.2f) hauteur sur la peau %.2f" % (s_, *P, haut(P)[1]))
print("crete du carenage (silhouette du dessus) sur EBACE, plan x = 178")
for q in [(1612,1181.5),(1630,1182),(1650,1182.5),(1670,1182.8),(1690,1183),(1699,1183.3)]:
    d = rayon(B, corrige(q))[0]; k = (178 - B["pos"][0]) / d[0]; P = B["pos"] + k * d; print("  px", q, "H (%.2f %.2f %.2f) hauteur sur la peau %.2f" % (*P, haut(P)[1]))
print("dessous (silhouette du bas) plan x = 178")
for q in [(1605,1318),(1640,1319),(1680,1317),(1700,1316),(1740,1311),(1781,1303),(1820,1293),(1850,1284),(1870,1279)]:
    d = rayon(B, corrige(q))[0]; k = (178 - B["pos"][0]) / d[0]; P = B["pos"] + k * d; print("  px", q, "H (%.2f %.2f %.2f)" % tuple(P))
print("fente et vis de queue, bord de mastic cote bout d'aile")
for n, q in {"fente haut": (1782,1269), "fente bas": (1779,1303), "vis queue": (1786,1275), "vis peau": (1787,1260), "pointe": (1882,1276), "bout boudin": (1634,1240)}.items():
    P = coupe(B, [corrige(q)], dans_aile, 200, 420)[0]; d = rayon(B, corrige(q))[0]; k = (181 - B["pos"][0]) / d[0]; Z = B["pos"] + k * d; print("  ", n, "sur la peau", P.round(2), "plan x=181", Z.round(2))
