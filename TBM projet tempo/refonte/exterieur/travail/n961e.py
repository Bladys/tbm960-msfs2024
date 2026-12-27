from vraie import *
q = np.load("cam_n961_tout.npy"); R = Image.open(T + "ailes/recherche/photos_videos/TBM960_N961PG_2024-04-13_avant_droite_6000.jpg").convert("RGB")
S = Scene(["FUSELAGE", "CAPOT", "AILE_DROITE", "TRAIN_DROIT"], FERME, livree=None, q=2048, saute=("GPU_CABLE", "CABLE_PP", "IMMAT"))
C = (150, 1550, 3800, 2850); L = 1500; o = vue_d(S, q, C, L, 6000, 4000, ss=1, soleil=(-.35, .85, .45), ombres=False); r = R.crop(C).resize(o.size, Image.LANCZOS); Image.blend(o, r, .5).save(W + "p_aile_mel.png"); o.save(W + "p_aile_nous.png"); r.save(W + "p_aile_vrai.png")
