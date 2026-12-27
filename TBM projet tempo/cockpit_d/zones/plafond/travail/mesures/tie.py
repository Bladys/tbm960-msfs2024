import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
from wwd import *
W = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/"; al = math.radians(37.0 - 5.45)
def bp(u, v, n): return np.array([u, 114.5 + (v + 18.65) * math.cos(al) + n * math.sin(al), -(v + 18.65) * math.sin(al) + n * math.cos(al)])
def lire(w, z, n): s = least_squares(lambda x: cam(w, bp(x[0], x[1], n))[0] - z, [-40, 0]); return s.x.round(1).tolist()
Q = dict(coin_bas_g=(160, 155), haut_g_ligne=(290, 8), NORM=(265, 115), ESSBUSTIE=(370, 255), TIE_deb=(272, 165), TIE_fin=(468, 348), EMER=(518, 365), sep_haut=(735, 235), sep_bas=(503, 465), AP_SERVOS=(640, 530), FLAPS=(845, 740), AIL=(1060, 970), BUS1=(1185, 605), point_g=(330, 128), point_d=(498, 290), bas_ligne_m=(700, 700), haut_ligne_m=(1000, 350), bandeau_bas=(900, 370))
QN = {"tete AP (n10.6)": ((660, 305), 10.6), "tete FLAPS": ((865, 505), 10.6), "tete AIL": ((1085, 730), 10.6), "tete RUD": ((1320, 965), 10.6)}
G_ = dict(face_coin_bas_d=(405, 110), face_haut_d=(510, 5), cote_bas_d=(510, 178), cote_haut_d=(622, 45), face_bas_g=(300, 10))
for F in (2000, 3300):
    w = np.load(W + "wwf_%d.npy" % F); print("F", F)
    for k, z in Q.items(): print("   %-14s %s" % (k, lire(w, z1(*z), 0)))
    for k, (z, n) in QN.items(): print("   %-14s %s" % (k, lire(w, z1(*z), n)))
    for k, z in G_.items(): print("   garde %-16s" % k, " ".join("n%d %s" % (n, lire(w, z1(*z), n)) for n in (0, 4, 8, 12, 16, 20)))
    print("   RUD, LDG :", lire(w, z2(305, 755), 0), lire(w, z2(575, 1030), 0), "sep", lire(w, z2(385, 940), 0), "bandeau BUS1/2 haut", lire(w, z2(705, 615), 0), "bas", lire(w, z2(650, 665), 0), "coin bas droit ligne", lire(w, z2(900, 1500), 0), "tete LDG", lire(w, z2(590, 775), 10.6))
