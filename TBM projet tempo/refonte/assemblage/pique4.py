import sys, os
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/exterieur/travail"); sys.argv = sys.argv[:1]
import rendu; from rendu import Scene, regarde, rend; from PIL import Image
P = T + "refonte/avion/projet/"; rendu.PROJET = P; c = Image.new("RGB", (1600, 1000))
for r, L in enumerate(("NOIR_INTEGRAL", "RAYSTUDIO_N530VX")):
    S = Scene(["AILE_DROITE", "AILE_GAUCHE"], livree=L, niveau=0, dossier=P + "model")
    for i, (o, v) in enumerate((((0, 9, -4.41), (0, 0, -4.4)), ((0, -9, -4.41), (0, 0, -4.4)))): c.paste(rend(S, regarde(o, v, .45), 800, 500, soleil=(.3, .9 if i == 0 else -.9, .3))[0].convert("RGB"), (i * 800, r * 500))
c.save(T + "refonte/assemblage/images_jours/ail5.jpg", quality=92)
