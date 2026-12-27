from rendu import *
O2 = dict(FUSELAGE=dict(PORTE_CABINE=0., PORTE_PILOTE=0., PORTE_COFFRE=3.33, TRAPPE_GPU=2.0))
S = charge(["FUSELAGE", "CAPOT"], O2)
L = []
for nom, v, e, ch, h in (("porte du coffre ouverte, vue de l'arriere en bas", (.78, .10, -2.11), (1.05, -.30, -1.15), .40, (0, 1, 0)), ("dedans de la porte et charniere", (.88, .28, -2.11), (.35, -.85, .10), .42, (1, 0, 0)), ("cadre et compartiment", (.55, -.06, -2.11), (1.0, .28, .20), .36, (0, 1, 0)), ("trappe de la prise de parc ouverte", (.44, -.58, -1.77), (.75, .12, -.25), .30, (0, 1, 0))):
    K = vers(np.array(v) + e, v, h, ch); im, Q = rend(S, K, 800, 640, None, soleil=(.8, .6, -.1), force=1.0); L.append((nom, im)); print(nom); noms(S, Q, .01)
W = Image.new("RGB", (1608, 1340), (20, 20, 20)); D = ImageDraw.Draw(W)
for k, (n_, im) in enumerate(L): x, y = (k % 2) * 808, (k // 2) * 670; W.paste(im, (x, y + 26)); D.text((x + 8, y + 7), "nous : " + n_, fill=(240, 240, 240))
W.save(ICI + "v_soute.png")
