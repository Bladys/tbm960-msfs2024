import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from tri5 import *
import neuf1
def T_(n, d, p0): return tri_(n, {v: {n: q} for v, q in d.items()}, True, p0)
o = PA.V(14.5, -1.0, 45)
# lien bleu et gaine noire derriere la vanne : z906 (1240,1300)/2+(230,250) ; z874 (1090,1240)/2.3+(170,340)
T_("lien bleu", {"906": (850, 900), "874": (643.9, 879.1)}, o)
T_("gaine haut", {"906": (892, 832), "874": (668, 845)}, o)
T_("fil", {"906": (862, 945), "874": (668, 925)}, o)
