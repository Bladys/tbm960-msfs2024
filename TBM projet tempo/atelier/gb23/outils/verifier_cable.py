# -*- coding: utf-8 -*-
"""Contrôle du câble à os dans les fichiers exportés (numpy seul, lecture seule). Pour chaque niveau :
  1. repos = liaison : inverse(nœud du maillage) x os au repos x inverseBindMatrix = identité à 1e-3 près (convention du projet, repos_os.py, éprouvée dans le jeu) ; l'écart « os x inverseBindMatrix » seul, qui vaut la matrice de placement du chariot, est donné aussi ;
  2. chaque os a une clé de place et de rotation à l'image 0 de GPU_CABLE ;
  3. à l'image 0, le maillage a la forme rangée, et à la dernière la forme branchée, calculées par mouv_gb23_cable ;
  4. la fin du câble reste sur la fiche à toutes les images.
    FAMILLE=gb23 python verifier_cable.py <dossier model>        code 1 si un contrôle échoue"""
import sys, os, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "commun"))
import chemin, famille as FA, mouvement as K, articulation as AF, mouv_gb23_cable as C
import numpy as np
from verifier_export import G
from os_au_repos import trs

IN = .0254; S = np.diag([IN, IN, IN, 1.0]); PL = S @ np.asarray(FA.MODELES["TBM960_GROUPE_PARC"]["place"], float) @ np.linalg.inv(S); mal = 0


def dit(ok, t):
    global mal; mal += not ok; print("  %-6s %s" % ("ok" if ok else "ECHEC", t))


def canal(g, nom):
    return {(c["target"]["node"], c["target"]["path"]): (g.acc(a["samplers"][c["sampler"]]["input"])[:, 0], g.acc(a["samplers"][c["sampler"]]["output"]).astype(float)) for a in g.j.get("animations", []) if a["name"] == nom for c in a["channels"]}


def mondes(g, cles=None, t=0.0):
    L = [dict(n) for n in g.N]
    for (i, ch), (T, V) in (cles or {}).items():
        k = int(np.clip(np.searchsorted(T, t + 1e-6, "right") - 1, 0, len(T) - 1)); q = min(k + 1, len(T) - 1); f = 0 if q == k else float(np.clip((t - T[k]) / (T[q] - T[k]), 0, 1)); b = -V[q] if ch == "rotation" and V[k] @ V[q] < 0 else V[q]; v = V[k] * (1 - f) + b * f; L[i][ch] = v / np.linalg.norm(v) if ch == "rotation" else v
    M = {}
    def va(i):
        if i not in M: M[i] = va(g.par[i]) @ trs(L[i]) if i in g.par else trs(L[i])
        return M[i]
    return [va(i) for i in range(len(g.N))]


for f in sorted(glob.glob(os.path.join(sys.argv[1], "TBM960_GROUPE_PARC_LOD*.gltf"))):
    g = G(f); print(os.path.basename(f)); W = mondes(g); A = canal(g, "GPU_CABLE"); peaux = [i for i, n in enumerate(g.N) if "skin" in n]
    if not peaux: print("  pas de câble à os à ce niveau ; nœuds animés par GPU_CABLE : %s" % sorted({g.N[i]["name"] for i, _ in A})); continue
    for i in peaux:
        s = g.j["skins"][g.N[i]["skin"]]; B = g.acc(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); J = s["joints"]; Z = np.linalg.inv(W[i]); E = np.array([Z @ W[o] @ b for o, b in zip(J, B)]); D = np.array([W[o] @ b for o, b in zip(J, B)])
        dit(np.abs(E - np.eye(4)).max() < 1e-3, "%s : %d os, repos = liaison, écart maximal des matrices %.1e (os x liaison = placement du chariot à %.1e près)" % (g.N[i]["name"], len(J), np.abs(E - np.eye(4)).max(), np.abs(D - PL).max()))
        sans = [g.N[o]["name"] for o in J if (o, "translation") not in A or (o, "rotation") not in A]; dit(not sans, "clés de place et de rotation sur chaque os %s" % (sans or "")); t0 = max((A[o, c][0][0] for o in J for c in ("translation", "rotation") if (o, c) in A), default=9); dit(t0 < 1e-6, "première clé à l'image %.2f" % (30 * t0))
        for img, v in ((0, 0.0), (AF.ANIMS["cable"][1], 1.0)):
            Q = mondes(g, A, img / 30.0); m = np.array([Q[o] @ b for o, b in zip(J, B)]); pire = 0.0; n = 0
            for p in g.j["meshes"][g.N[i]["mesh"]]["primitives"]:
                a = p["attributes"]; P = g.acc(a["POSITION"]).astype(float); w, jt = g.acc(a["WEIGHTS_0"]).astype(float), g.acc(a["JOINTS_0"]).astype(int); h = np.c_[P, np.ones(len(P))]; x = sum(w[:, r:r + 1] * np.einsum("nij,nj->ni", m[jt[:, r]], h) for r in range(4))[:, :3]; att = K.deforme("CABLE", v, P / IN, AF.etat(cable=v)) * IN @ PL[:3, :3].T + PL[:3, 3]; pire = max(pire, float(np.linalg.norm(x - att, axis=1).max())); n += len(P)
            dit(pire < 2e-3, "image %d (%s) : %d sommets à %.2f mm au plus de la forme calculée" % (img, "câble rangé" if v == 0 else "câble branché", n, pire * 1000))
        fi = g.id.get("FICHE"); d = 0.0
        for img in range(0, AF.ANIMS["cable"][1] + 1, 2):
            Q = mondes(g, A, img / 30.0)
            v = img / AF.ANIMS["cable"][1]; bout = (S @ C.poses(v)[-1] @ np.linalg.inv(S)); vrai = PL @ bout; os_ = Q[J[-1]] @ B[-1] @ (S @ C.poses(1.0)[-1] @ np.linalg.inv(S)); d = max(d, float(np.linalg.norm(os_[:3, 3] - vrai[:3, 3])))
            if fi is not None: H = np.linalg.inv(W[i]) @ Q[fi] @ np.linalg.inv(np.linalg.inv(W[i]) @ W[fi]); d = max(d, float(np.linalg.norm((PL @ H @ S @ np.r_[C.FICHE_REPOS[:3, 3] + C.LF * C.FICHE_REPOS[:3, 2], 1])[:3] - vrai[:3, 3])))
        dit(d < 1.5e-3, "fin du câble et fiche ensemble à toutes les images : écart %.2f mm" % (d * 1000))
print("RESULTAT :", "le câble est conforme" if not mal else "%d contrôles ont échoué" % mal); sys.exit(1 if mal else 0)
