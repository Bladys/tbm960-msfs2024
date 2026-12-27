# -*- coding: utf-8 -*-
"""Porte pilote de la capture user_1 : niveau 0, niveau 1 et jeu, meme camera."""
from cale_portes import *
p = np.load(T + "pause_2412/retour_2512/cam1.npy")
def base(p): cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr), h * np.cos(cr) - r * np.sin(cr)
r = (500, 365, 740, 500); f = 3.4; a, d, h = base(p); W2 = max(p[7] - r[0], r[2] - p[7]); H2 = max(p[8] - r[1], r[3] - p[8]); LL, HH = int(round(2 * W2 * f)), int(round(2 * H2 * f)); K = np.r_[p[:3], a, d, H2 / p[6]].astype(np.float32); ox, oy = int((r[0] - p[7] + W2) * f), int((r[1] - p[8] + H2) * f); L_, H_ = int((r[2] - r[0]) * f), int((r[3] - r[1]) * f)
print("distance camera-porte %.1f m" % np.linalg.norm(p[:3] - np.array([.6, .2, -3.3]))); W = Image.new("RGB", (3 * L_ + 16, H_ + 22), (20, 20, 20)); Dr = ImageDraw.Draw(W)
for k in (0, 1):
    S = charge(["FUSELAGE", "COCKPIT", "TABLETTE", "AILE_GAUCHE"], niveau=k); im, Q = rend(S, K, LL, HH, None, soleil=(.62, .70, .36), force=1.5); W.paste(im.convert("RGB").crop((ox, oy, ox + L_, oy + H_)), (k * (L_ + 8), 22)); Dr.text((k * (L_ + 8) + 6, 5), "nous, niveau %d" % k, fill=(255, 255, 255)); del S
W.paste(Image.open(T + "pause_2412/retour_2512/user_1.png").convert("RGB").crop(r).resize((L_, H_), Image.LANCZOS), (2 * (L_ + 8), 22)); Dr.text((2 * (L_ + 8) + 6, 5), "capture du jeu (user_1)", fill=(255, 255, 255)); W.save(ICI + "z_user1_pilote.png"); print(W.size)
