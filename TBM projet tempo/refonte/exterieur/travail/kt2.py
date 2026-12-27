from cale_photo import *
from rendu import *
import time; t0 = time.time()
p = np.load("cam_kt.npy"); S = Scene(["FUSELAGE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE", "COCKPIT", "HELICE", "MOTEUR"], FERME, livree="RAYSTUDIO_N530VX", q=4096, saute=("GPU_CABLE", "CABLE_PP", "IMMAT")); print("scene", round(time.time() - t0, 1), flush=True)
R = Image.open(T + "ailes/recherche/photos_videos/TBM960_N330KT_2024-04-09_6000.jpg").convert("RGB")
for nom, C, L in (("pb", (2520, 1540, 3720, 2100), 1200), ("hub", (3240, 1560, 4560, 2240), 1200), ("nez", (1500, 1300, 4300, 2700), 1300)):
    o = vue(S, p, 6000, 4000, *C, L, W + "c_kt_%s_nous.png" % nom, soleil=(.45, .8, .35), ombres=True, ss=2); r = R.crop(C).resize(o.size, Image.LANCZOS); r.save(W + "c_kt_%s_vrai.png" % nom); Image.blend(o, r, .5).save(W + "c_kt_%s_mel.png" % nom); print(nom, o.size, round(time.time() - t0, 1), flush=True)
