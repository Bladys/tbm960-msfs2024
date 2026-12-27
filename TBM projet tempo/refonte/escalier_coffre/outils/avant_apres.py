"""avant_apres.py <sortie.jpg> [apres=apres_] : planche lisible par quelqu'un qui n'est pas du metier : une ligne par sujet, avant a gauche, apres a droite, meme angle."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
D = "refonte/escalier_coffre/images/"; O = dict(a.split("=") for a in sys.argv[2:]); PA = O.get("apres", "apres_")
L = [("Escalier de cabine déplié", "esc_deplie", None), ("Marches", "esc_marches", None), ("Escalier replié, vu de la cabine", "esc_replie_cabine", None), ("Coffre avant ouvert", "coffre_face", None), ("Fond du coffre", "coffre_fond", None),
     ("Porte du coffre, dedans", "coffre_porte", None), ("Prise de parc, trappe ouverte", "gpu", None), ("Marchepied du pilote", "mp", None), ("Issue de secours, vue de la cabine", "issue_cabine", None), ("Issue de secours déposée", "issue_deposee_dedans", None)]
W, H = 900, 580; f = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", n); g = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n); m = 16; ht = 46; L = [q for q in L if os.path.exists(D + "avant_" + q[1] + ".png") and os.path.exists(D + PA + q[1] + ".png")]
P = Image.new("RGB", (2 * W + 3 * m, 64 + len(L) * (H + ht + m)), (247, 247, 245)); d = ImageDraw.Draw(P); d.text((m, 12), "Avant", font=g(34), fill=(90, 90, 90)); d.text((W + 2 * m, 12), "Après", font=g(34), fill=(20, 90, 40)); y = 64
def pose(n, x, y, c):
    im = Image.open(D + n + ".png").convert("RGB")
    if c: im = im.crop([int(v * s) for v, s in zip(c, (im.width, im.height) * 2)])
    k = max(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); a, b = (im.width - W) // 2, (im.height - H) // 2; P.paste(im.crop((a, b, a + W, b + H)), (x, y))
for t, n, c in L:
    d.text((m, y + 6), t, font=f(26), fill=(30, 30, 30)); y += ht; pose("avant_" + n, m, y, c); pose(PA + n, W + 2 * m, y, c); y += H + m
P.save(sys.argv[1], quality=88); print(P.size, len(L), "sujets")
