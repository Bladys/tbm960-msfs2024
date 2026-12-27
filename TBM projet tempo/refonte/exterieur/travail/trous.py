from rendu import *
MOD = ["FUSELAGE", "CAPOT", "AILE_GAUCHE", "TRAIN", "TRAIN_GAUCHE", "MOTEUR"]
import time; t0 = time.time()
for lv in ("RAYSTUDIO_N530VX", None):
    S = Scene(MOD, dict(FUSELAGE={}, TRAIN=dict(TRAIN_AVANT=0.0), TRAIN_GAUCHE=dict(TRAIN_PRINCIPAL_G=6.66)), livree=lv, q=4096)
    rend(S, regarde((.75, -1.35, -1.35), (.12, -.62, -1.72), .30), 1200, 800, W + "trou_%s.png" % ("noir" if lv else "blanc"), soleil=(.5, -.6, .3), mode="jeu", relief=True, ombres=True, ss=2); print(round(time.time() - t0, 1), flush=True)
