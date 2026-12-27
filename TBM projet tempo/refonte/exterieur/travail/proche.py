"""proche.py : gros plans supplementaires"""
from vues import *
V2 = dict(
 carenage_ar=((3.9, -.55, -5.9), (3.0, -.42, -4.75), .22, (.6, .7, -.3)),
 carenage_cote=((5.2, -.35, -4.7), (3.0, -.42, -4.6), .20, (.6, .7, .3)),
 fente_bas=((3.2, -1.1, -4.9), (3.3, -.32, -4.33), .22, (.6, .3, -.3)),
 feu_g=((7.4, .35, -2.6), (6.35, .02, -3.45), .22, (.6, .7, .3)),
 ventre_trappe=((1.0, -1.0, -.4), (.15, -.6, -1.3), .32, (.6, .5, .3)),
 joint_capot=((1.3, 1.1, -1.5), (.45, .42, -1.95), .16, (.6, .7, .3)),
 plaquette=((1.3, .55, -4.75), (.57, .36, -4.85), .20, (.6, .7, .3)),
 pied_stab=((.9, .85, -9.0), (.15, .42, -9.35), .34, (.6, .7, .3)),
 cone_plat=((.8, .55, -10.6), (.06, .42, -9.8), .30, (.6, .7, -.4)),
 goutt=((1.5, 1.4, -5.6), (.35, .78, -5.5), .30, (.6, .7, .3)))
if __name__ == "__main__":
    S = Scene(MOD, FERME, livree="RAYSTUDIO_N530VX" if "blanc" not in sys.argv else None, q=4096)
    for n in sys.argv[1].split(","):
        o, v, g, so = V2[n]; K = regarde(o, v, g); im, Q, Z = rend(S, K, 1200, 800, W + "pr_%s.png" % n, soleil=so, ombres=True, ss=2); print(n, round(time.time() - t0, 1)); noms(S, Q, .01)
