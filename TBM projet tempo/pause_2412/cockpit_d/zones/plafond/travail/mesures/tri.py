import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
from wwd import *
W = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/"
def dans_plaque(c):
    """camera de H vers le repere (u, v, n) mm de la plaque : fonction de projection"""
    return lambda P: proj(c, np.array([PL.p(*q_) for q_ in np.atleast_2d(P)]))
PTS = dict(nom_RUD=(q(380, 486), z2(305, 755)), nom_LDG=(q(608, 550), z2(575, 1030)), sep_bas=(q(480, 562), z2(385, 940)), tete_RUD=(q(380, 342), z2(325, 515)), tete_LDG=(q(610, 395), z2(590, 775)))
for fb, cb in (("4985", np.load(W + "cam07ab.npy")[7:14]), ("3500", np.load(W + "cam07_f3500.npy")[7:14])):
    B_ = dans_plaque(cb)
    for F in (2000, 2600, 3300):
        w = np.load(W + "wwf_%d.npy" % F); out = {}
        for k, (zb, zw) in PTS.items():
            s = least_squares(lambda x: np.r_[(B_(x)[0] - zb), (cam(w, x)[0] - zw) / 2.5], [40, 125, 0]); out[k] = s.x.round(1).tolist() + [round(float(np.sqrt(2 * s.cost)), 1)]
        print(fb, F, out)
