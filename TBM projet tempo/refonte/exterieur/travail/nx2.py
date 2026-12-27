from cale_photo import *
from rendu import *
p = np.load("cam_nx.npy"); S = Scene(["FUSELAGE", "AILE_GAUCHE", "AILE_DROITE"], FERME, livree="RAYSTUDIO_N530VX", q=4096, saute=("GPU_CABLE", "CABLE_PP"))
C = (1555, 467, 5080, 2916); o = vue(S, p, 5184, 3888, *C, 1300, W + "c_nx_nous.png", soleil=(.75, .6, .3), ombres=True, ss=1)
r = Image.open(T + "fuselage/recherche/empennage/photos/aero25_833_960.jpg").convert("RGB").crop(C).resize(o.size, Image.LANCZOS); r.save(W + "c_nx_vrai.png"); Image.blend(o, r, .5).save(W + "c_nx_mel.png"); print(o.size)
