# -*- coding: utf-8 -*-
"""plafond_scene.py : assemblage EN MEMOIRE porte + mecanisme + cabine (essai_montage/neuf.npz, lu, jamais ecrit ; memes .blend que sortie/) + fuselage et cockpit montes + le poste neuf dont coque_plafond.blend. Fournit scene(), et en ligne de commande : <mode> <largeur> vue...  -> img/poste/plafond_<vue>_<mode>.jpg (rendus calcules hors du jeu)."""
import sys, os, numpy as np
sys.dont_write_bytecode = True; T = "H:/TBM 980/TBM 960/TBM projet tempo/"; W = T + "refonte/porte6/"; os.environ["ESSAI"] = "apres"
arg = sys.argv[1:] if __name__ == "__main__" else ["jeu", "1000"]; sys.path[:0] = [W + "src", os.environ.get("ESSAI_DIR", W + "essai_montage"), W + "src/poste/outils", W + "src/poste/coque/src"]
import montage, rendu
sys.argv = ["x", "neuf", arg[0], "x"]; import vues_poste as VP; sys.argv = sys.argv[:1]
VP.ZN["coque"] = os.environ.get("COQUE", W + "src/poste/coque/plafond_neuf.npz"); VP.SUR.insert(0, W + "src/poste/coque/sortie/" + os.environ.get("CARTES", "texture_plafond") + "/")
for k in ("CKP_COQUE__GARNITURE",):
    if "GRAIN" not in os.environ: VP.GR.pop(k, None)      # le grain n'est pas pose sur les pieces neuves de la porte dans cet assemblage : on l'ote des deux cotes pour comparer les teintes
_K = montage.NK
for k in _K:
    if k["src"] == "coque": k["module"] = "RETIRE"      # bande de l'ancien plafond gardee par l'essai du coordinateur : remplacee par le panneau neuf
_l = rendu.Scene.__mro__[1].lance
def _lance(self, *a, **k):
    for i in range(5):
        try: return _l(self, *a, **k)
        except AssertionError:
            if i == 4: raise
rendu.Scene.lance = _lance      # le calcul de rayons echoue parfois (carte graphique partagee) : on recommence, comme jours.py
def scene(mods=("FUSELAGE", "EMPENNAGE", "PORTES", "CABINE", "CAPOT", "COCKPIT", "AILE_GAUCHE", "AILE_DROITE")): return VP.ScenePoste(list(mods))
SOLEIL = eval(os.environ.get('SOLEIL', '(.25, -.75, -.45)'))      # lampe d atelier par dessous : le calcul n a pas de lumiere renvoyee, un plafond eclaire par le vrai soleil y serait noir
IN = .0254; h = lambda x, y, a: (x * IN, y * IN, a * IN)
V = dict(pieds_g=(h(6, 12, -128), h(21.5, -5, -110), .55), pieds_d=(h(-6, 12, -128), h(-21.5, -5, -110), .55), pieds_bas_g=(h(8, -9, -117), h(21.5, -4, -109), .75), pieds_bas_d=(h(-8, -9, -117), h(-21.5, -4, -109), .75), oeil_g=(h(12.6, 20, -140), h(20, -4, -111), .4), oeil_d=(h(-12.6, 20, -140), h(-20, -4, -111), .4), bouche_g=(h(10, 1, -116), h(22, -.4, -111.9), .3), bouche_d=(h(-10, 1, -116), h(-22, -.4, -111.9), .3), oeil_croise=(h(12.6, 22, -140), h(-20, -4, -111), .4), haut=(h(2, 17, -141), h(0, 31, -137.5), 1.15), arriere=(h(4, 21, -126), h(0, 30, -165), .85), montant=(h(9, 22.3, -142.5), h(0, 27, -118), .62), cote=(h(-6, 19, -138), h(13, 29.5, -134), .55), ref09=(h(-14, 22, -146), h(1, 24, -112), .62), ref10=(h(0, 15, -160), h(0, 29, -128), .8), joint=(h(3, 23, -150), h(9, 31.5, -168), .5), coin=(h(4, 22, -137), h(14, 28.8, -126.5), .38), avant=(h(3, 21.5, -138), h(8, 29.5, -127), .5), avant_c=(h(-2, 22, -138), h(0, 30, -126), .5), pointe=(h(4, 22.5, -128), h(0, 25.5, -114), .3), couloir=(h(0, 20, -190), h(0, 27, -140), .6))
if __name__ == "__main__":
    S = scene(); print("triangles", len(S.P), flush=True); L = int(arg[1])
    for v in arg[2:]: o, t, c = V[v]; rendu.rend(S, rendu.regarde(o, t, c), L, int(L * .62), W + "img/poste/%s_%s_%s.jpg" % (os.environ.get("PREF", "plafond"), v, arg[0]), soleil=SOLEIL, mode=arg[0], ombres=False); print(v, flush=True)
