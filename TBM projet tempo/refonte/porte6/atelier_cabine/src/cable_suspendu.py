# -*- coding: utf-8 -*-
"""Groupe de parc : cable suspendu entre le chariot et l'avion, et chariot reglable en pente.
Les parkings du simulateur ne sont pas plats : un cable pose sur un plan s'enfonce de 2 a 9 cm (captures du 23/12/2026). Ici il pend entre sa sortie et la prise, son point bas a 18 cm.
Les formes viennent d'un calcul d'equilibre (essai_2312/cable/etats.py) rangees dans cable_suspendu.npz. Le maillage est celui de l'export, raccourci sous une frette ; les textures ne changent pas.
Le chariot se pose sur un sol en pente : trois noeuds au-dessus de lui, animations GPU_SOL_HAUTEUR (-5,25 a +5,25 pouces), GPU_SOL_ROULIS (-6 a +6 degres, + = cote gauche leve) et GPU_SOL_TANGAGE (-5 a +5, + = avant leve).
La partie fixe du cable pivote autour de sa jonction pour suivre la sortie du chariot : GPU_SOL_CABLE (-8 a +8 degres). Les quatre commandes sont calculees par comportements_gpu.py a partir de la hauteur voulue a chaque roue.
Sans effet si c'est deja fait.   python cable_suspendu.py <dossier des modeles>"""
import json, os, sys
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__)); IN = .0254; DUREE = 10 / 3; HAUTEUR, ROULIS, TANGAGE, PIVOT = 5.25, 6.0, 5.0, 8.0; CENTRE = np.array([0, 0, -39.45])   # CENTRE : milieu des quatre roues, au sol
_A = next((a for a in (os.path.join(ICI, *[".."] * k, "atelier") for k in (2, 3)) if os.path.isdir(os.path.join(a, "gpu"))), ""); sys.path[:0] = [ICI] + [os.path.join(_A, d) for d in ("gpu", "commun")]      # le meme atelier sert a l'avion et a sa copie de travail; os.environ.setdefault("FAMILLE", "gpu")
from gltf_np import Modele
import mouv_gpu_cable as C


def cadres(X, n0=None):
    """tangente, normale (vers le brin A) et binormale le long d'une courbe ; normale horizontale si n0 est absent, sinon transportee sans torsion depuis n0"""
    T = np.gradient(X, axis=0); T[0], T[-1] = X[1] - X[0], X[-1] - X[-2]; T /= np.linalg.norm(T, axis=1)[:, None]
    N = C.cotes_a_plat(T) if n0 is None else C.sans_torsion(X, T, n0); return T, N, np.cross(T, N)


def quat(R):
    q = C._quat(R); return np.array([q[1], q[2], q[3], q[0]])                         # ordre glTF


def suite(Q):
    Q = [q for q in Q]
    for i in range(1, len(Q)): Q[i] = Q[i] if Q[i] @ Q[i - 1] >= 0 else -Q[i]
    return np.array(Q)


D = np.load(os.path.join(ICI, "cable_suspendu.npz")); V, K, h, TJ = D["V"], D["K"], float(D["h"]), D["TJ"]; J = K[0, 0]; LS = C.S_OS[-1]
SO = C.PAS * np.arange(len(C.FIXE)); LO = SO[-1]; LN = h * (len(D["FIXE"]) - 1)
# ancienne partie fixe, echantillonnee finement, prolongee tout droit a la bouche et a la jonction
_u = np.arange(-4, LO + 4.001, .05); _D = C.pentes(C.FIXE, SO, C.DIR_SORTIE, C.T_JONCTION); XO = C.courbe(C.FIXE, SO, _D, np.clip(_u, 0, LO)) + np.where(_u < 0, _u, 0)[:, None] * C.DIR_SORTIE + np.where(_u > LO, _u - LO, 0)[:, None] * C.T_JONCTION; TO, NO, BO = cadres(XO)
# nouvelle partie fixe ; la torsion qui reste est etalee sur la longueur
_w = np.arange(-4, LN + 4.001, .05); _s = h * np.arange(len(D["FIXE"])); _E = C.pentes(D["FIXE"], _s, C.DIR_SORTIE, TJ); XN = C.courbe(D["FIXE"], _s, _E, np.clip(_w, 0, LN)) + np.where(_w < 0, _w, 0)[:, None] * C.DIR_SORTIE + np.where(_w > LN, _w - LN, 0)[:, None] * TJ
TN, NN, BN = cadres(XN, C.cotes_a_plat(C.DIR_SORTIE)); _p = C.cotes_a_plat(TJ); _a = np.arctan2(np.cross(NN[-1], _p) @ TN[-1], NN[-1] @ _p); _t = np.clip(_w / LN, 0, 1); _t = _a * _t * _t * (3 - 2 * _t); NN = np.array([C.tourne(n, t, a) for n, t, a in zip(NN, TN, _t)]); BN = np.cross(TN, NN)


def nouvelle_fiche():
    """trajet de la fiche depuis sa nouvelle place au sol : memes formules que mouv_gpu_cable, constantes remplacees le temps du calcul"""
    vieux = {k: getattr(C, k) for k in ("SORTIE_SOL", "CAP_SOL", "R_SOL", "_q0", "_q1", "_o")}; c = D["CAP"]; C.SORTIE_SOL, C.CAP_SOL = D["E0"], c; C.R_SOL = np.stack([np.cross(c, [0, 1, 0]), np.cross(-c, np.cross(c, [0, 1, 0])), -c], 1); C._q0 = C._quat(C.R_SOL); q = C._quat(C.R_PRISE); C._q1 = q if C._q0 @ q > 0 else -q; C._o = float(np.arccos(min(1., C._q0 @ C._q1)))
    F = np.array([C.fiche(v) for v in V])
    for k, x in vieux.items(): setattr(C, k, x)
    return F


FI = nouvelle_fiche()


def os_nouveaux():
    """[etat][os] : reperes, meme convention que mouv_gpu_cable.os_ ; la paire de brins est a plat a la jonction et dans le plan des douilles a la fiche"""
    s = h * np.arange(K.shape[1]); s = s * LS / s[-1]; L, S0, prec = [], [], 0.0
    for X in K: b = np.nonzero(X[:, 1] < 1.16)[0]; S0.append(s[b[-1]] if len(b) else 0.0)
    S0 = np.convolve(np.r_[[S0[0]] * 8, S0, [S0[-1]] * 8], np.ones(17) / 17, "valid")
    for X, F, s0 in zip(K, FI, S0):
        T = np.gradient(X, axis=0); T[0], T[-1] = TJ, -F[:3, 2]; T /= np.linalg.norm(T, axis=1)[:, None]; N = C.sans_torsion(X, T, C.cotes_a_plat(TJ)); x = F[:3, 0]; a = np.arctan2(np.cross(N[-1], x) @ T[-1], N[-1] @ x); a = prec + (a - prec + np.pi) % (2 * np.pi) - np.pi; prec = a
        s0 = min(s0, LS - 14); w = np.clip((s - s0) / (LS - 2 - s0), 0, 1); w = w * w * (3 - 2 * w); N = np.array([C.tourne(n, t, a * k) for n, t, k in zip(N, T, w)]); q = [np.array([np.interp(C.S_OS, s, A[:, i]) for i in range(3)]).T for A in (X, T, N)]; O = []
        for p, t, n in zip(*q): t = t / np.linalg.norm(t); n = n - (n @ t) * t; n /= np.linalg.norm(n); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = n, np.cross(t, n), t, p; O.append(M)
        O[-1] = F @ C._FS @ C.OS_SOL[-1]; L.append(O)
    return np.array(L)


OS = os_nouveaux()


def ilots(X, I):
    u, inv = np.unique(np.round(X, 4), axis=0, return_inverse=True); Q = inv.reshape(-1)[I]; p = np.arange(len(u))
    while True:
        q = p.copy(); np.minimum.at(q, Q.ravel(), np.repeat(p[Q].min(1), 3)); q = q[q]
        if (q == p).all(): return p[Q[:, 0]]
        p = q


def coupe(A, garde_avant, c):
    """triangles (n, 3, attributs), abscisse en premiere colonne ; garde le cote s < c ou s > c, coupe net"""
    out = []; g = lambda s: s <= c if garde_avant else s >= c
    for t in A:
        ok = g(t[:, 0]); n = ok.sum()
        if n == 3: out.append(t)
        elif n:
            P = []
            for i in range(3):
                a, b = t[i], t[(i + 1) % 3]
                if g(a[0]): P.append(a)
                if g(a[0]) != g(b[0]): k = (c - a[0]) / (b[0] - a[0]); P.append(a + k * (b - a))
            out += [np.array([P[0], P[i], P[i + 1]]) for i in range(1, len(P) - 1)]
    return np.array(out).reshape(-1, 3, A.shape[2])


def raccourcit(X, N, U, I):
    """maillage de la partie fixe, pouces, repere du chariot : chaque sommet garde sa place dans la section, la courbe change et le milieu est retire"""
    k = np.array([np.argmin(((XO - x) ** 2).sum(1)) for x in X]); ds = ((X - XO[k]) * TO[k]).sum(1); s = _u[k] + ds; r = X - XO[k] - ds[:, None] * TO[k]; loc = np.c_[s, (r * NO[k]).sum(1), (r * BO[k]).sum(1), (N * TO[k]).sum(1), (N * NO[k]).sum(1), (N * BO[k]).sum(1), U]
    g = ilots(X, I); A = loc[I]; ote = LO - LN; petits = {q: (A[g == q][..., 0].min() + A[g == q][..., 0].max()) / 2 for q in np.unique(g) if np.ptp(A[g == q][..., 0]) < 6}; frettes = [c for q, c in petits.items() if np.ptp(A[g == q][..., 1]) > 2.2]; c1 = min(frettes, key=lambda c: abs(c - 37)) if frettes else 37.0; c2 = c1 + ote; B = []
    for q in np.unique(g):
        t = A[g == q].copy()
        if q in petits:
            c = petits[q]
            if c1 + .3 < c < c2 + (1.2 if any(abs(c - f) < .01 for f in frettes) else .3): continue
            t[..., 0] -= ote if c >= c2 else 0; B.append(t)
        else: a = coupe(t, True, c1); b = coupe(t, False, c2); b[..., 0] -= ote; B += [a, b]
    B = np.concatenate([b for b in B if len(b)]).reshape(-1, loc.shape[1]); B, ind = np.unique(np.round(B, 6), axis=0, return_inverse=True); I = ind.reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    s = B[:, 0]; q = lambda Z: np.array([np.interp(s, _w, Z[:, i]) for i in range(3)]).T; t, n, b = (x / np.linalg.norm(x, axis=1)[:, None] for x in (q(TN), q(NN), q(BN))); P = q(XN) + B[:, 1:2] * n + B[:, 2:3] * b; N = B[:, 3:4] * t + B[:, 4:5] * n + B[:, 5:6] * b; return P, N / np.linalg.norm(N, axis=1)[:, None], B[:, 6:8], I, c1, c2


def repos_liaison(m):
    """Le jeu deforme un maillage a os a partir de la position de repos des noeuds, pas des matrices inverseBindMatrices : vu le 24/12/2026, cable coupe en deux entre le chariot et la fiche,
    et la forme calculee ainsi tombait exactement sur la capture (essai_2312/projette_cable.py). Le repos de chaque os redevient donc sa position de liaison ; les cles de l'animation ne changent pas."""
    j = m.j; W = m.mondes(); change = 0; NW = {}
    for k, s in enumerate(j.get("skins", [])):
        porteur = next(i for i, n in enumerate(m.N) if n.get("skin") == k); I = np.asarray(m.lit(s["inverseBindMatrices"]), float).reshape(-1, 4, 4).transpose(0, 2, 1)
        for o, b in zip(s["joints"], I): NW[o] = W[porteur] @ np.linalg.inv(b)
    for o, M in NW.items():
        assert m.parent[o] not in NW, "os enfant d'un os : ordre a revoir"
        L = np.linalg.inv(W[m.parent[o]]) @ M; L[:3, :3] /= np.linalg.norm(L[:3, :3], axis=0); x = {"translation": L[:3, 3].tolist(), "rotation": quat(L[:3, :3]).tolist()}; v = m.N[o]
        if np.abs(np.array(v.get("translation", [0, 0, 0])) - x["translation"]).max() > 1e-6 or 1 - abs(np.dot(v.get("rotation", [0, 0, 0, 1]), x["rotation"])) > 1e-9: v.update(x); change += 1
    return change


def pose(f):
    m = Modele(f); j = m.j; ix = {n["name"]: i for i, n in enumerate(m.N)}
    if "PENTE_SOL" in ix:
        manque = [n for n in m.N if not (n.get("extensions") or {}).get("ASOBO_unique_id")]; os_ = repos_liaison(m)
        if not manque and not os_: return "deja fait"
        for n in manque: n.setdefault("extensions", {})["ASOBO_unique_id"] = {"id": n["name"]}
        open(f + ".neuf", "wb").write(json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode("utf-8")); os.replace(f + ".neuf", f); return "deja fait, %d identifiants ajoutes, %d os remis au repos de liaison" % (len(manque), os_)
    b = bytearray(m.b)

    def range_(x, cible, genre, bornes=False):
        while len(b) % 4: b.append(0)
        j["bufferViews"].append(dict({"buffer": 0, "byteLength": x.nbytes, "byteOffset": len(b)}, **({"target": cible} if cible else {}))); a = {"bufferView": len(j["bufferViews"]) - 1, "componentType": {np.dtype(np.float32): 5126, np.dtype(np.uint32): 5125, np.dtype(np.uint16): 5123}[x.dtype], "count": x.size if genre == "SCALAR" else len(x), "type": genre}
        if bornes: a["min"], a["max"] = np.atleast_1d(x.min(0)).astype(float).tolist(), np.atleast_1d(x.max(0)).astype(float).tolist()
        b.extend(x.tobytes()); j["accessors"].append(a); return len(j["accessors"]) - 1
    dit = []; faits, P0, P1 = [], m.mondes({"GPU_CABLE": 0.0}), m.mondes({"GPU_CABLE": DUREE}); W = m.mondes(); place = W[ix["GROUPE_PARC_PLACE"]]; ip = np.linalg.inv(place)
    # 1. partie fixe
    n = ix["CABLE_FIXE_MESH"]; assert np.allclose(ip @ W[n], np.eye(4), atol=1e-5)
    for p in j["meshes"][m.N[n]["mesh"]]["primitives"]:
        a = p["attributes"]; X, N, U = (m.lit(a[k]).astype(float) for k in ("POSITION", "NORMAL", "TEXCOORD_0")); I = m.lit(p["indices"]).reshape(-1, 3).astype(int); q = len(I); X, N, U, I, c1, c2 = raccourcit(X / IN, N, U, I)
        a.update(POSITION=range_((X * IN).astype(np.float32), 34962, "VEC3", True), NORMAL=range_(N.astype(np.float32), 34962, "VEC3"), TEXCOORD_0=range_(U.astype(np.float32), 34962, "VEC2")); p["indices"] = range_(I.reshape(-1).astype(np.uint16), 34963, "SCALAR"); dit.append("partie fixe %d -> %d triangles, coupee de %.1f a %.1f in, point bas %.1f in" % (q, len(I), c1, c2, X[:, 1].min()))
    # 2. animation GPU_CABLE : os et fiche
    an = next(a for a in j["animations"] if a["name"] == "GPU_CABLE"); t = range_((V * DUREE).astype(np.float32), None, "SCALAR", True)

    def cle(i, chemin, x): an["samplers"].append({"input": t, "interpolation": "LINEAR", "output": range_(x.astype(np.float32), None, "VEC4" if chemin == "rotation" else "VEC3")}); an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": i, "path": chemin}})

    def anime(i, M, Q):
        """M : poses locales par etat"""
        an["channels"] = [c for c in an["channels"] if c["target"]["node"] != i]; T = M[:, :3, 3]; R = suite([quat(x[:3, :3]) for x in M]); cle(i, "translation", T); cle(i, "rotation", R); m.N[i]["translation"], m.N[i]["rotation"] = T[0].tolist(), R[0].tolist(); Q.append(i)
    

    def pouce(M): M = np.array(M); M[..., :3, 3] *= IN; return M
    for k in range(C.NOS):
        q = ix.get("CABLE_%02d" % k)
        if q is None: continue
        par = np.linalg.inv(P0[m.parent[q]]) @ place; Q = np.linalg.inv(pouce(C.OS_SOL[k])) @ ip @ P0[q]; loc = np.einsum("ij,ejk,kl->eil", par, pouce(OS[:, k]), Q)
        ech = np.linalg.norm(loc[0, :3, :3], axis=0); assert np.allclose(ech, 1, atol=1e-3), ech; assert np.allclose(ip @ P1[q], pouce(C.poses(1.0)[k]) @ Q, atol=2e-3), "convention des os"; anime(q, loc, faits)
    if "FICHE" in ix:
        q = ix["FICHE"]; par = np.linalg.inv(P0[m.parent[q]]) @ place; R0 = ip @ P0[q]; anime(q, np.einsum("ij,ejk,kl->eil", par, pouce(np.einsum("eij,jk->eik", FI, C._FS)), R0), faits)
    # 3. sol en pente : hauteur, roulis et tangage du chariot autour du milieu de ses roues ; pivot de la partie fixe du cable autour de la jonction
    N, pere, t3 = j["nodes"], m.N[ix["GROUPE_PARC_PLACE"]], range_(np.array([0, DUREE / 2, DUREE], np.float32), None, "SCALAR", True); JM, CM = J * IN, CENTRE * IN; k = len(N)
    N += [{"name": "PENTE_SOL", "translation": JM.tolist(), "rotation": [0, 0, 0, 1], "children": [k + 1]}, {"name": "PENTE_RETOUR", "translation": (-JM).tolist(), "children": [ix["CABLE_FIXE"]]},
          {"name": "SOL_HAUTEUR", "translation": [0, 0, 0], "children": [k + 3]}, {"name": "SOL_ROULIS", "translation": CM.tolist(), "rotation": [0, 0, 0, 1], "children": [k + 4]}, {"name": "SOL_TANGAGE", "rotation": [0, 0, 0, 1], "children": [k + 5]}, {"name": "SOL_RETOUR", "translation": (-CM).tolist(), "children": [ix["CHARIOT"]]}]
    for n in N[k:]: n["extensions"] = {"ASOBO_unique_id": {"id": n["name"]}}   # exige par le compilateur : sans lui, le modele entier est refuse
    pere["children"] = [c for c in pere["children"] if c not in (ix["CHARIOT"], ix["CABLE_FIXE"])] + [k, k + 2]

    def tour(axe, deg): g = np.radians(np.array([-deg, 0, deg])) / 2; q = np.zeros((3, 4)); q[:, abs(axe) - 1] = np.sign(axe) * np.sin(g); q[:, 3] = np.cos(g); return q
    for nom, n, chemin, x in (("GPU_SOL_CABLE", k, "rotation", tour(3, PIVOT)), ("GPU_SOL_HAUTEUR", k + 2, "translation", np.outer([-HAUTEUR, 0, HAUTEUR], [0, IN, 0])), ("GPU_SOL_ROULIS", k + 3, "rotation", tour(3, ROULIS)), ("GPU_SOL_TANGAGE", k + 4, "rotation", tour(-1, TANGAGE))):
        j["animations"].append({"name": nom, "channels": [{"sampler": 0, "target": {"node": n, "path": chemin}}], "samplers": [{"input": t3, "interpolation": "LINEAR", "output": range_(x.astype(np.float32), None, "VEC3" if chemin == "translation" else "VEC4")}]})
    j["buffers"][0]["byteLength"] = len(b); q1 = os.path.join(os.path.dirname(f), j["buffers"][0]["uri"])
    for q, x in ((q1, bytes(b)), (f, json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))): open(q + ".neuf", "wb").write(x); os.replace(q + ".neuf", q)
    return "%s ; %d pieces mobiles ; %s" % (" ; ".join(dit), len(faits), pose(f))      # le second passage remet les os au repos de liaison


def tout(dossier):
    R = []
    for q in range(8):
        f = os.path.join(dossier, "TBM960_GROUPE_PARC_LOD%d.gltf" % q)
        if os.path.exists(f): R.append("cable suspendu, niveau %d : %s" % (q, pose(f)))
    f = os.path.join(dossier, "TBM960_GROUPE_PARC.xml")
    if os.path.exists(f): R.append("comportements du groupe de parc : " + comportements(dossier, f))
    return R


def comportements(dossier, f):
    """reecrit les comportements avec les noeuds et les animations du modele fini ; seule la partie entre les balises CompileBehaviors change"""
    import comportements_gpu as CG
    m = Modele(os.path.join(dossier, "TBM960_GROUPE_PARC_LOD0.gltf")); t = open(f, encoding="utf-8", newline="").read(); a, b = t.index("\t\t<!-- Réglages communs"), t.index("\t</CompileBehaviors>")
    n = CG.texte("TBM960_GROUPE_PARC", {n["name"] for n in m.N}, {a["name"] for a in m.j["animations"]})
    if "\r\n" in t: n = n.replace("\r\n", "\n").replace("\n", "\r\n")
    if t[a:b] == n: return "a jour"
    open(f + ".neuf", "w", encoding="utf-8", newline="").write(t[:a] + n + t[b:]); os.replace(f + ".neuf", f); return "reecrits"


if __name__ == "__main__": print("\n".join(tout(sys.argv[1])))
