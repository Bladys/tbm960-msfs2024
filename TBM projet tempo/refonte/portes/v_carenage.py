from pointe import *
S = charge(["FUSELAGE", "AILE_GAUCHE"])
L = []
VUES = [("bout du carenage fixe, de dehors et de l'arriere", (.66, -.42, -5.00), (.75, .30, -.95), .30, (0, 1, 0)), ("dessous arriere de la porte (lisere blanc)", (.47, -.50, -5.85), (.85, .45, .35), .30, (0, 1, 0)), ("coin de carenage porte par la porte, coin avant", (1.50, 1.36, -5.12), (.10, -.55, .85), .36, (0, 1, 0)), ("dessous du coin de carenage, vu du sol", (1.50, 1.33, -5.45), (.55, -.95, .10), .42, (1, 0, 0))]
KK = []
for nom, v, e, ch, h in VUES:
    K = vers(np.array(v) + e, v, h, ch); im, Q = rend(S, K, 800, 640, None, soleil=(.8, .6, .0), force=1.0); L.append((nom, im)); KK.append(K)
W = Image.new("RGB", (1608, 1340), (20, 20, 20)); D = ImageDraw.Draw(W)
for k, (n_, im) in enumerate(L): x, y = (k % 2) * 808, (k // 2) * 670; W.paste(im, (x, y + 26)); D.text((x + 8, y + 7), "nous : " + n_, fill=(240, 240, 240))
W.save(ICI + "v_carenage.png"); np.save(ICI + "v_carenage_cam.npy", np.array(KK))
