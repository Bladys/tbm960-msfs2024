# -*- coding: utf-8 -*-
"""Couleur peinte (carte de couleur) moyenne par grande surface : poste contre cabine, et contre la palette du vrai 960."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
def teinte(module, test, nom, boite=None):
    S = charge([module], scene.FERME, test); V = np.concatenate([s["V"] for s in S]); a = np.concatenate([np.linalg.norm(np.cross(s["V"][:, 1] - s["V"][:, 0], s["V"][:, 2] - s["V"][:, 0]), axis=1) / 2 for s in S]); C = []
    for s in S:
        w = s["UV"].mean(1); c = carte(s["alb"])[(w[:, 1] % 1 * carte(s["alb"]).shape[0]).astype(int), (w[:, 0] % 1 * carte(s["alb"]).shape[1]).astype(int)] if s["alb"] else np.tile((s["fac"] ** (1 / 2.2) * 255), (len(w), 1)); C.append(c)
    C = np.concatenate(C).astype(float); m = V.mean(1); g = np.ones(len(m), bool) if boite is None else np.all((m > boite[0]) & (m < boite[1]), axis=1)
    k, n = np.unique((C[g] // 16).astype(int), axis=0, return_inverse=True); A = np.bincount(n.ravel(), a[g]); o = np.argsort(-A)[:4]; print("%-34s" % nom, " | ".join("rvb %s %3.0f %%" % (np.average(C[g][n.ravel() == i], axis=0, weights=a[g][n.ravel() == i] + 1e-12).round().astype(int), 100 * A[i] / A.sum()) for i in o))
teinte("COCKPIT", lambda n, m: n.startswith("SIE_005"), "poste : sieges"); teinte("COCKPIT", lambda n, m: m == "CKP_COQUE", "poste : sol", ((-.45, -.50, -4.2), (.45, -.34, -2.8))); teinte("COCKPIT", lambda n, m: m == "CKP_COQUE", "poste : parois hautes", ((-.7, .35, -4.2), (.7, .9, -3.2))); teinte("COCKPIT", lambda n, m: m == "CKP_COQUE", "poste : parois basses", ((-.7, -.3, -4.2), (.7, .2, -3.2)))
f = lambda n, m: n == "CABINE_MESH"
teinte("FUSELAGE", f, "cabine : sieges", ((-.5, -.25, -6.15), (.5, .55, -4.25))); teinte("FUSELAGE", f, "cabine : sol", ((-.6, -.45, -6.2), (.6, -.38, -3.8))); teinte("FUSELAGE", f, "cabine : hauts", ((-.7, .30, -6.1), (.7, .9, -3.8))); teinte("FUSELAGE", f, "cabine : paroi basse", ((-.7, -.3, -6.1), (-.5, .2, -3.8)))
teinte("FUSELAGE", lambda n, m: n == "PORTE_CABINE_MESH" and m == "TBM960_CABINE", "porte de cabine, dedans")
