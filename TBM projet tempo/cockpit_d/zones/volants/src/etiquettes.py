# -*- coding: utf-8 -*-
"""Etiquettes COM2 (corne interieure) et PTT (corne exterieure) : reperes de chaque lettre poses sur la peau. Ecrit travail/etiquettes.json (mm, repere local du volant gauche)."""
import sys, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from corrige import *
from PIL import ImageFont
S = Surface(np.load(V + "travail/champ_tete.npz")["f"].astype(float)); u_ = lambda v: v / np.linalg.norm(v)
if __name__ == "__main__":
    q = touche(S, "E", -1, -1, np.array([(4219, 1960.), (4228, 1960), (4229, 1983), (4221, 1983), (4224, 1971)])); print("etiquette corne exterieure (volant droit, photo E)", q.round(1).tolist())
    px = np.array([(2935, 1552.5), (2946.5, 1611.5), (2918, 1564.5), (2927.5, 1564.5), (2927, 1605.5), (2935.5, 1604.5)], float); P = touche(S, "E", 1, -1, px); c = P[2:].mean(0); v, g = S.val(P); n = u_(g.mean(0)); t = P[2] - P[4]; t = u_(t - t @ n * n); out = {}
    F = ImageFont.truetype("C:/Windows/Fonts/ARIALNB.TTF", 200); lar = lambda s, h: F.getlength(s) * h / (200 * .716)
    def pose(c, n, t, s, up):
        """repere sur la peau (repere de corne x > 0) : lecture s, hauteur up"""
        b = -np.cross(n, t); o = c + s * t + up * b; z = np.linspace(8, -8, 321); w, _ = S.val(o + z[:, None] * n); k = (w < 0).argmax(); p = S.proj((o + z[k] * n)[None], 4)[0]; _, gg = S.val(p[None]); m = u_(gg[0]); x = u_(t - t @ m * m); return p, x, m
    for nom, txt, h, sx, cc in (("COM2", "COM2", 2.2, -1, c), ("PTT", "PTT", 2.2, 1, q[:4].mean(0) if not np.isnan(q[:4]).any() else c)):
        larg = [lar(a, h) for a in txt]; esp = .05 if nom == "COM2" else .8; W = sum(larg) + esp * (len(txt) - 1); s = -W / 2; L, Ld = [], []
        if nom == "PTT": v, g = S.val(q[:4]); n2 = u_(g.mean(0)); t2 = u_(t - t @ n2 * n2)
        else: n2, t2 = n, t
        for a, l in zip(txt, larg):
            p, x, m = pose(cc, n2, t2, s + l / 2, 0. if nom == "PTT" else .0); s += l + esp; mi = np.array([sx, 1, 1.]); z = m * mi; X = x * mi; L.append(dict(t=a, o=(p * mi).round(4).tolist(), x=X.round(5).tolist(), z=z.round(5).tolist())); mr = mi * [-1, 1, 1]; p, x, m = pose(cc, n2, t2, -(s - l / 2 - esp), 0.); Ld.append(dict(t=a, o=(p * mr).round(4).tolist(), x=(-x * mr).round(5).tolist(), z=(m * mr).round(5).tolist()))
        d = dict(h=h, lettres=L, droite=Ld, longueur=W)
        if nom == "COM2":
            d["fleche"] = [];
            for s_ in np.linspace(-3.05, 3.05, 9): p, x, m = pose(cc, n2, t2, s_, -2.35); d["fleche"].append(dict(s=float(s_), o=(p * mi).round(4).tolist(), x=(x * mi).round(5).tolist(), z=(m * mi).round(5).tolist()))
            d["cadre"] = dict(c=(cc * mi).round(3).tolist(), t=(t2 * mi).round(5).tolist(), n=(n2 * mi).round(5).tolist(), s=[-5.0, 5.35], up=[-3.65, 1.95])
        print(nom, "longueur %.1f mm" % W, "centre", (cc * mi).round(1), [l["o"] for l in L]); out[nom] = d
    json.dump(out, open(V + "travail/etiquettes.json", "w"), indent=0)
