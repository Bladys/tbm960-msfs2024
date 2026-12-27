from plans import *
def t(D, E, cd="m3", ce="m1"):
    i, p = lu(cd, *D); j, q = lu(ce, *E); P, e = tri(CAMS[i], p, CAMS[j], q); return H(P)[0], e
L = [("logo", (722, 600), (830, 737)), ("AP/TRIM DISC", (187, 250), (335, 222)), ("CWS", (191, 342), (424, 353)), ("trim bout", (310, 196), (485, 153)), ("STORM", (1124, 196), (1034, 266)), ("IDENT", (1223, 245), (1194, 305)), ("TIMER", (1186, 342), (1222, 396)), ("bas corne g", (255, 795), (490, 1030)), ("trou du tube (centre)", (920, 490), (300, 823)), ("ecusson g", (553, 610), (680, 735)), ("ecusson d", (893, 610), (966, 740)), ("ecusson haut", (722, 533), (830, 653)), ("ecusson bas", (722, 692), (840, 848))]
for n, a, b in L: q, e = t(a, b); print("%-22s x %6.2f y %6.2f a %8.2f  ecart %.2f" % (n, *q, e))
# extension du volant dans le plan a = a_logo
def dansplan(crop, uv, a0):
    i, p = lu(crop, *uv); c = CAMS[i]; o = H(c[:3])[0]; d = H(c[:3] + rayon(c, [p])[0])[0] - o; return o + (a0 - o[2]) / d[2] * d
a0 = t((722, 600), (830, 737))[0][2]
print("plan a = %.2f" % a0)
for n, uv in (("bord g", (88, 640)), ("bord d", (1300, 230)), ("bord d bas", (1262, 640)), ("haut g", (365, 118)), ("haut d", (1180, 118)), ("bas g", (255, 795)), ("bas d", (1160, 793)), ("bas milieu", (722, 742))): print("  D %-12s" % n, dansplan("m3", uv, a0).round(2).tolist())
# volant droit : D x3, E m2
print("droit : tube ds E m2, ecart logo"); 
q, e = t((915, 333), (660, 645), "x3", "m2"); print("logo droit", q.round(2), "ecart %.2f" % e)
# A : meme volant en vol
for n, uv in (("logo", (755, 656)), ("trou du tube", (1035, 418)), ("DISC", (117, 247)), ("STORM", (1205, 215))): i, p = lu("m4", *uv); print("  A", n, "sur le plan bas" if n.startswith("trou") else "", (H(lit("m4", *uv, "bas"))[0]).round(2).tolist() if n.startswith("trou") else dansplan("m4", uv, a0).round(2).tolist())
