import io, contextlib, sys, math
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
import dessins_fus_porte_pilote as DE
xf = float(Q.x_fond(-125.0)) - .01; print("x fond", xf)
for n, px in (("HOLD g ext", (97, 775)), ("HOLD g int", (122, 775)), ("HOLD d int", (217, 772)), ("HOLD d ext", (247, 772)), ("HOLD sommet ext", (170, 690)), ("PULL bout ext", (120, 705)), ("PULL bout int", (97, 722))):
    P = plan(px, xf); ch, cp = DE.ARC_HOLD["c"], DE.ARC_PULL["c"]; print(n, "a %.2f y %.2f" % (P[2], P[1]), "r HOLD %.2f ang %.0f" % (math.hypot(P[2] - ch[0], P[1] - ch[1]), math.degrees(math.atan2(P[1] - ch[1], P[2] - ch[0]))), "r PULL %.2f ang %.0f" % (math.hypot(P[2] - cp[0], P[1] - cp[1]), math.degrees(math.atan2(P[1] - cp[1], P[2] - cp[0]))))
