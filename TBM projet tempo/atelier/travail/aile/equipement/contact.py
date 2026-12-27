# -*- coding: utf-8 -*-
"""Ligne de contact du corps du radar sur la peau (cordon de mastic de F-HEGM), fente, vis, et plan du joint."""
from lignes import *
M_ = lambda L: [(3150 + x / 1.5, 1650 + y / 1.5) for x, y in L]
CORPS = M_([(375,165),(400,245),(440,315),(500,385),(600,435),(750,470),(950,500),(1190,508),(1420,508),(1480,507),(1600,514),(1700,532),(1760,543)])
PEAU_ = M_([(400,130),(410,220),(450,290),(510,350),(620,405),(760,440),(950,470),(1190,480),(1420,483),(1480,482),(1600,489),(1700,502),(1780,516)])
if __name__ == "__main__":
    c = CA["hegm"]
    for n, L in (("cote corps", CORPS), ("cote peau", PEAU_)):
        P = coupe(c, L, dans_aile, 60, 260, 12000); print(n); [print("   s %.2f y %.2f a %.2f" % (p[0] - 178, p[1], p[2])) for p in P]
    # le corps au contact : un point du corps est a hauteur de peau ; echelle par vis
    print("joint radome/collier : pixel noir/clair -> Z sur le cylindre 5.93"); H2 = [(3180 + x / 2.4, 1150 + y / 2.4) for x, y in [(0, 868), (100, 1040), (200, 1215), (270, 1400), (310, 1600), (330, 1800)]]; print([cyl("hegm", p, 5.93).round(2).tolist() for p in H2])
    print("bord blanc du collier/corps (cote radome)", [cyl("hegm", p, 5.98).round(2).tolist() for p in [(3180 + x / 2.4, 1150 + y / 2.4) for x, y in [(0, 850), (100, 1010), (200, 1190), (290, 1345), (330, 1600), (350, 1850)]]])
    v = [(3180 + 262 / 2.4, 1150 + 1740 / 2.4)]; print("vis de l'anneau", cyl("hegm", v[0], 5.98).round(2))
    # fente et vis de queue : intersection avec le corps -> approche : plan s = cste
    from pieces_aile_equipement import nacelle
    f = lambda P: nacelle(P)
    for n, q in {"fente haut": (1420, 512), "fente milieu": (1370, 640), "fente bas": (1310, 750), "vis": (1424, 600), "pointe": (1760, 540)}.items(): print(n, coupe(c, M_([q]), f, 60, 260, 12000).round(2))
    print("second trait (reflet?)", coupe(c, M_([(1340, 410), (1400, 440), (1440, 442)]), dans_aile, 60, 260).round(2))
