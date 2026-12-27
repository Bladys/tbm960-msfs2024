# -*- coding: utf-8 -*-
"""camera de hls_vyb.png (cabine vue de derriere, porte fermee) : parametres cales par l'auteur du module cabine (cam_poste_f.json, lu seulement)"""
import json, math, numpy as np
WS = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
def _cam(p):
    x, y, a, yaw, pit, rol, f = p[:7]; z = np.array([0, 0, -1.0]); r = np.array([1.0, 0, 0]); u = np.array([0, 1.0, 0])
    def R(v, k, t): k = k / np.linalg.norm(k); return v * math.cos(t) + np.cross(k, v) * math.sin(t) + k * (k @ v) * (1 - math.cos(t))
    z, r = R(z, u, yaw), R(r, u, yaw); k = r.copy(); z, u = R(z, k, pit), R(u, k, pit); k = z.copy(); r, u = R(r, k, rol), R(u, k, rol); return np.array([x, y, a]), r, u, z, f
import re
_t = open(WS + "travail/cabine/cale.py", encoding="utf8").read(); _l = _t.splitlines(); _i = [k for k, l in enumerate(_l) if l.startswith("def cam(p)")][0]; print("\n".join(_l[_i:_i + 14])[:900]) if __name__ == "__main__" else None
PC = json.load(open(WS + "travail/cabine/cam_poste_f.json")); W_, H_ = 1920, 1080
def phls(X):
    p = PC; o, r, u, z, f = _cam(p); q = (np.atleast_2d(np.asarray(X, float)) - o) * np.array([-1, 1, -1]); w = np.maximum(q @ z, 1e-3); a = (q @ r) / w; b = (q @ u) / w; k = p[9]; s = 1 + k * (a * a + b * b); return np.stack([W_ / 2 + p[7] * 100 + f * p[10] * a * s, H_ / 2 + p[8] * 100 - f * b * s], 1)
def rhls(px):
    p = PC; o, r, u, z, f = _cam(p); k = p[9]; X = (px[0] - W_ / 2 - p[7] * 100) / f / p[10]; Y = -(px[1] - H_ / 2 - p[8] * 100) / f; a, b = X, Y
    for _ in range(40): s = 1 + k * (a * a + b * b); a, b = X / s, Y / s
    d = (z + a * r + b * u) * np.array([-1, 1, -1]); return o, d / np.linalg.norm(d)
if __name__ == "__main__":
    from PIL import Image
    A = Image.open(WS + "recherche/structure/img/hls_vyb.png").convert("L"); B = Image.open(WS + "travail/porte_pilote/vues/hls_bas.jpg").convert("L"); print(A.size, B.size)
    a = np.asarray(A, float); best = None
    for k in (1.5, 2, 2.2, 2.4, 2.5, 2.6, 2.8, 3, 3.2, 3.5, 4):
        w, h = int(round(B.width / k)), int(round(B.height / k))
        if w >= A.width or h >= A.height: continue
        b = np.asarray(B.resize((w // 4, h // 4)), float); aa = np.asarray(A.resize((A.width // 4, A.height // 4)), float)
        for y in range(0, aa.shape[0] - b.shape[0] + 1, 2):
            for x in range(0, aa.shape[1] - b.shape[1] + 1, 2):
                e = np.abs(aa[y:y + b.shape[0]:3, x:x + b.shape[1]:3] - b[::3, ::3]).mean()
                if best is None or e < best[0]: best = (e, k, x * 4, y * 4)
    print("meilleur", best)
    for P in ((22.6, 6.0, -132.3), (23.4, 6.0, -124.45), (22, 5.6, -119.3), (20.24, -10.27, -125.74)): print(P, phls(P)[0].round(0))
