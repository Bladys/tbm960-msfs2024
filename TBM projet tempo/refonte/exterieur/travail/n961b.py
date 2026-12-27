from vraie import *
import time; t0 = time.time(); q = np.load("cam_n961_tout.npy"); R = Image.open(T + "ailes/recherche/photos_videos/TBM960_N961PG_2024-04-13_avant_droite_6000.jpg").convert("RGB")
S = Scene(["FUSELAGE", "CAPOT", "HELICE", "AILE_DROITE", "TRAIN", "TRAIN_DROIT", "TRAIN_GAUCHE", "COCKPIT"], FERME, livree=None if "blanc" in sys.argv else "RAYSTUDIO_N530VX", q=4096, saute=("GPU_CABLE", "CABLE_PP", "IMMAT"))
Z = dict(tout=(100, 900, 5900, 2900), cabine=(2250, 1560, 4250, 2150), vitre=(3250, 1560, 4050, 1960), bout=(700, 1950, 1700, 2350), derive=(1150, 980, 1950, 1580), queue=(550, 1550, 2050, 2050), boudin=(2300, 2080, 3650, 2420), nez=(4500, 1750, 5750, 2450), hub=(2250, 1660, 3250, 2000), karman=(2500, 2150, 3700, 2450))
suf = "" if "blanc" in sys.argv else "_noir"
for n in sys.argv[1].split(","):
    C = Z[n]; L = 1200 if n == "tout" else 1000; o = vue_d(S, q, C, L, 6000, 4000, ss=1 if n == "tout" else 2, soleil=(-.35, .85, .45), ombres=True); r = R.crop(C).resize(o.size, Image.LANCZOS); o.save(W + "p_%s_nous%s.png" % (n, suf)); r.save(W + "p_%s_vrai.png" % n); Image.blend(o, r, .5).save(W + "p_%s_mel%s.png" % (n, suf)); print(n, round(time.time() - t0, 1), flush=True)
