"""vues.py nom[,nom...] [modes=jeu,zebre,maille] : vues de controle de la peau exterieure"""
import time; t0 = time.time()
from rendu import *
MOD = ["FUSELAGE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT"]
#           oeil                 vise                  champ  soleil
V = dict(
 pb_avant=((1.1, 1.35, -1.3), (0.05, .62, -2.95), .32, (.6, .8, .5)),
 pb_gauche=((1.9, 1.15, -2.2), (.35, .56, -3.05), .30, (.6, .8, .5)),
 pb_dessus=((.3, 2.6, -2.4), (.05, .7, -3.0), .30, (.6, .8, .5)),
 pb_pied=((.75, .95, -2.05), (.1, .42, -2.62), .28, (.6, .8, .5)),
 hublots=((2.6, .75, -4.6), (.6, .45, -4.6), .32, (.6, .7, .3)),
 hublot_f1=((1.35, .75, -3.95), (.6, .5, -4.07), .30, (.6, .7, .3)),
 toit=((1.3, 2.3, -4.6), (0, .85, -4.6), .55, (.6, .7, .3)),
 karman_av=((2.6, .7, -1.7), (.8, -.35, -3.4), .30, (.6, .7, .3)),
 karman_dessus=((2.4, 1.0, -4.1), (.75, -.4, -3.9), .36, (.6, .7, .3)),
 karman_ar=((2.3, .55, -6.4), (.7, -.4, -4.9), .30, (.6, .7, -.3)),
 karman_bas=((2.0, -1.25, -5.8), (.6, -.6, -4.4), .42, (.6, .3, -.3)),
 empen_g=((3.2, 1.5, -7.6), (.3, .7, -9.4), .32, (.6, .7, .3)),
 empen_ar=((1.6, 1.3, -11.8), (.1, .7, -9.8), .34, (.6, .7, -.4)),
 derive_pied=((2.1, 1.7, -6.6), (0, .95, -7.9), .34, (.6, .7, .3)),
 stab_bout=((3.4, 1.25, -8.6), (2.3, .7, -9.6), .26, (.6, .7, .3)),
 cone_ar=((1.1, .75, -11.2), (0, .55, -9.9), .30, (.6, .7, -.4)),
 ventre_av=((1.1, -1.25, -1.7), (0, -.68, -3.0), .55, (.5, .3, .3)),
 ventre_ar=((1.2, -1.3, -6.0), (0, -.55, -7.6), .45, (.5, .3, .3)),
 aile_dessus=((4.2, 2.4, -6.2), (3.2, -.15, -4.0), .5, (.6, .7, -.3)),
 bout_g=((7.6, .9, -2.4), (6.1, .15, -3.8), .32, (.6, .7, .3)),
 bout_haut=((7.4, .75, -5.6), (6.2, .25, -4.2), .30, (.6, .7, -.3)),
 radar=((5.8, .55, -1.9), (4.6, -.05, -3.1), .32, (.6, .7, .3)),
 volet_rentre=((3.2, .6, -6.6), (2.6, -.35, -4.5), .32, (.6, .7, -.3)),
 aile_dessous=((3.6, -1.35, -5.9), (2.9, -.4, -4.0), .55, (.6, .3, -.3)),
 capot_g=((2.3, .5, -.2), (.4, 0, -1.2), .42, (.6, .7, .3)),
 capot_ar=((1.8, .9, -1.3), (.5, .3, -1.95), .30, (.6, .7, .3)),
 capot_av=((1.1, .35, 1.3), (.1, -.05, -.4), .40, (.5, .7, .5)),
 capot_bas=((1.1, -1.2, .4), (.05, -.45, -.9), .50, (.5, .3, .5)),
 queue_bas=((1.7, -.7, -6.3), (.1, -.3, -7.8), .36, (.6, .5, .3)))
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if "=" not in x][0].split(","); O = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); modes = O.get("modes", "jeu,zebre").split(","); tp = {}
    for x in O.get("temps", "").split(";"):
        if x: m, an, s = x.split(":"); tp.setdefault(m, {})[an] = float(s)
    base = {k: dict(v) for k, v in FERME.items()}
    for m, d in tp.items(): base.setdefault(m, {}).update(d)
    S = Scene(O["mod"].split(",") if "mod" in O else MOD, base, livree=O.get("livree", "RAYSTUDIO_N530VX") or None, q=int(O.get("q", 2048)), niveau=int(O.get("niv", 0))); suf = O.get("suf", "")
    for n in a:
        o, v, g, so = V[n]; K = regarde(o, v, g)
        for m in modes:
            im, Q, Z = rend(S, K, 1200, 800, W + "vu_%s_%s%s.png" % (n, m, suf), soleil=so, mode="zebre" if m == "zebre0" else m, relief=m != "zebre0", ombres=m == "jeu", ss=2 if m == "jeu" and O.get("ss", "2") == "2" else 1)
            print(n, m, round(time.time() - t0, 1), "s", flush=True)
