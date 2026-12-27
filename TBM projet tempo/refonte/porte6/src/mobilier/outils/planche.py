# planche avant / apres / vrai avion.   planche.py [etat=apres]
import sys
from PIL import Image, ImageDraw, ImageFont
E = (sys.argv[1:] or ["apres"])[0]; D = "refonte/porte6/img/mobilier/"; R = "cockpit_d/cabine/images/"; W, H = 640, 427; P = lambda t: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", t)
L = [("F1  Ceinture ventrale", "c12", "Avant : la sangle est invisible, seule la boucle flotte.", "Après : sangle noire pleine, chant de 2 mm, visible de tous les sièges.", ("20_aopa_siege_arriere_porte.jpg", (150, 900, 1100, 1534)), "Vrai 960 (AOPA) : sangle noire posée sur l'assise."),
     ("F4  Bretelle", "bret", "Avant : elle s'arrête à un anneau vide.", "Après : boucle, languette, sangle jusqu'au pli de l'assise, passant.", ("11_daher_sieges_arriere_filet.jpg", (170, 400, 860, 860)), "Vrai 960 (Daher) : ferrure chromée, languette, sangle qui pend."),
     ("M2  Jonction assise et dossier", "z_jonction", "Avant : l'assise entre dans le dossier, plis réguliers.", "Après : creux net entre les deux, bas du dos lisse.", ("20_aopa_siege_arriere_porte.jpg", (560, 1180, 1160, 1580)), "Vrai 960 (AOPA) : bourrelet lisse, creux sombre."),
     ("F3  Moquette", "f1", "Avant : rainures tous les 93 mm, grain en cailloux.", "Après : sol uni, deux joints fins, même moquette que le poste.", ("../../../cockpit/recherche/photos/images/13a_plancher_sangle_secours_train.png", (0, 25, 480, 345)), "Vrai 960 (poste) : velours ras, uni."),
     ("M3  Escalier replié", "esc", "Avant : dessous noirs, limons ternes.", "Après : cuir du bas de paroi, limons chromés, double piqûre.", ("21_guide_london.jpg", (900, 440, 1380, 760)), "Vrai 960 (guide Daher) : même cuir que la paroi."),
     ("L1  Accoudoir central", "a1", "Avant : lame étroite, sans attache.", "Après : plus large, descend entre les assises, chape visible.", ("11_daher_sieges_arriere_filet.jpg", (640, 380, 1240, 780)), "Vrai 960 (Daher) : console rembourrée, capuchon chromé."),
     ("Gros plan du haut du dossier", "z_haut", "Avant.", "Après : coutures, piqûres et plis fins gardés.", ("11_daher_sieges_arriere_filet.jpg", (230, 380, 780, 747)), "Vrai 960 (Daher)."),
     ("Gros plan du bas du dossier", "z_bas", "Avant : rangée de plis verticaux réguliers.", "Après : quelques plis irréguliers, couture des reins gardée.", ("20_aopa_siege_arriere_porte.jpg", (420, 1060, 1200, 1580)), "Vrai 960 (AOPA)."),
     ("Vue d'ensemble", "c05", "Avant.", "Après.", ("04_n960mr_vers_avant.jpg", (150, 200, 850, 667)), "Vrai 960 (N960MR), intérieur noir.")]
B = Image.new("RGB", (3 * W + 40, 120 + len(L) * (H + 74)), (245, 245, 243)); d = ImageDraw.Draw(B); d.text((10, 8), "Mobilier de cabine : avant, après, vrai avion", (20, 20, 20), P(34)); d.text((10, 58), "Les deux premières colonnes sont des rendus calculés hors du jeu, au même point de vue. Rien ici n'a encore été vu dans le jeu.", (150, 40, 20), P(22))
for k, t in enumerate(("AVANT (copie 5)", "APRÈS", "VRAI TBM 960")): d.text((10 + k * (W + 10), 88), t, (20, 20, 20), P(22))
for i, (t, v, a, b, (f, c), r) in enumerate(L):
    y = 120 + i * (H + 74); I = [Image.open(D + "avant_%s_jeu.jpg" % v), Image.open(D + "%s_%s_jeu.jpg" % (E, v)), Image.open(R + f).convert("RGB").crop(c)]
    for k, im in enumerate(I): im = im.convert("RGB"); s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s + .5), round(im.height * s + .5)), Image.LANCZOS); x0, y0 = (im.width - W) // 2, (im.height - H) // 2; B.paste(im.crop((x0, y0, x0 + W, y0 + H)), (10 + k * (W + 10), y + 34))
    d.text((10, y + 2), t, (20, 60, 120), P(24)); [d.text((10 + k * (W + 10), y + H + 36), s, (30, 30, 30), P(19)) for k, s in enumerate((a, b, r))]
if E == "forme": d.rectangle((0, 50, B.width, 118), fill=(190, 30, 20)); d.text((10, 62), "APERÇU DE FORME, PAS ENCORE PEINT : le cuir sans coutures et l'ancienne moquette ne sont pas le résultat.", (255, 255, 255), P(30))
B.save(D + "planche.jpg", quality=88); print(B.size)
