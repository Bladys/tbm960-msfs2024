from vraie import *
import time; t0 = time.time(); q = np.load("cam_kt3.npy"); R = Image.open(T + "ailes/recherche/photos_videos/TBM960_N330KT_2024-04-09_6000.jpg").convert("RGB")
S = Scene(["FUSELAGE", "CAPOT", "AILE_GAUCHE", "COCKPIT"], FERME, livree=None if "blanc" in sys.argv else "RAYSTUDIO_N530VX", q=4096, saute=("GPU_CABLE", "CABLE_PP", "IMMAT"))
Z = dict(f1=(3750, 1690, 3990, 1940), pointe=(2950, 1840, 3290, 2060), haut=(3180, 1600, 3480, 1800), karman=(3330, 2360, 3730, 2660), boudin=(4000, 2360, 4700, 2760), naca=(2320, 2560, 2760, 2760), poignee=(3520, 2060, 3660, 2110), loquet=(1830, 2180, 2200, 2400))
for n in sys.argv[1].split(","):
    C = Z[n]; L = 760; o = vue_d(S, q, C, L, 6000, 4000, ss=2, soleil=(.45, .8, .35), ombres=True); r = R.crop(C).resize(o.size, Image.LANCZOS); planche([o, r], W + "kz_%s.png" % n, o.size[1], titres=["NOUS", "VRAI 960 N330KT"], col=2); print(n, round(time.time() - t0, 1), flush=True)
