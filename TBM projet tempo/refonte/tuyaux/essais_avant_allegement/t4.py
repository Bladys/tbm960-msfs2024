import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from tri5 import *
import neuf1
def T_(n, d, p0): return tri_(n, {v: {n: q} for v, q in d.items()}, True, p0)
o = PA.V(18.0, -4.3, 44)
T_("s bride", {"906": (695, 1155), "874": (500, 1077)}, o)
T_("s corps", {"906": (722, 1148), "874": (527, 1076)}, o)
T_("s bague", {"906": (769, 1137), "874": (571, 1058)}, o)
T_("s connect", {"906": (803, 1130), "874": (605, 1052)}, o)
T_("s vis", {"906": (836, 1105), "874": (632, 1036)}, o)
T_("s cable1", {"906": (868, 1078), "874": (665, 1010)}, o)
T_("s cable2", {"906": (880, 1040), "874": (678, 984)}, o)
T_("s cable3", {"906": (877, 1005), "874": (673, 961)}, o)
print("jambe : collier noir / tirant")
T_("n139 cosse", {"906": (1140, 1260), "874": (795, 1175)}, PA.V(17.8, -5, 50.7))
