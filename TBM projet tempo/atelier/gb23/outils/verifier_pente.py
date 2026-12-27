# -*- coding: utf-8 -*-
"""Contrôle du sol en pente dans les fichiers finis (après apres_export.py ; numpy seul, lecture seule) : chariot monté, descendu, penché, câble branché.
La fiche ne doit pas bouger d'un dixième de millimètre dans la prise ; les roues doivent monter de H + R - T, H - R - T et H + T ; la fin du câble doit suivre la fiche ; garde au sol du câble et étirement du maillage donnés.
    FAMILLE=gb23 python verifier_pente.py <dossier model>        code 1 si un contrôle échoue"""
import sys, os, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "commun"))
import chemin, famille as FA, mouv_gb23_cable as C, comportements_gb23 as CG, cotes_gb23 as GG
import numpy as np
from verifier_export import G
from os_au_repos import trs

IN = .0254; DUREE = 10 / 3; mal = 0; CS = CG.COURSE_SOL; S = np.diag([IN, IN, IN, 1.0]); PL = S @ np.asarray(FA.MODELES["TBM960_GROUPE_PARC"]["place"], float) @ np.linalg.inv(S); LIM = dict(CG.SOL_MAX)


def dit(ok, t):
    global mal; mal += not ok; print("  %-6s %s" % ("ok" if ok else "ECHEC", t))


def mondes(g, temps):
    """temps : {animation: part de 0 à 100}"""
    L = [dict(n) for n in g.N]
    for a in g.j.get("animations", []):
        if a["name"] not in temps: continue
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]; T, V = g.acc(s["input"])[:, 0], g.acc(s["output"]).astype(float); t = temps[a["name"]] / 100 * T[-1]; k = int(np.clip(np.searchsorted(T, t + 1e-9, "right") - 1, 0, len(T) - 1)); q = min(k + 1, len(T) - 1); f = 0 if q == k else float(np.clip((t - T[k]) / (T[q] - T[k]), 0, 1)); ch = c["target"]["path"]; b = -V[q] if ch == "rotation" and V[k] @ V[q] < 0 else V[q]; v = V[k] * (1 - f) + b * f; L[c["target"]["node"]][ch] = v / np.linalg.norm(v) if ch == "rotation" else v
    M = {}
    def va(i):
        if i not in M: M[i] = va(g.par[i]) @ trs(L[i]) if i in g.par else trs(L[i])
        return M[i]
    return [va(i) for i in range(len(g.N))]


def parts(H, R, T, porte):
    """mêmes conversions que les comportements ; H, R, T en pouces"""
    r, t = np.degrees(R / CG.VOIE), np.degrees(T / CG.BRAS); p = lambda x, b: 50 + 50 * x / b; return {"GPU_SOL_HAUTEUR": p(H, CS["HAUTEUR"]), "GPU_SOL_ROULIS": p(r, CS["ROULIS"]), "GPU_SOL_TANGAGE": p(t, CS["TANGAGE"]), "GPU_SOL_CABLE_HAUTEUR": p(H * porte, CS["HAUTEUR"]), "GPU_SOL_CABLE_ROULIS": p(r * porte, CS["ROULIS"]), "GPU_SOL_CABLE_TANGAGE": p(t * porte, CS["TANGAGE"])}


def controle(dossier):
    CAS = [(-CG.AU_REPOS, 0, 0)] + [(h, r * LIM["R"], t * LIM["T"]) for h in (-LIM["H"], 0, LIM["H"]) for r in (-1, 0, 1) for t in (-1, 0, 1)]
    for f in sorted(glob.glob(os.path.join(dossier, "TBM960_GROUPE_PARC_LOD*.gltf"))):
        g = G(f); print(os.path.basename(f)); W0 = mondes(g, {"GPU_CABLE": 100}); fi, der, ch = g.id.get("FICHE"), g.id.get("CABLE_23"), g.id["CHARIOT"]; e = [0.0, 0.0, 0.0]; bas = []; etire = [1.0, 1.0]; plat = mondes(g, parts(0, 0, 0, 1)); repos = mondes(g, {})
        dit(max(np.abs(a - b).max() for a, b in zip(plat, repos)) < 2e-6, "image du milieu : tout est à la place de repos")
        peau = next((i for i, n in enumerate(g.N) if "skin" in n), None)

        def peau_(W):
            s = g.j["skins"][g.N[peau]["skin"]]; B = g.acc(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); m = np.array([W[o] @ b for o, b in zip(s["joints"], B)]); X, T, n = [], [], 0
            for p in g.j["meshes"][g.N[peau]["mesh"]]["primitives"]: a = p["attributes"]; P = g.acc(a["POSITION"]).astype(float); w, jt = g.acc(a["WEIGHTS_0"]).astype(float), g.acc(a["JOINTS_0"]).astype(int); h = np.c_[P, np.ones(len(P))]; X.append(sum(w[:, r:r + 1] * np.einsum("nij,nj->ni", m[jt[:, r]], h) for r in range(4))[:, :3]); T.append(g.acc(p["indices"])[:, 0].astype(int).reshape(-1, 3) + n); n += len(P)
            return np.vstack(X), np.vstack(T)
        if peau is not None: X0, T0 = peau_(W0); E0 = np.linalg.norm(X0[T0] - X0[np.roll(T0, 1, 1)], axis=2)
        for H, R, T in CAS:
            W = mondes(g, dict(parts(H, R, T, 1), GPU_CABLE=100)); A = W[ch] @ np.linalg.inv(W0[ch])
            if fi is not None: e[0] = max(e[0], float(np.linalg.norm(W[fi][:3, 3] - W0[fi][:3, 3])), .3 * float(np.abs(W[fi][:3, :3] - W0[fi][:3, :3]).max()))
            if der is not None: e[1] = max(e[1], float(np.linalg.norm(W[der][:3, 3] - W0[der][:3, 3])))
            for x, a, v in ((CG.VOIE, CG.BRAS_AR, H + R - T), (-CG.VOIE, CG.BRAS_AR, H - R - T), (0, CG.BRAS_AV, H + T)): p = PL @ np.r_[np.array([x, 0, a]) * IN, 1]; e[2] = max(e[2], abs(float((A @ p)[1] - p[1]) / IN - v))
            if peau is not None:
                X, _ = peau_(W); Y = X @ np.linalg.inv(W[ch])[:3, :3].T + np.linalg.inv(W[ch])[:3, 3]; bas.append((float(Y[:, 1].min()) * 1000, (round(H, 2), round(R, 2), round(T, 2)))); E = np.linalg.norm(X[T0] - X[np.roll(T0, 1, 1)], axis=2); q = E[E0 > .004] / E0[E0 > .004]; etire = [min(etire[0], float(q.min())), max(etire[1], float(q.max()))]
        if fi is not None: dit(e[0] < 1e-4, "%d pentes, câble branché : la fiche bouge de %.3f mm au plus dans la prise" % (len(CAS), e[0] * 1000))
        if der is not None: dit(e[1] < 1e-4, "fin du câble : %.3f mm au plus" % (e[1] * 1000)); print("         garde du câble au-dessus du plan des roues : %.0f mm au plus bas, pente %s ; à plat %.0f mm ; côtés des mailles de %.2f à %.2f fois leur longueur" % (*min(bas), bas[0][0], *etire))
        dit(e[2] < .06, "hauteur sous les trois roues : écart %.3f po au plus" % e[2])
    print("RESULTAT :", "le sol en pente est conforme" if not mal else "%d contrôles ont échoué" % mal); sys.exit(1 if mal else 0)


if __name__ == "__main__": controle(sys.argv[1])
