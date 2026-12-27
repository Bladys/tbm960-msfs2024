from vraie import *
q = np.load("cam_n961_tout.npy"); S = Scene(["FUSELAGE", "CAPOT"], FERME, livree=None, q=4096, saute=("GPU_CABLE", "CABLE_PP", "IMMAT")); C = (4850, 2030, 5250, 2230); L = 620; I_ = []
for k, (rel, om) in enumerate(((True, True), (True, False), (False, False))): I_.append(vue_d(S, q, C, L, 6000, 4000, ss=2, soleil=(-.35, .85, .45), ombres=om, relief=rel))
planche(I_, W + "hachure.png", I_[0].size[1], titres=["relief + ombres", "relief sans ombres", "sans relief ni ombres"], col=3)
