# Mesures sur F-HAHF 652 : table rangee, pastille PUSH, pochette carbone, accoudoirs (points lus sur travail/loupes/652_table.jpg)
import json, sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
from parois import maille, coupe
c = np.array(json.load(open(K.W + "cabine_cam.json"))["EB237652"]); X0, Y0, k = 2723, 1802, 1371 / 1460
M = maille("CABINE_MUR_BAS_D"); H = maille("CABINE_GARNI_HAUT_D"); TB = maille("CABINE_TABLETTES")
def p(uv, m=M):
    q = coupe(c, np.array([uv[0] / k + X0, uv[1] / k + Y0]), m); return None if q is None else np.array(q)
def d(a, b): a, b = p(a), p(b); return None if a is None or b is None else round(float(np.linalg.norm(a - b)) * 25.4)
if __name__ == "__main__":
    for n, uv in {"PUSH centre": (676, 407), "joint av haut": (330, 352), "joint av bas": (318, 705), "joint ar haut": (714, 372), "joint ar bas": (690, 750), "couture horiz. av": (327, 523), "couture horiz. ar": (706, 545), "couture panneau ar": (1060, 582), "jonc bas av": (300, 352),
                  "pochette haut av": (235, 703), "pochette haut": (480, 728), "pochette haut ar": (770, 762), "pochette bout ar": (830, 805), "pochette bas av": (200, 915), "pochette bas": (480, 952), "filet av haut": (288, 710), "filet av bas": (266, 920), "filet ar haut": (675, 753), "filet ar bas": (662, 885),
                  "accoudoir ar pointe": (1065, 590), "accoudoir ar bas": (1150, 660), "platine haut av": (1160, 672), "platine bas av": (1190, 780), "accoudoir int bout": (257, 533)}.items():
        q = p(uv); print("%-20s %s" % (n, None if q is None else q.round(1)))
    print("PUSH mm", d((653, 407), (700, 407)), d((676, 381), (676, 432)), " panneau mm", d((330, 440), (712, 460)), "x", d((520, 360), (520, 533)))
    print("etiquette TABLE", p((347, 322), H), p((499, 324), H))
