# -*- coding: utf-8 -*-
"""Capture du jeu user_1 : quelle face se trouve sous les pixels clairs autour de la pointe ? Camera deja calee (retour_2512/cam1.npy)."""
from cale_portes import *
from pointe import pointe
p = np.load(T + "pause_2412/retour_2512/cam1.npy")
def base(p): cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr), h * np.cos(cr) - r * np.sin(cr)
r = (905, 240, 1125, 390); f = 5.; a, d, h = base(p); W2 = max(p[7] - r[0], r[2] - p[7]); H2 = max(p[8] - r[1], r[3] - p[8]); LL, HH = int(round(2 * W2 * f)), int(round(2 * H2 * f)); K = np.r_[p[:3], a, d, H2 / p[6]].astype(np.float32); ox, oy = (r[0] - p[7] + W2) * f, (r[1] - p[8] + H2) * f
S = charge(["FUSELAGE", "COCKPIT"]); im, Q = rend(S, K, LL, HH, None, soleil=(.62, .70, .36), force=1.5); L_, H_ = int((r[2] - r[0]) * f), int((r[3] - r[1]) * f); im = im.convert("RGB").crop((int(ox), int(oy), int(ox) + L_, int(oy) + H_)); U = Image.open(T + "pause_2412/retour_2512/user_1.png").convert("RGB")
W = Image.new("RGB", (2 * L_ + 8, H_), (20, 20, 20)); W.paste(im, (0, 0)); W.paste(U.crop(r).resize((L_, H_), Image.LANCZOS), (L_ + 8, 0)); W.save(ICI + "z_user1_pointe.png"); print(W.size)
u = np.asarray(U).astype(int); px = [(948, 262), (951, 266), (954, 270), (950, 274), (946, 280), (960, 275), (975, 280), (1000, 287), (1030, 296), (1060, 300), (962, 262), (1000, 270)]
for q in px: print(q, "jeu", u[q[1], q[0]])
pointe(S, K, LL, HH, [(int((x - r[0]) * f + ox), int((y - r[1]) * f + oy)) for x, y in px], "chez nous, memes pixels :")
