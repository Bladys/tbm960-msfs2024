# essai de RELIEF_W sur les cartes cuites de l'essai 2 (1024) : temps, hauteurs, pente ; image du relief
import sys, os, time; sys.dont_write_bytecode = True
sys.path[:0] = [os.path.abspath("refonte/atelier/commun")]
import chemin, famille as FA, numpy as np
from PIL import Image
import peindre_moteur as PM, patine as PA, patine_aile as PF
from peindre_moteur import lineaire, lis, normale
T = os.path.abspath("refonte/essais/ailes"); PM.T = T; nom = "aile"
ORDRE = open(T + "/finitions_ordre.txt", encoding="utf-8").read().split("\n")
num = (np.round((np.asarray(Image.open(T + "/aile_finition.png").convert("RGB"))[..., 0].astype(np.float32) - .5) / 2) - 1).astype(np.int16)
F = PA.Feuille(T, nom, lineaire(lis(nom + "_couleur")), lis(nom + "_orm"), lis(nom + "_ao", "L"), num, ORDRE); print("px", F.px, "taille", num.shape, "boudins", int(F.est("degivreur").sum()))
t0 = time.time(); h = PF.RELIEF_W(F); print("%.1f s ; hauteur %.5f a %.5f in" % (time.time() - t0, h.min(), h.max()))
sy, sx = np.gradient(h, F.px); m = F.est("degivreur"); p = np.degrees(np.hypot(sx, sy))[m]; print("pente (deg) : 50 %% %.2f, 95 %% %.2f, max %.2f" % (np.percentile(p, 50), np.percentile(p, 95), p.max()))
i, j = np.nonzero(m); print("cadre", i.min(), i.max(), j.min(), j.max())
Image.fromarray(np.clip(128 + h * 127 / .0045, 0, 255).astype(np.uint8)).save("refonte/ailes/images/relief_boudins.png")
