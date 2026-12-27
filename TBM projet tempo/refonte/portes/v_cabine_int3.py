from cale_vrai import *
f = T + "fuselage/recherche/portes/cab960_porte.jpg"; im0 = Image.open(f).convert("RGB"); L, H = im0.size
X = [(0.595, 0.252, -5.206), (0.596, 0.253, -5.12), (.566, .262, -5.30), (.566, .262, -5.575), (.575, .330, -4.928), (.60, .337, -5.46), (.60, .358, -4.69)]
Y = [(465, 640), (541, 655), (378, 570), (212, 548), (825, 480), (328, 442), (1385, 592)]
K = cale(X, Y, L, H, (-.10, .60, -4.4), (.58, .28, -5.2), champ0=.45, poids=.3)
def garde(n, m, V):
    c = V.mean(1)
    if n == "CABINE_MESH": return (c[:, 0] > .50) | (c[:, 1] > .62) | ((c[:, 0] > .44) & (c[:, 1] > .18))
    return np.ones(len(V), bool)
S = charge(["FUSELAGE"], {}, garde=garde); w = 1100; h = round(w * H / L); im, Q = rend(S, K, w, h, None, soleil=(-.5, .8, .2), force=.7); noms(S, Q, .01); cote(im, im0.resize((w, h), Image.LANCZOS), ICI + "cote_vrai960_cabine_dedans.png", ("nous, porte cabine fermee, dedans (rendu, sieges retires)", "vrai TBM 960 (image officielle Daher)"))
