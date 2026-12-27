# -*- coding: utf-8 -*-
"""Calage dans H de N694PB (48 vis du boudin gauche, vis du radome, nez) et de la photo AOPA du 980 (radome, lignes des boudins)."""
import sys, json, math, numpy as np
from trc import *
from calage import rv, regard
from scipy.optimize import least_squares
np.set_printoptions(precision=2, suppress=True, linewidth=190)
CABRE = 2.3 * math.pi / 180; ROULIS = 7.5 * math.pi / 180
UR = np.array([0.0, math.sin(CABRE), math.cos(CABRE)]); OR = np.array([178.0, -4.45, -128.9]); e = np.array([-math.sin(ROULIS), math.cos(ROULIS), 0.0]); EY = e - (e @ UR) * UR; EY /= np.linalg.norm(EY); EX = np.cross(EY, UR)
def pt(phi, z, r): f = math.radians(phi); return OR + UR * z + r * (EX * math.sin(f) + EY * math.cos(f))
def rr(z): return np.where(z < 5, 5.93, 5.93 * np.sqrt(np.maximum(1 - ((z - 5) / 11.1) ** 2, 0)))
Z = np.r_[np.linspace(0, 5, 8), 5 + 11.1 * np.sin(np.linspace(0, np.pi / 2, 60))]; PH_ = np.radians(np.arange(0, 360, 3)); SURF = (OR + Z[:, None, None] * UR + rr(Z)[:, None, None] * (np.sin(PH_)[None, :, None] * EX + np.cos(PH_)[None, :, None] * EY)).reshape(-1, 3)
def silh(cam, U):
    """distance signee des pixels U a l'enveloppe du radome projete (rayon depuis le centre)"""
    q = proj(cam, SURF); ce = proj(cam, (OR + UR * 7)[None])[0]; w = q - ce; an = np.arctan2(w[:, 1], w[:, 0]); ra = np.linalg.norm(w, axis=1); r = []
    for z in np.asarray(U, float): d = z - ce; m = np.abs((an - math.atan2(d[1], d[0]) + np.pi) % (2 * np.pi) - np.pi) < .05; r.append(np.linalg.norm(d) - ra[m].max())
    return np.array(r)
def seg(q, C): A, B = C[:-1], C[1:]; D = B - A; t = np.clip(((q - A) * D).sum(1) / np.maximum((D * D).sum(1), 1e-9), 0, 1); return np.linalg.norm(q - (A + t[:, None] * D), axis=1).min()
if __name__ == "__main__":
    sys.path.insert(0, REF + "photos_videos/outils"); src = open(REF + "photos_videos/outils/n694.py", encoding="utf8").read(); g = {}
    exec("import numpy as np\n" + src[src.index("UB="):src.index("Q={")], g); UB, YS = g["UB"], g["YS"]; v = np.load(REF + "photos_videos/outils/n694_cam.npy")
    from cam980 import rot
    A = np.array([[0, 0, -1.0], [-1, 0, 0], [0, 1, 0]]); R0 = np.diag([1, -1, 1.0]) @ rot(v[3:6]) @ A; pos0 = np.array([-v[1] / .0254, v[2] / .0254 - 59.0, 43.25 - v[0] / .0254]); f0 = 15960 * math.exp(v[6]); c0 = np.array([4299 / 2 + v[7], 3071 / 2 + v[8]]); print("depart", pos0, f0, c0, "det", np.linalg.det(R0))
    X = YS / .0254; P0 = G.peau(X, G.BOUDIN_H(X) - .33, "h", .02); AN = np.array([(2939.5, 2014), (2966, 2060.5), (2968, 2109.5)], float); PA = np.array([pt(45, .0, 6.02), pt(90, .0, 6.02), pt(135, .0, 6.02)])
    SI = np.array([(2775, 2110), (2776, 2085), (2790, 2065), (2820, 2038), (2850, 2022), (2880, 2010), (2785, 2140), (2810, 2154), (2840, 2160.5), (2880, 2158), (2920, 2147), (2950, 2135)], float)
    def flex(P, t): u = (P[:, 0] - 30) / 150; return P + np.stack([0 * u, t[0] + t[1] * u + t[2] * u * u, 0 * u], 1)
    def err(p, tout=False):
        cam = dict(R=rv(p[:3]) @ R0, pos=p[3:6], f=f0 * math.exp(p[6]), cx=c0[0], cy=c0[1]); t = p[7:10]; da = p[10]; Q = flex(P0 + np.array([0, 0, da]), t); d = float(t[0] + t[1] * (148 / 150) + t[2] * (148 / 150) ** 2); c2 = dict(cam); c2["pos"] = cam["pos"] - np.array([0, d, 0])      # le radome suit la fleche de l'aile
        e = [(proj(cam, Q) - UB) / 1.2, (proj(c2, PA) - AN) / 1.0, silh(c2, SI)[:, None] / 2.0]
        return (c2, e, cam) if tout else np.r_[np.concatenate([q.ravel() for q in e]), p[6] / .03, t[0] / .5, t[1] / 1.5, t[2] / 1.5, da / .5]
    s = least_squares(err, np.r_[0, 0, 0, pos0, 0, 0, 0, 0, 0], x_scale=np.r_[.05, .05, .05, 30, 30, 30, .05, 1, 1, 1, .5], loss="soft_l1", f_scale=2.0, max_nfev=600); cam, E, c1 = err(s.x, True)
    print("N694PB cout %.1f" % s.cost, "pos", cam["pos"], "f %.0f" % cam["f"], "fleche", s.x[7:10], "da %.2f" % s.x[10]); print(" vis du boudin rms px", np.sqrt((E[0] ** 2).mean()) * 1.2); print(" vis du radome", E[1].tolist()); print(" silhouette", (E[2].ravel() * 2).round(1).tolist()); print(" echelle %.1f px/in" % (cam["f"] / ((OR - cam["pos"]) @ cam["R"][2])))
    C = json.load(open(ICI + "/cams.json")); C["n694"] = dict(R=cam["R"].tolist(), pos=list(cam["pos"]), f=cam["f"], cx=cam["cx"], cy=cam["cy"], w=4299, h=3071, image="photos_videos/TBM900_N694PB_air_to_air_2015-07-21.jpg"); json.dump(C, open(ICI + "/cams.json", "w"), indent=1)
