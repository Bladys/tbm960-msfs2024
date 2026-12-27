# -*- coding: utf-8 -*-
"""Dessine nos joints, cordons, rivets et vis sur les photos du vrai avion, aux memes cadres. python lignes_photo.py <SF> <vues.json> <sortie.jpg> <noms> [col=2] [px=900] [riv=1]"""
import sys, os, json, numpy as np
from unittest.mock import MagicMock
SF, VJ, sortie, noms = sys.argv[1:5]; O = dict(a.split("=") for a in sys.argv[5:]); px = int(O.get("px", 900)); col = int(O.get("col", 2)); sys.path[:0] = [SF, os.path.dirname(SF)]
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "formes"): sys.modules[m] = MagicMock()
import pieces_fus_peau as PP, pieces_fus_vitrage as V, tolerie as T, cotes_fuselage as F
ICI = os.path.dirname(os.path.abspath(__file__)); src = open(ICI + "/cote_photo.py", encoding="utf-8").read().split("try: fo =")[0].replace("D, pre, sortie, noms = sys.argv[1:5]", "D, pre = '', ''").replace('json.load(open(os.path.join(D, pre + "cadres.json")))', "{}").replace("for a in sys.argv[5:]", "for a in []"); G = {}; exec(src, G); C, redresse = G["C"], G["redresse"]
from PIL import ImageDraw, Image
VU = json.load(open(VJ)); L = [(l["genre"], np.array(l["P"])) for l in PP.traces()] + [("mastic", V.K0.point(np.asarray(c, float))) for c, _, _ in V.joints_cadre()]
CC, LL = V.couture(); s = np.array(V.VIS_COUTURE); s = np.r_[-s[::-1], s]; R1 = T.decale(CC, 1.0, False); e = .5 if (R1[len(R1) // 2] - CC[len(CC) // 2])[1] < 0 else -.5; l = V.pouces(V.K0, CC); VIS = [V.K0.point(V.sur(T.decale(CC, e, False), l - l[-1] / 2, s))]
VIS += [np.array(V.VIS_COIN) * [c, 1, 1] for c in (1, -1)] + [np.array(V.VIS_PORTE), np.array(V.VIS_POINTE_D) * [-1, 1, 1]]
k, c = V.contour("pare_brise_g", .5); c = T.serre(c, .1, .1); q = k.point(c); g = np.nonzero((q[:, 0] > 18.6) & (q[:, 2] < -109.5))[0]; g = g[np.argsort(q[g, 1])]; H = np.stack([np.interp(V.VIS_ARRIERE, q[g, 1], q[g, i]) for i in range(3)], 1); VIS += [H, H * [-1, 1, 1]]; VIS = np.concatenate(VIS); out = []
for n in noms.split(","):
    c = VU[n]["cam"]; q = C[c["photo"]]; R3 = np.array(q["R"]); e = R3 @ (np.array(c["centre"], float) - q["pos"]); z = abs(e[2]); w = c["large"] * q["f"] / z; W_, H_ = c.get("px", [1200, 900]); H_ = int(px * H_ / W_); W_ = px; kk = w / W_; x0, y0 = q["w"] / 2 + q["f"] * e[0] / z - w / 2, q["h"] / 2 + q["f"] * e[1] / z - H_ * kk / 2; im = redresse(dict(photo=c["photo"], x0=x0, y0=y0, k=kk, W=W_, H=H_)); nu = im.copy(); d = ImageDraw.Draw(im); cote = np.sign(q["pos"][0])
    def pr(P): u = (np.asarray(P, float) - q["pos"]) @ R3.T; z_ = np.abs(u[:, 2:3]); return (np.array([q["w"], q["h"]]) / 2 + q["f"] * u[:, :2] / z_ - [x0, y0]) / kk
    for g_, P in L:
        if g_ == "rivets" and O.get("riv", "1") == "0": continue
        P = P[P[:, 0] * cote > -1] if len(P) else P
        if len(P) > 1: d.line([tuple(v) for v in pr(P)], fill=dict(joint=(255, 0, 0), rivets=(255, 220, 0), mastic=(255, 0, 255))[g_], width=1)
    for v in pr(VIS[VIS[:, 0] * cote > -1]): d.ellipse([v[0] - 5, v[1] - 5, v[0] + 5, v[1] + 5], outline=(0, 255, 0))
    d.text((8, 6), n, fill=(255, 0, 0)); o = Image.new("RGB", (2 * W_ + 4, H_), (255, 255, 255)); o.paste(nu, (0, 0)); o.paste(im, (W_ + 4, 0)); out.append(o)
S = Image.new("RGB", (out[0].width, sum(o.height + 4 for o in out))); y = 0
for o in out: S.paste(o, (0, y)); y += o.height + 4
S.save(sortie, quality=90); print(S.size)
