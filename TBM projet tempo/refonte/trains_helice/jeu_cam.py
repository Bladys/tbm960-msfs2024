# -*- coding: utf-8 -*-
"""meme point de vue que la capture du joueur (camera calee par le coordinateur, cam1.npy) : quelles pieces sont les taches claires du train principal ? rendu de nos fichiers a gauche, capture du jeu a droite"""
from pbr import *
from PIL import Image, ImageDraw, ImageFont
p = np.load("H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512/cam1.npy")
def base(p):
    cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr), h * np.cos(cr) - r * np.sin(cr)
a, r, h = base(p); Z = dict(principal=(690, 560, 860, 745), avant=(300, 560, 540, 690)); A = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512/user_1.png").convert("RGB"); FT = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 20)
t = dict(TRAIN=dict(TRAIN_AVANT=10.), TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=1.07), TRAIN_DROIT=dict(AMORTISSEUR_PRINCIPAL_D=1.07), AILE_GAUCHE=dict(VOLET_G=11.33), AILE_DROITE=dict(VOLET_D=11.33))
S = charge_pbr(["TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT", "AILE_GAUCHE", "AILE_DROITE", "FUSELAGE"], t)
for nom, (x0, y0, x1, y1) in Z.items():
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; d = a + (cx - p[7]) / p[6] * r - (cy - p[8]) / p[6] * h; q = np.linalg.norm(d); d /= q; r2 = r - (r @ d) * d; r2 /= np.linalg.norm(r2); H = 720; L = int(H * (x1 - x0) / (y1 - y0)); g = (y1 - y0) / 2 / (p[6] * q)
    K = camera(p[:3], d, r2, g); im, Q, mc, ma, F = rp(S, K, L, H, None, soleil=(-.55, .62, .35), ombre=True); im.save(MOI + "travail/jeucam_%s.png" % nom); n = np.unique(Q[Q >= 0], return_counts=True); fa = np.full(Q.shape, -1)
    noms = [(F[i]["module"], F[i]["noeud"], F[i]["mat"]) for i in range(len(F))]; U = sorted({noms[i] for i in n[0]}); np.savez_compressed(MOI + "travail/jeucam_%s.npz" % nom, Q=Q, noms=np.array(["%s|%s|%s" % x for x in noms]), alb=ma.astype(np.float32), comp=mc.astype(np.float32))
    B = A.crop((x0, y0, x1, y1)).resize((L, H), Image.LANCZOS); o = Image.new("RGB", (2 * L + 10, H + 36), (20, 20, 20)); o.paste(im.convert("RGB"), (0, 36)); o.paste(B, (L + 10, 36)); dd = ImageDraw.Draw(o); dd.text((8, 6), "nos fichiers, meme camera", font=FT, fill=(255, 255, 255)); dd.text((L + 18, 6), "capture du joueur dans le jeu", font=FT, fill=(255, 255, 255)); o.save(MOI + "travail/jeucam_%s_deux.png" % nom); print(nom, o.size, flush=True)
