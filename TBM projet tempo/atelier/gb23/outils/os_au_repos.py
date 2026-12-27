# -*- coding: utf-8 -*-
"""Après l'export : la position de repos de chaque os du câble redevient sa position de liaison.
Le jeu déforme un maillage à os à partir de la position de repos des nœuds, pas des matrices inverseBindMatrices (vu dans le jeu le 24/12/2026 : câble de l'ancien groupe coupé en deux). L'exporteur, lui, écrit au repos la pose de l'image 0 (câble rangé) alors que le maillage est lié câble branché.
Seul le .gltf change ; les clés de GPU_CABLE restent, l'image 0 donne donc toujours la forme rangée. Sans effet si c'est déjà fait.
    FAMILLE=gb23 python os_au_repos.py <dossier model>"""
import sys, os, glob, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "commun"))
import chemin
import numpy as np
from verifier_export import G


def quat(R):
    """rotation -> quaternion (x, y, z, w)"""
    t = np.trace(R); i = int(np.argmax([t, R[0, 0], R[1, 1], R[2, 2]])); q = np.empty(4)
    if i == 0: q[:] = R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1], 1 + t
    else: a = i - 1; b, c = (a + 1) % 3, (a + 2) % 3; q[a] = 1 + R[a, a] - R[b, b] - R[c, c]; q[b] = R[b, a] + R[a, b]; q[c] = R[c, a] + R[a, c]; q[3] = R[c, b] - R[b, c]
    return q / np.linalg.norm(q)


def trs(n):
    x, y, z, w = n.get("rotation", (0, 0, 0, 1)); M = np.eye(4); M[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]; M[:3, :3] *= np.array(n.get("scale", (1, 1, 1)), float); M[:3, 3] = n.get("translation", (0, 0, 0)); return M


def mondes(g): 
    M = {}
    def va(i):
        if i not in M: M[i] = va(g.par[i]) @ trs(g.N[i]) if i in g.par else trs(g.N[i])
        return M[i]
    return [va(i) for i in range(len(g.N))]


def pose(f):
    g = G(f); W = mondes(g); n = 0; NW = {}
    for k, s in enumerate(g.j.get("skins", [])):
        p = next(i for i, x in enumerate(g.N) if x.get("skin") == k); I = g.acc(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        for o, b in zip(s["joints"], I): NW[o] = W[p] @ np.linalg.inv(b)
    for o, M in NW.items():
        assert g.par[o] not in NW, "os enfant d'un os : ordre à revoir"
        L = np.linalg.inv(W[g.par[o]]) @ M; e = np.linalg.norm(L[:3, :3], axis=0); assert np.allclose(e, 1, atol=1e-4), e
        x = dict(translation=[float(v) for v in L[:3, 3]], rotation=[float(v) for v in quat(L[:3, :3] / e)]); v = g.j["nodes"][o]
        if np.abs(np.array(v.get("translation", [0, 0, 0])) - x["translation"]).max() > 1e-6 or 1 - abs(np.dot(v.get("rotation", [0, 0, 0, 1]), x["rotation"])) > 1e-9: v.update(x); n += 1
    if n: json.dump(g.j, open(f, "w", encoding="utf-8"), indent=1)
    return n, len(NW)


if __name__ == "__main__":
    for f in sorted(glob.glob(os.path.join(sys.argv[1], "TBM960_GROUPE_PARC_LOD*.gltf"))): n, t = pose(f); print("%-32s %d os, %d remis à leur position de liaison" % (os.path.basename(f), t, n))
