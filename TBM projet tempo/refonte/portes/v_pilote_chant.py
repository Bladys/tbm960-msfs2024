from v_pilote import *
S = [s for s in S if s["noeud"].startswith(("PORTE_PIL", "PP_", "POR_", "VITRE_PIL"))]
o = lambda p: E[:3, :3] @ np.array(p, float) + E[:3, 3]; d = lambda v: R3 @ np.array(v, float)
L = []
for nom, v, e, ch in (("haut arriere", (.53, .56, -3.70), (-.40, .10, -.55), .30), ("milieu arriere", (.60, .28, -3.70), (-.35, .05, -.55), .30), ("bas arriere", (.57, -.08, -3.58), (-.30, -.10, -.55), .36), ("montant oblique", (.52, .50, -3.15), (-.55, .30, .15), .36)):
    K = vers(o(np.array(v) + e), o(v), h, ch); im, Q = rend(S, K, 800, 640, None, soleil=(.7, .6, -.4), force=.9); L.append((nom, im)); print(nom); noms(S, Q, .01)
W = Image.new("RGB", (1608, 1340), (20, 20, 20)); D = ImageDraw.Draw(W)
for k, (n_, im) in enumerate(L): x, y = (k % 2) * 808, (k // 2) * 670; W.paste(im, (x, y + 26)); D.text((x + 8, y + 7), "nous, porte pilote : " + n_, fill=(240, 240, 240))
W.save(ICI + "v_pilote_chant.png")
