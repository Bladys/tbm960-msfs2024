from rendu import *
S = charge(["FUSELAGE", "AILE_GAUCHE", "COCKPIT"], {})
L = []
for nom, v, e, ch, h in (("porte cabine fermee, ensemble", (.62, .08, -5.55), (3.0, .35, .10), .27, (0, 1, 0)), ("poignee de la porte cabine", (.66, .10, -5.44), (.75, .10, .05), .28, (0, 1, 0)), ("porte pilote fermee, ensemble", (.62, .18, -3.30), (3.0, .35, -.05), .20, (0, 1, 0)), ("poignee pilote et charnieres", (.67, .12, -3.15), (.85, .10, .0), .40, (0, 1, 0))):
    K = vers(np.array(v) + e, v, h, ch); im, Q = rend(S, K, 800, 640, None, soleil=(.8, .6, .1), force=1.1); L.append((nom, im)); print(nom); noms(S, Q, .01)
W = Image.new("RGB", (1608, 1340), (20, 20, 20)); D = ImageDraw.Draw(W)
for k, (n_, im) in enumerate(L): x, y = (k % 2) * 808, (k // 2) * 670; W.paste(im, (x, y + 26)); D.text((x + 8, y + 7), "nous : " + n_, fill=(240, 240, 240))
W.save(ICI + "v_ferme.png")
