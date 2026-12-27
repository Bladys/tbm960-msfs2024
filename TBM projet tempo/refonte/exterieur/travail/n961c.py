from vraie import *
q = np.load("cam_n961_tout.npy"); R = Image.open(T + "ailes/recherche/photos_videos/TBM960_N961PG_2024-04-13_avant_droite_6000.jpg").convert("RGB")
S = Scene(["FUSELAGE", "CAPOT", "AILE_DROITE", "TRAIN_DROIT"], FERME, livree=None, q=4096, saute=("GPU_CABLE", "CABLE_PP", "IMMAT"))
Z = dict(racine=(3150, 2170, 3600, 2370), palette=(2180, 2120, 2540, 2300), bout=(950, 1980, 1700, 2350), grille=(1700, 1950, 2200, 2130), derive_h=(1150, 1000, 1500, 1280), quille=(1500, 1700, 2300, 2150), porte=(2700, 1560, 3100, 2000), capot=(4500, 1800, 5350, 2400))
for n in sys.argv[1].split(","):
    C = Z[n]; L = 900; o = vue_d(S, q, C, L, 6000, 4000, ss=2, soleil=(-.35, .85, .45), ombres=True); r = R.crop(C).resize(o.size, Image.LANCZOS); planche([o, r], W + "pq_%s.png" % n, o.size[1], titres=["NOUS", "VRAI 960 N961PG"], col=2); print(n, flush=True)
P = S.P; no = np.array([p["mat"] for p in S.pieces]); mo = np.array([p["module"] for p in S.pieces]); g = (mo[S.M] == "AILE_DROITE") & (no[S.M] == "TBM960_AILE"); c = P[g].mean(1); u = S.U[g].mean(1)
k = (c[:, 0] > -.86) & (c[:, 2] > -3.45); print("peau d'aile a l'emplanture : x de", P[g][k][..., 0].max().round(4), "z max", P[g][k][..., 2].max().round(3))
