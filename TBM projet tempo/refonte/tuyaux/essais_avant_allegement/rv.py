from regle import *
from tri import QN
P0 = PA._l(QN, -.03, 0, -.42); print("C2 candidat", np.round(H2S(P0[None])[0], 3))
if __name__ == "__main__": regle([("vertical neuf", v, P0, -QN[:3, 1], .6, 6.6, 1.15) for v in ("906", "874", "877", "873")], REF + "rvn.jpg", 170)
