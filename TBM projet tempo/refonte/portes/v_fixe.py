from rendu import *
S = charge(["FUSELAGE", "AILE_GAUCHE"])
L = []
for nom, o, v, ch in (("bout du carenage fixe, vu de la marche (oeil a 1,3 m au-dessus)", (.95, .75, -5.35), (.62, -.56, -5.06), .14), ("bout du carenage fixe, vu de cote, debout", (2.4, .55, -5.2), (.68, -.52, -5.05), .11)):
    K = vers(o, v, (0, 1, 0), ch); im, Q = rend(S, K, 800, 640, None, soleil=(.8, .6, .0), force=1.0); L.append((nom, im)); print(nom); noms(S, Q, .003)
W = Image.new("RGB", (1608, 670), (20, 20, 20)); D = ImageDraw.Draw(W)
for k, (n_, im) in enumerate(L): W.paste(im, (k * 808, 26)); D.text((k * 808 + 8, 7), "nous : " + n_, fill=(240, 240, 240))
W.save(ICI + "v_fixe.png")
