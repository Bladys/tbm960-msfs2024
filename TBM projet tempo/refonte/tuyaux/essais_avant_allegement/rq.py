from regle import *
from axeq import Cn, Zn, Q0
import sys
k = sys.argv[1]
if k == "av": regle([("neuf avant", v, Cn, Zn, -10.2, .8, 1.55) for v in ("906", "874", "877", "873")], REF + "rqn_av.jpg", 150)
if k == "ar": regle([("neuf arriere", v, Cn, Zn, .0, 10.6, 1.55) for v in ("906", "874", "877", "873")], REF + "rqn_ar.jpg", 150)
if k == "au": regle([("neuf", v, Cn, Zn, -8, 9.0, 1.55) for v in ("854", "865g", "876")], REF + "rqn_au.jpg", 105)
