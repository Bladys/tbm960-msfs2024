import sys, os, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/exterieur/travail"); sys.argv = sys.argv[:1]
import rendu; from rendu import Scene, regarde, rend; from PIL import Image
P = T + "refonte/avion/projet/"; rendu.PROJET = P; t = np.load(T + "refonte/assemblage/blancs_tri.npy")
c = Image.new("RGB", (1500, 1000))
for r, m in enumerate(("AILE_DROITE", "AILE_GAUCHE")):
    S = Scene([m], livree="RAYSTUDIO_N530VX", niveau=0, dossier=P + "model"); s = -1 if r == 0 else 1
    if r == 0: print("sommets", S.P[t].round(3).tolist()); print("matiere", [S.pieces[k]["mat"] for k in S.M[t]], "faces sous", len(S.P))
    for i, (o, v) in enumerate((((s * 5.6, .9, -5.4), (s * 5.55, -.05, -4.6)), ((s * 5.6, -1.0, -5.4), (s * 5.55, -.05, -4.6)))): c.paste(rend(S, regarde(o, v, .4), 750, 500)[0].convert("RGB"), (i * 750, r * 500))
c.save(T + "refonte/assemblage/images_jours/ail2.jpg", quality=92)
