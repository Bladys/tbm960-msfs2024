from plans import *
def a(nom, crop, u, v, pl, h=0.): p = lit(crop, u, v, pl, h); q = H(p)[0]; print("%-26s %s h %.2f  P x %7.3f y %7.3f | H y %7.3f a %8.3f" % (nom, crop, h, p[0], p[1], q[1], q[2])); return p
print("--- photo E"); a("SEATS HTRS inter", "e1", 440, 745, "colonne", .3)
for n, u, v, h in (("CB LIGHT inter", 390, 285, .4), ("cadre CB hg", 240, 152, 0), ("cadre CB bd", 490, 393, 0), ("HOUR LED", 634, 298, .05), ("MICRO/MASK", 1180, 325, .3), ("ICE LIGHT", 331, 740, .1), ("carre gauche", 505, 740, .15), ("INERT SEP", 680, 740, .15), ("AIRFRAME", 820, 740, .1), ("PROP", 963, 740, .1), ("WINDSHIELD", 1098, 740, .1), ("PITOT/STALL", 1268, 740, .15)): a(n, "e2", u, v, "bas", h)
