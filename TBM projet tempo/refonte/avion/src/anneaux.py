# -*- coding: utf-8 -*-
"""Anneaux de sommets rajoutes aux niveaux alleges, la ou l'image d'une peinture tourne vite : l'allegement y laisse de longs triangles dont les sommets tombent juste, mais dont l'interieur glisse.
Deux endroits, trouves par la relecture de la livree Raystudio et invisibles en noir uni : le bas du nez du capot (pointe des bandes, niveaux 2 a 4) et le nez de la gouverne de direction (grand R de la derive, niveaux 1 et 2).
Les triangles sont recoupes par des plans fixes ; la forme ne bouge pas, et chaque sommet neuf relit sa place dans l'image sur le niveau 0. Sans effet si c'est deja fait.   python anneaux.py <dossier des modeles>"""
import json, os, sys
import numpy as np
from gltf_np import Modele

PO, LOIN = .0254, 1.5                      # metre par pouce ; au-dela de 1,5 pouce du niveau 0, l'image est seulement interpolee


def image(m, mat):
    t = mat.get("pbrMetallicRoughness", {}).get("baseColorTexture"); 
    if t is None: return None
    x = m.j["textures"][t["index"]]; s = x.get("source"); s = next(iter(x["extensions"].values()))["source"] if s is None else s; return os.path.basename(m.j["images"][s]["uri"].replace("\\", "/"))


def nez_capot(n, im, P, U): c = P.mean(1); return (im == "TBM960_CAPOT_ALBD.png") & (U[..., 1].max(1) < .5) & (U[..., 1].min(1) >= 0) & (c[:, 1] < -8) & (np.abs(c[:, 0]) > 3)
def tole_capot(n, im, P, U): c = P.mean(1); return (im == "TBM960_CAPOT_ALBD.png") & (U[..., 1].max(1) < .5) & (U[..., 1].min(1) >= 0) & (c[:, 1] < 8) & (c[:, 2] > -60)
def gouverne(n, im, P, U): return (im == "TBM960_EMPENNAGE_ALBD.png") & n.startswith("QUEUE_DIRECTION_MESH") & (U[..., 0].min(1) * 4096 > 3080) & (U[..., 0].max(1) * 4096 < 3222) & (U[..., 1].min(1) * 4096 > 3500)


#         modele, niveaux, triangles a couper, triangles de reference au niveau 0, axe (0 x, 1 y, 2 a), plans en pouces
REGLES = (("TBM960_CAPOT", (2, 3, 4), nez_capot, tole_capot, 2, (-13.5, -15., -18.)),
          ("TBM960_EMPENNAGE", (1, 2), gouverne, gouverne, 1, (55.80, 66.00)))


class Reference:
    """place dans l'image du point le plus proche du niveau 0, parmi les triangles qui regardent du meme cote"""
    def __init__(s, P, U):
        s.P, s.U = P.astype(float), U.astype(float); s.A, s.b, s.c = s.P[:, 0], s.P[:, 1] - s.P[:, 0], s.P[:, 2] - s.P[:, 0]
        s.bb, s.bc, s.cc = (s.b ** 2).sum(1), (s.b * s.c).sum(1), (s.c ** 2).sum(1); s.d = np.maximum(s.bb * s.cc - s.bc ** 2, 1e-12); s.N = np.cross(s.b, s.c); s.N /= np.linalg.norm(s.N, axis=1)[:, None] + 1e-12

    def __call__(s, p, n):
        g = p - s.A; h, k = (g * s.b).sum(1), (g * s.c).sum(1); v, w = (s.cc * h - s.bc * k) / s.d, (s.bb * k - s.bc * h) / s.d; W = np.clip(np.stack([1 - v - w, v, w], 1), 0, 1); W /= W.sum(1)[:, None]
        d = np.linalg.norm(np.einsum("tk,tkc->tc", W, s.P) - p, axis=1) + 100 * ((s.N @ n) < .3); j = d.argmin(); return d[j], W[j] @ s.U[j]


def recoupe(A, I, M, choix, ref, axe, val):
    """A : attributs {nom: tableau}, I : triangles, M : matrice du noeud. Coupe par le plan axe = val les triangles choisis ; rend le nombre de triangles en plus et le plus grand ecart au niveau 0"""
    X = (A["POSITION"].astype(float) @ M[:3, :3].T + M[:3, 3]) / PO; T = X[I]; z = choix(T, A["TEXCOORD_0"][I].astype(float)); D = X[:, axe] - val; S = np.where(np.abs(D) < 1e-3, 0, np.sign(D)); s = S[I]; z &= (s > 0).any(1) & (s < 0).any(1); K = np.nonzero(z)[0]
    if not len(K): return I, 0, 0.
    neufs, L, F, ecart = {}, {k: [] for k in A}, [], 0.
    for t in K:
        n = np.cross(T[t, 1] - T[t, 0], T[t, 2] - T[t, 0]); n /= np.linalg.norm(n) + 1e-12; poly = []
        for i in range(3):
            a, b = int(I[t, i]), int(I[t, (i + 1) % 3]); poly.append((a, S[a]))
            if S[a] * S[b] < 0:
                c = (min(a, b), max(a, b))
                if c not in neufs:
                    x = D[c[0]] / (D[c[0]] - D[c[1]]); neufs[c] = len(X) + len(neufs); q = X[c[0]] + x * (X[c[1]] - X[c[0]]); d, uv = ref(q, n)
                    for k, v in A.items():
                        w = v[c[0]].astype(float) + x * (v[c[1]].astype(float) - v[c[0]].astype(float))
                        if k == "NORMAL": w /= np.linalg.norm(w) + 1e-12
                        if k == "TANGENT": w[:3] /= np.linalg.norm(w[:3]) + 1e-12; w[3] = v[c[0]][3]
                        if k == "TEXCOORD_0" and d < LOIN: ecart = max(ecart, d); w = uv
                        L[k].append(w)
                poly.append((neufs[c], 0))
        for g in (1, -1):
            f = [q for q, e in poly if e * g >= 0]; F += [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)]
    for k in A: A[k] = np.concatenate([A[k], np.asarray(L[k], float).astype(A[k].dtype)])
    J = np.concatenate([np.delete(I, K, 0), np.asarray(F, I.dtype)]); return J, len(J) - len(I), ecart


def ecrit(f, m, vues):
    """reecrit le modele ; vues : {numero de bufferView: nouveau contenu}"""
    j = m.j; b = bytearray()
    for i, v in enumerate(j["bufferViews"]):
        x = vues.get(i, m.b[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])
        while len(b) % 4: b.append(0)
        v["byteOffset"], v["byteLength"] = len(b), len(x); b.extend(x)
    while len(b) % 4: b.append(0)
    j["buffers"][0]["byteLength"] = len(b); q = os.path.join(os.path.dirname(f), j["buffers"][0]["uri"])
    for p, t in ((q, bytes(b)), (f, json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))): open(p + ".neuf", "wb").write(t); os.replace(p + ".neuf", p)


def pose(f, f0, choix, reference, axe, plans):
    m = Modele(f); W = m.mondes(); vues, plus, loin = {}, 0, 0.; R = None; usage = {}
    for a in m.j["accessors"]: usage[a["bufferView"]] = usage.get(a["bufferView"], 0) + 1
    for i, n in enumerate(m.N):
        if "mesh" not in n or "skin" in n: continue
        for p in m.j["meshes"][n["mesh"]]["primitives"]:
            im = image(m, m.j["materials"][p["material"]]) if "material" in p else None; C = lambda T, U: choix(n["name"], im, T, U)
            if "TEXCOORD_0" not in p["attributes"]: continue
            A = {k: np.asarray(m.lit(a)) for k, a in p["attributes"].items()}; I = np.asarray(m.lit(p["indices"])).reshape(-1, 3).astype(np.int64); I0 = len(I); touche = False
            for v in plans:
                if R is None:
                    z = Modele(f0); P0, U0 = [], []
                    for nom, (i0, k0), mt, X, J in z.morceaux():
                        a = z.j["meshes"][z.N[i0]["mesh"]]["primitives"][k0]["attributes"]
                        if "TEXCOORD_0" not in a or not len(J): continue
                        T, U = X[J] / PO, np.asarray(z.lit(a["TEXCOORD_0"]))[J]; q = reference(nom, image(z, mt), T, U)
                        if np.any(q): P0.append(T[q]); U0.append(U[q])
                    if not P0: return "zone absente du niveau 0 (planche redecoupee) : rien a recouper"      # 25/12 : nouvel empennage, glissement mesure par raccords/outils/glisse_uv.py : 3,5 texels au plus pour 99 % des points
                    R = Reference(np.concatenate(P0), np.concatenate(U0))
                I, k, d = recoupe(A, I, W[i], C, R, axe, v); plus += k; loin = max(loin, d); touche |= k > 0
            if not touche: continue
            assert sum(x.get("mesh") == n["mesh"] for x in m.N) == 1, "maillage partage : " + n["name"]
            for k, a in list(p["attributes"].items()) + [(None, p["indices"])]:
                c = m.j["accessors"][a]; assert usage[c["bufferView"]] == 1 and not c.get("byteOffset") and "sparse" not in c, "vue partagee"
                if k is None: x = I.reshape(-1).astype(np.uint16 if c["componentType"] == 5123 and len(A["POSITION"]) < 65535 else np.uint32); c["componentType"] = 5123 if x.dtype == np.uint16 else 5125
                else: x = A[k]
                c["count"] = len(x); vues[c["bufferView"]] = x.tobytes()
                if "min" in c: y = x.reshape(len(x), -1); c["min"], c["max"] = [float(q) if k else int(q) for q in y.min(0)], [float(q) if k else int(q) for q in y.max(0)]
    if not vues: return "deja fait"
    ecrit(f, m, vues); return "%d triangles de plus, niveau 0 a %.2f pouce au plus" % (plus, loin)


def tout(dossier):
    r = []
    for nom, niveaux, choix, reference, axe, plans in REGLES:
        f0 = os.path.join(dossier, nom + "_LOD0.gltf")
        for k in niveaux:
            f = os.path.join(dossier, "%s_LOD%d.gltf" % (nom, k))
            if os.path.exists(f) and os.path.exists(f0): r.append("%s niveau %d : %s" % (nom, k, pose(f, f0, choix, reference, axe, plans)))
    return r


if __name__ == "__main__": print("\n".join(tout(sys.argv[1])))
