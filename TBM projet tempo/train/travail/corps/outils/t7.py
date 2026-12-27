from trace import *
from scipy.optimize import least_squares
V = Photo("6prd11"); print("oeil T", V.rayon(500, 300)[0])
E = np.array([(198,385),(203,360),(220,340),(250,318),(300,297),(350,284),(410,273),(705,275),(760,285),(810,300),(860,322),(900,345),(925,370),(932,390),(930,410),(915,435)], float)
def res(p, fixe=None):
    Y, r, cx, cz = p; t = np.linspace(-np.pi * .8, np.pi * .8, 721); P = V.px(np.stack([cx + r * np.sin(t), np.full(721, Y), cz + r * np.cos(t)], 1)); return np.min(np.linalg.norm(E[:, None] - P[None], axis=2), 1)
for z in (None, 0.0):
    f = (lambda p: np.r_[res(p), 0]) if z is None else (lambda p: np.r_[res((p[0], p[1], p[2], 0.0)), 0])
    best = min((least_squares(f, x0) for x0 in ((14.4, 2.2, 0, 0), (14.7, 2.4, .1, 0), (14.2, 2.0, 0, .5))), key=lambda s: s.cost); print("ouverture Y r cx cz", best.x.round(3), "ecart px", np.sqrt(np.mean(res(best.x if z is None else (*best.x[:3], 0)) ** 2)).round(2))
print("blocs, Z=2.85")
for n, q in dict(g_hg=(203,150), g_bg=(205,257), g_hd=(247,150), g_bd=(246,250), d_hg=(836,150), d_bg=(836,238), d_bd=(880,245), d_hd=(880,150)).items(): print(n, V.sur(*q, "Z", 2.85).round(3))
print("coins jupe")
for y in (14.2, 14.45, 14.6):
    print("Y", y, {n: V.sur(*q, "Y", y).round(2).tolist() for n, q in dict(av_g=(170,270), av_g2=(250,278), av_c=(500,253), av_d=(740,250), av_d2=(850,268), av_d3=(918,262), g_ar=(163,400), g_ar2=(215,452), d_ar=(955,395), d_ar2=(972,390), d_ar3=(905,500)).items()})
print("face avant Z=2.45", {n: V.sur(*q, "Z", 2.45).round(2).tolist() for n, q in dict(gauche=(166,230), haut_g=(200,152), bas_g=(170,270), bas_d=(918,262), droite=(918,180), boite=(970,250)).items()})
print("index", {n: V.sur(*q, "Z", 2.95).round(2).tolist() for n, q in dict(hg=(503,150), bg=(503,205), hd=(613,150), bd=(613,205)).items()})
