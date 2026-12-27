# -*- coding: utf-8 -*-
"""Rayons des six photos calees de la fonderie, dans le repere T : intersections utiles pour lire des points en trois dimensions."""
import json, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(os.path.join(D, "..", "ref", "cams_fonderie.json"))); F0 = J["f"]; CAMS = {k: (np.array(c["R"]), np.array(c["C"])) for k, c in J["cams"].items()}
def rayon(v, u, w):
    R, C = CAMS[v]; d = R.T @ np.array([(u - 640) / F0, (w - 480) / F0, 1.0]); return C, d / np.linalg.norm(d)
def sur_plan(v, u, w, p, n):
    C, d = rayon(v, u, w); p, n = np.array(p, float), np.array(n, float); return C + d * ((p - C) @ n) / (d @ n)
def sur_x(v, u, w, x): return sur_plan(v, u, w, (x, 0, 0), (1, 0, 0))
def sur_y(v, u, w, y): return sur_plan(v, u, w, (0, y, 0), (0, 1, 0))
def sur_z(v, u, w, z): return sur_plan(v, u, w, (0, 0, z), (0, 0, 1))
def plan_vue(v, a, b):
    """Plan passant par l'oeil et le segment image a-b."""
    C, d1 = rayon(v, *a); _, d2 = rayon(v, *b); return C, np.cross(d1, d2)
def proj(v, P):
    R, C = CAMS[v]; q = R @ (np.array(P, float) - C); return 640 + F0 * q[0] / q[2], 480 + F0 * q[1] / q[2]
def proche(v1, a, v2, b):
    """Point le plus proche des deux rayons, et leur ecart."""
    C1, d1 = rayon(v1, *a); C2, d2 = rayon(v2, *b); A = np.stack([d1, -d2], 1); s = np.linalg.lstsq(A, C2 - C1, rcond=None)[0]; p, q = C1 + s[0] * d1, C2 + s[1] * d2; return (p + q) / 2, float(np.linalg.norm(p - q))
