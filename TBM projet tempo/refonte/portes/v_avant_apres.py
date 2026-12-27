# -*- coding: utf-8 -*-
"""Porte pilote : avant l'integration du poste (avion/projet), aujourd'hui, et le vrai 960, sous l'angle de la photo F-HAHF."""
import rendu
from cale_vrai import *
f = T + "fuselage/recherche/portes/hahf_pilote.jpg"; im0 = Image.open(f).convert("RGB"); L, H = im0.size; i = .0254
X = [va(E, (.541, .587, -3.724)), va(E, (.62, .302, -3.711)), va(E, (.566, -.0635, -3.584)), (.566, -.0635, -3.584), (24.65 * i, -14.45 * i, -128.76 * i), (25.75 * i, -12.04 * i, -135.14 * i), (25.75 * i, -11.69 * i, -142.04 * i), (25.75 * i, -11.53 * i, -148.63 * i)]
Y = [(228, 500), (172, 798), (305, 1158), (997, 1042), (743, 1316), (897, 1256), (1057, 1249), (1211, 1243)]
K = cale(X, Y, L, H, (9., .6, -3.6), (.6, .0, -3.3)); np.save(ICI + "cam_hahf_pilote.npy", K); w = 1500; h = round(w * H / L); b = (120, 340, 860, 1440); I = []
P0 = rendu.P
for nom, p, mod in (("AVANT l'integration du poste (24/12, 17 h 34)", T + "avion/projet/", ["FUSELAGE"]), ("AUJOURD'HUI (0.7.0 + poste detaille)", P0, ["FUSELAGE", "COCKPIT"])):
    rendu.P = p; S = charge(mod); im, Q = rend(S, K, w, h, None, soleil=(.75, .6, .3), force=1.1); I.append((nom, im.crop(b)))
rendu.P = P0; I.append(("vrai TBM 960 F-HAHF", im0.resize((w, h), Image.LANCZOS).crop(b))); ww, hh = b[2] - b[0], b[3] - b[1]; W = Image.new("RGB", (3 * ww + 16, hh + 26), (20, 20, 20)); Dr = ImageDraw.Draw(W)
for k, (n, im) in enumerate(I): W.paste(im, (k * (ww + 8), 26)); Dr.text((k * (ww + 8) + 8, 7), n, fill=(240, 240, 240))
W.save(ICI + "cote_avant_apres_pilote.png"); print(W.size)
