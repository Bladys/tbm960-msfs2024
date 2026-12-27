# -*- coding: utf-8 -*-
"""Tour complet du bord d'une porte ouverte, en 12 vues rapprochees. Usage : v_tour.py pilote|cabine"""
from cale_vrai import *
quoi = sys.argv[1]; M = E if quoi == "pilote" else D; R = np.array(M, float)[:3, :3]
pre = ("PORTE_PIL", "PP_", "POR_", "VITRE_PIL") if quoi == "pilote" else ("PORTE_CAB", "PC_", "VITRE_HUBLOT_F3")
S0 = charge(["FUSELAGE"], {}); V = np.concatenate([s["V"] for s in S0 if s["noeud"] == ("PORTE_PILOTE_MESH" if quoi == "pilote" else "PORTE_CABINE_MESH") and s["mat"] == "TBM960_OUVRANTS"]).astype(float); del S0
a_ = np.concatenate([V[:, 0], V[:, 1], V[:, 2]]); b_ = np.concatenate([V[:, 1], V[:, 2], V[:, 0]]); l_ = np.linalg.norm(b_ - a_, axis=1); V = np.concatenate([a_] + [a_[l_ > .004 * k] + (b_ - a_)[l_ > .004 * k] * (.004 * k / l_[l_ > .004 * k])[:, None] for k in range(1, 120)])
c = (V.min(0) + V.max(0)) / 2; q = V - c; th = np.arctan2(q[:, 1], q[:, 2]); r = np.hypot(q[:, 1], q[:, 2])
S = [s for s in charge(["FUSELAGE", "COCKPIT"]) if s["noeud"].startswith(pre)]
# bord decoupe a pas egal le long du perimetre
T_ = np.linspace(-np.pi, np.pi, 361)[:-1]; B = []
for t in T_:
    d = np.abs((th - t + np.pi) % (2 * np.pi) - np.pi) < .02
    if d.any(): k = np.flatnonzero(d)[np.argmax(r[d])]; B.append(V[k])
B = np.array(B); seg = np.linalg.norm(np.roll(B, -1, 0) - B, axis=1); s_ = np.r_[0, np.cumsum(seg)][:-1]; per = seg.sum(); print("perimetre %.2f m" % per)
n = 12; W = Image.new("RGB", (3 * 560 + 20, 4 * 330), (20, 20, 20)); Dr = ImageDraw.Draw(W)
for k in range(n):
    i = int(np.argmin(np.abs(s_ - (k + .5) * per / n))); p = B[i]; tg = B[(i + 8) % len(B)] - B[i - 8]; tg[0] = 0; tg /= np.linalg.norm(tg); nn = np.cross(tg, (1., 0, 0)); nn *= np.sign(nn @ (p - c)) or 1; nn /= np.linalg.norm(nn)
    e = p + .42 * (np.cos(.75) * nn + np.sin(.75) * np.array((-1., 0, 0))); v = p + np.array((-.02, 0, 0))
    K = vers(np.array(va(M, e)), np.array(va(M, v)), tuple(R @ np.array((1., 0, 0))), per / n / 2 * 300 / 560 / .42 * 1.08); im, Q = rend(S, K, 560, 300, None, soleil=tuple(R @ (.6 * nn + np.array((-.6, .3, .2)))), force=.95)
    x, y = (k % 3) * 570, (k // 3) * 330; W.paste(im, (x, y + 24)); Dr.text((x + 6, y + 6), "%s, bord %d/12, ferme (%.2f %.2f %.2f)" % (quoi, k + 1, *p), fill=(240, 240, 240))
W.save(ICI + "v_tour_%s.png" % quoi)
