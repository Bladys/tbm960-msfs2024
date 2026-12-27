# -*- coding: utf-8 -*-
"""Notre siege du poste, meme vue que la cible, sans puis avec carte de detail (0, .25, .5, .75, 1) : contraste du grain mesure comme sur la cible (images/ : cible 8 a 14 %)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from scipy import ndimage as nd
from cote_a_cote_outil import cote
O = MOI + "images/"; S = charge(["COCKPIT"], scene.FERME, lambda n, m: n.startswith(("SIE_005_01", "SIE_013_01", "SIE_006_01")))
cuir = lambda c: np.clip((c @ np.array((.2126, .7152, .0722)) - .30) / .12, 0, 1) * (c.max(1) - c.min(1) < .45)
def noir(s, c): g = cuir(c)[:, None]; return c * (1 - g) + g * (c / .68) * np.array((.013, .0155, .020))
DN, DC = (np.asarray(Image.open(O + "detail_cuir_%s.png" % q)) for q in ("NORM", "COMP")); UVS = 4096 / 3.75 / 64
def contraste(im, b):
    G = (np.asarray(im).astype(float) / 255) @ [.2126, .7152, .0722]; H = G - nd.gaussian_filter(G, 6); x0, y0, x1, y1 = b; return 100 * H[y0:y1, x0:x1].std() / G[y0:y1, x0:x1].mean()
K = regarde((1.38, .13, -3.36), (.53, -.16, -3.41), .235); Z = dict(flanc=(450, 430, 850, 490), dessus=(330, 280, 600, 330), coin=(160, 330, 240, 430)); R = {}
if __name__ == "__main__":
    for t, f in ((noir, "noir"), (None, "beige")):
        for e in (0, .25, .5, .75, 1.):
            im, _, _ = rend(S, K, 1247, 871, None, x2=2, teinte=t, force=.25 if t else .6, detail=(lambda s: dict(norm=DN, comp=DC, uvscale=UVS, scale=e, masque=cuir)) if e else None); R[f, e] = im; print(f, "echelle du relief", e, " contraste :", {k: round(contraste(im, b), 1) for k, b in Z.items()})
    c = Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB"); print("cible : face", round(contraste(c, (60, 400, 260, 500)), 1), "clair", round(contraste(c, (540, 385, 720, 440)), 1), "bas droite", round(contraste(c, (820, 480, 1000, 560)), 1))
    g = lambda v: min(255, int(255 * (v / 255) ** .6)); b = (300, 300, 700, 520); cote([("nous, sans carte de detail", R["noir", 0].crop(b)), ("nous, detail 0,5", R["noir", .5].crop(b)), ("nous, detail 1,0", R["noir", 1.].crop(b)), ("cible", c.crop((420, 330, 820, 550)))], O + "essai_detail_noir.png", 330, g)
    cote([("nous, sans carte de detail", R["beige", 0].crop(b)), ("nous, detail 0,5", R["beige", .5].crop(b)), ("nous, detail 1,0", R["beige", 1.].crop(b))], O + "essai_detail_beige.png", 330)
