from vraie import *
import time; t0 = time.time(); q = np.load("cam_kt3.npy"); R = Image.open(T + "ailes/recherche/photos_videos/TBM960_N330KT_2024-04-09_6000.jpg").convert("RGB")
S = Scene(["FUSELAGE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE", "COCKPIT", "HELICE", "MOTEUR", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT"], FERME, livree="RAYSTUDIO_N530VX", q=4096, saute=("GPU_CABLE", "CABLE_PP", "IMMAT")); print("scene", round(time.time() - t0, 1), flush=True)
Z = dict(tout=((200, 900, 5600, 3300), 1300), pb=((2520, 1540, 3720, 2100), 1200), hub=((3240, 1560, 4560, 2240), 1200), karman=((3200, 2200, 4700, 2800), 1200), derive=((4600, 880, 5560, 2300), 700), capot=((900, 1850, 2700, 2850), 1200))
for n in sys.argv[1].split(","):
    C, L = Z[n]; o = vue_d(S, q, C, L, 6000, 4000, ss=1 if n == "tout" else 2, soleil=(.45, .8, .35), ombres=True); o.save(W + "k_%s_nous.png" % n); r = R.crop(C).resize(o.size, Image.LANCZOS); r.save(W + "k_%s_vrai.png" % n); Image.blend(o, r, .5).save(W + "k_%s_mel.png" % n); print(n, o.size, round(time.time() - t0, 1), flush=True)
