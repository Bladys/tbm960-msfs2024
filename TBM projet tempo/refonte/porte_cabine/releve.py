# -*- coding: utf-8 -*-
"""Points de photo -> porte fermee (repere H, pouces).  bl releve.py <fichier de points.txt>
ligne : photo surface nom u v      photo : hf (hahf_haut_porte.jpg 1512x896), hf1/hf2/hf3 (zooms z_h1..3), dh1/ho1 (zooms z_dh1, z_ho1) ; surface : niche, face, bosse, bande, peau:<d>, x=<valeur>"""
import sys, os, json, math
sys.dont_write_bytecode = True
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SF = os.path.join(R, "avion", "src", "fuselage")
for p in (os.path.dirname(SF), SF): sys.path.insert(0, p)
import pieces_fus_porte_cabine as M, mouvement_fus as MF
Mo = np.array(MF.etat(cabine=1.0)["PORTE_CABINE"], float); Mi = np.linalg.inv(Mo); PH = json.load(open(os.path.join(SF, "photos_fus.json"), encoding="utf8"))
K = np.load(os.path.join(R, "portes", "cam_hahf_portes.npy")).astype(float)


def rayon(ph, u, v):
    if ph in ("hf1", "hf2", "hf3"): x0, y0, k = {"hf1": (420, 120, 2.4), "hf2": (900, 280, 2.8), "hf3": (180, 360, 2.4)}[ph]; u, v, ph = x0 + u / k, y0 + v / k, "hf"
    if ph == "hf":
        u, v = 858 + u * 594 / 1512, 44 + v * 352 / 896; o, a, r, f = K[:3], K[3:6], K[6:9], 1056 / 2 / float(K[9]); a = a / np.linalg.norm(a); r = r - (r @ a) * a; r /= np.linalg.norm(r); h = np.cross(r, a); return o / .0254, a * f + r * (u - 770) - h * (v - 528)
    q = PH["vues"][{"dh1": "dh_cabine", "ho1": "ho_cabine"}[ph]]; c = PH["cameras"][q["photo"]]; W = 1200; k = W / 1154; u, v = int(300 * k) + u / 3, v / 3; X, Y = q["x0"] + u * q["w"] / W, q["y0"] + v * q["w"] / W; d = np.array([(X - c["w"] / 2) / c["f"], (Y - c["h"] / 2) / c["f"], 1.0]); return np.array(c["pos"]), np.array(c["R"]).T @ d


def surface(n):
    if n == "niche": return lambda p: p[:, 0] - (M.X_ESC(p[:, 1], np.clip(p[:, 2], -219.6, -200.4)) + .02)
    if n == "face": return lambda p: p[:, 0] - M.x_face(p[:, 1], p[:, 2])
    if n == "bosse": return lambda p: p[:, 0] - M.x_bosse(p[:, 1], p[:, 2])
    if n == "bande": return lambda p: -M.w_bande(p[:, 0], p[:, 1], p[:, 2])
    if n.startswith("peau"): d = float(n.split(":")[1]); return lambda p: (p[:, 0] - M.x_peau(p[:, 1], p[:, 2])) * M.n_x(p[:, 1], p[:, 2]) - d
    x = float(n.split("=")[1]); return lambda p: p[:, 0] - x


for l in open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"):
    l = l.split("#")[0].split()
    if len(l) < 5: continue
    ph, su, nom, u, v = l[0], l[1], l[2], float(l[3]), float(l[4]); o, d = rayon(ph, u, v); d = d / np.linalg.norm(d); o1, d1 = (Mi @ np.append(o, 1))[:3], Mi[:3, :3] @ d; c = np.array([21.0, 0, -215]); t0 = (c - o1) @ d1; t = np.linspace(t0 - 45, t0 + 45, 9001); P = o1 + t[:, None] * d1; f = surface(su)(P); ok = (np.abs(P[:, 1]) < 34) & (P[:, 2] < -190) & (P[:, 2] > -245); i = np.nonzero((f[:-1] < 0) & (f[1:] >= 0) & ok[:-1])[0]; j = np.nonzero((f[:-1] >= 0) & (f[1:] < 0) & ok[:-1])[0]
    q = [P[k] for k in i] or [P[k] for k in j]; print("%-4s %-9s %-26s" % (ph, su, nom), "  ".join("(%.2f, %.2f, %.2f)" % tuple(p) for p in q[:3]) or "rien", flush=True)
