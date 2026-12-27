# -*- coding: utf-8 -*-
"""Pose du support : une place (centre de la tablette, cap, tangage, socle des ventouses) donne la matrice de chaque groupe de pieces, du fichier de l'utilisateur vers le repere des modeles (x gauche, y haut, z avant)."""
import os, pickle
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); B = pickle.load(open(os.path.join(ICI, "..", "travail", "brut.pkl"), "rb")); O = B["objets"]; REP = {k: np.array(r["monde"]) for k, r in B["reperes"].items()}; PAR = {k: r["parent"] for k, r in B["reperes"].items()}
J1b, J2b, W = REP["JOINT_01 | Window ball"][:3, 3], REP["JOINT_02 | Tablet angle"][:3, 3], REP["M_WINDOW | contact plane"]; BRAS, ROT1, ROT2 = [float(np.linalg.norm(v)) for v in (J2b - J1b, J1b - W[:3, 3], J2b)]; EXT = REP["M_EXTENSION | locking bar"]
BOUT1 = [k for k in O if k.startswith("M_Window end")]; BOUT2 = [k for k in O if k.startswith("M_Cradle end")]
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def groupe(k):
    """V base sur la vitre, V1 levier haut, V2 levier bas, A bras, M molette, E1 / E2 coquilles des rotules, C berceau, G griffes du haut, T tablette"""
    if k in BOUT1: return "E1"
    if k in BOUT2: return "E2"
    n = O[k]["parent"]
    while n in O: n = O[n]["parent"]
    return {"M_WINDOW | contact plane": "V", "JOINT_Upper_Cam": "V", "JOINT_Lower_Cam": "V", "M_EXTENSION | locking bar": "A", "JOINT_03 | Clamp knob": "A", "M_CRADLE | retaining frame": "C", "JOINT_02 | Tablet angle": "C", "JOINT_01 | Window ball": "A", "JOINT_04 | Extend upper cradle": "G", "RAYSTUDIO   /   TBM 960": "T", "Rear logo": "T"}[n]


GR = {k: groupe(k) for k in O}


def sommets(k):
    M = np.array(O[k]["monde"]); return np.array(O[k]["normal"]["v"]) @ M[:3, :3].T + M[:3, 3]


def axe(noms, J, vers):
    """axe d'ouverture d'une coquille : normale du plan de sa bague"""
    P = sommets(next(k for k in noms if "ferrule" in k)); _, _, vt = np.linalg.svd(P - P.mean(0)); return vt[2] * np.sign(vt[2] @ vers)


OUV1, OUV2 = axe(BOUT1, J1b, W[:3, 1]), axe(BOUT2, J2b, np.array([0, -1., 0]))
mat = lambda R, t: np.block([[np.asarray(R, float), np.asarray(t, float).reshape(3, 1)], [np.zeros((1, 3)), np.ones((1, 1))]])
def repere(x, z): x = unit(x); z = unit(z - x * (z @ x)); return np.stack([x, np.cross(z, x), z], 1)
def tourne(a, b):
    """plus petite rotation qui mene a sur b"""
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


def orientation(cap, tan):
    h, p = np.radians(cap), np.radians(tan); g = np.array([-np.sin(h) * np.cos(p), np.sin(p), np.cos(h) * np.cos(p)]); r = np.array([-np.cos(h), 0, -np.sin(h)]); return np.stack([r, g, np.cross(r, g)], 1)


def pose(C, cap, tan, contact, normale, ligne, haut=1):
    """matrices 4x4 par groupe. contact : milieu des ventouses ; normale : vers l'interieur ; ligne : direction des deux ventouses. Le centre est ajuste pour que le bras ait sa longueur exacte."""
    A = orientation(cap, tan); C = np.array(C, float); n = unit(normale); J1 = np.asarray(contact, float) + ROT1 * n; g = A[:, 1]
    for _ in range(3): J2 = C + ROT2 * g; d = J2 - J1; C = C + unit(d) * (BRAS - np.linalg.norm(d))
    J2 = C + ROT2 * g; d = unit(J2 - J1); z = unit(np.asarray(ligne, float) - n * (n @ ligne)); y = -n; x = np.cross(y, z)
    if x[1] * haut < 0: z, x = -z, -x                                        # leviers des ventouses vers le haut
    M = {"V": mat(np.stack([x, y, z], 1), contact) @ np.linalg.inv(W), "T": mat(A, C)}; M["C"] = M["G"] = M["T"]
    F = repere(-d, np.array([0, 1., 0])); M["A"] = mat(F, (J1 + J2) / 2) @ np.linalg.inv(EXT)
    for e, J, Jb, t, a, o in (("E1", J1, J1b, -n, d, OUV1), ("E2", J2, J2b, -g, -d, OUV2)):   # t : de la boule vers la piece fixe ; a : de la boule vers le bras
        th = np.arccos(np.clip(-a @ t, -1, 1)); s = np.cross(t, -a); s = unit(s) if np.linalg.norm(s) > 1e-9 else np.array([1., 0, 0]); w = min(.57 * th, np.radians(34)); ax = t * np.cos(w) + np.cross(s, t) * np.sin(w); R = tourne(M["A"][:3, :3] @ o, ax) @ M["A"][:3, :3]; M[e] = mat(R, J - R @ Jb)
    ang = (np.degrees(np.arccos(np.clip(d @ n, -1, 1))), np.degrees(np.arccos(np.clip(-d @ -g, -1, 1)))); return M, dict(C=C, J1=J1, J2=J2, bras=d, rot=ang, A=A, n=n, contact=np.asarray(contact, float))


if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True); a = unit(J2b - J1b); print("coquilles : angle ouverture / piece fixe %.1f et %.1f ; bras %.1f et %.1f" % (np.degrees(np.arccos(OUV1 @ W[:3, 1])), np.degrees(np.arccos(OUV2 @ [0, -1, 0])), np.degrees(np.arccos(a @ -W[:3, 1])), np.degrees(np.arccos(-a @ np.array([0, 1., 0])))))
    from collections import Counter
    print(Counter(GR.values()))
