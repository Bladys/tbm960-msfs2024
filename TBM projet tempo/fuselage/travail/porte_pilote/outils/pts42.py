import io, contextlib, sys, math
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
CB = [(0, 650), (50, 652), (100, 650), (200, 648), (300, 646), (400, 642)]; CB2 = [(a, b + 2) for a, b in CB]
for p in ((455, 640), (455, 642), (480, 642), (480, 644), (510, 644), (510, 646)): courbe("limite t980 %s" % (p,), p, CB); courbe("   n330 +2 px", p, CB2)
