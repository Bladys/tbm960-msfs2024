"""glisse_uv.py <dossier model> <modele> <noeud debut> <image> [niveaux] : ecart d'image (texels de 4096) entre un niveau allege et le niveau 0, au point le plus proche regardant du meme cote"""
import sys, os, numpy as np
sys.path.insert(0, "refonte/avion/src"); import anneaux as N; from gltf_np import Modele
D, M, G, IM = sys.argv[1:5]
def lit(f):
    z = Modele(f); P, U = [], []
    for nom, (i0, k0), mt, X, J in z.morceaux():
        a = z.j["meshes"][z.N[i0]["mesh"]]["primitives"][k0]["attributes"]
        if "TEXCOORD_0" in a and len(J) and nom.startswith(G) and N.image(z, mt) == IM: P.append(X[J] / N.PO); U.append(np.asarray(z.lit(a["TEXCOORD_0"]))[J])
    return np.concatenate(P), np.concatenate(U)
P0, U0 = lit("%s/%s_LOD0.gltf" % (D, M)); R = N.Reference(P0, U0); h = np.random.default_rng(1)
for q in (sys.argv[5] if len(sys.argv) > 5 else "1,2").split(","):
    P, U = lit("%s/%s_LOD%s.gltf" % (D, M, q)); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); s = np.linalg.norm(n, axis=1); k = h.choice(len(P), 2500, p=s / s.sum()); w = h.dirichlet([1, 1, 1], 2500); E, X = [], []
    for t, b in zip(k, w): p = b @ P[t]; d, u = R(p, n[t] / s[t]); E.append((d, *(np.abs(b @ U[t] - u) * 4096))); X.append(p)
    E, X = np.array(E), np.array(X); e = E[:, 1:].max(1); ok = E[:, 0] < .5; print("niveau", q, "triangles", len(P), "points compares", ok.sum(), "ecart texels median %.1f  90%% %.1f  99%% %.1f  max %.1f" % (np.median(e[ok]), *np.percentile(e[ok], [90, 99]), e[ok].max()))
    m = ok & (e > 12); 
    if m.any(): print("   points a plus de 12 texels :", m.sum(), "boite", X[m].min(0).round(1), X[m].max(0).round(1))
