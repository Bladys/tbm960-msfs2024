from redresse import *
Q = PA._q2(); C2, Z = Q[:3, 3], Q[:3, 2]
planche([("rotule 2", v, C2, Z, -10.4, -4.6, 1.7) for v in ("906", "874")], REF + "b2_q.jpg", 200, .45)
planche([("rotule 1", v, PA.C1, PA.D1, .9, 5.2, 1.6) for v in ("906", "874")], REF + "b2_c.jpg", 230, .45)
