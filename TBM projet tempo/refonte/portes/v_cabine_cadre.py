from rendu import *
S = charge(["FUSELAGE", "AILE_GAUCHE", "COCKPIT"])
L = []
for nom, v, e, ch, h in (("montant avant et main courante", (.60, .10, -5.02), (1.0, .55, -1.05), .42, (0, 1, 0)), ("montant arriere, verin, poulies", (.60, .15, -6.06), (1.0, .45, .95), .42, (0, 1, 0)), ("seuil, gaches, haut de l'escalier", (.55, -.44, -5.50), (.95, .75, .05), .42, (0, 1, 0)), ("haut du cadre et charniere", (.42, .80, -5.50), (.75, -.75, .35), .42, (0, 1, 0))):
    K = vers(np.array(v) + e, v, h, ch); im, Q = rend(S, K, 800, 640, None, soleil=(.8, .6, .0), force=1.0); L.append((nom, im)); print(nom); noms(S, Q, .01)
W = Image.new("RGB", (1608, 1340), (20, 20, 20)); D = ImageDraw.Draw(W)
for k, (n_, im) in enumerate(L): x, y = (k % 2) * 808, (k // 2) * 670; W.paste(im, (x, y + 26)); D.text((x + 8, y + 7), "nous, cadre de la porte cabine : " + n_, fill=(240, 240, 240))
W.save(ICI + "v_cabine_cadre.png")
