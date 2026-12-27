"""partage.py : triangles d'aujourd'hui par piece du cahier (total ; vus portes fermees ; vus seulement ouvert ; seulement du dedans ; jamais vus)"""
from fuite3 import *
P = F["P"]; G = F["G"]; c0 = P.mean(1); x, y, z = c0.T
no = np.array([p[1] for p in pc]); mo = np.array([p[0] for p in pc]); ma = np.array([p[2].replace("TBM960_", "") for p in pc]); fm = mo[M]; fn = no[M]; ft = ma[M]
fu = fm == "FUSELAGE"; fix = fn == "FUSELAGE_MESH"; av = fu & (ft == "FUSELAGE_AV"); ar = fu & (ft == "FUSELAGE_AR"); emp = fu & (ft == "EMPENNAGE"); ouv = fu & (ft == "OUVRANTS")
kar = ar & (y < -.2) & (z < -3.1) & (z > -5.95) & (np.abs(x) > .25)
der = emp & (y > .67) & (np.abs(x) < .15) & (z < -7.2); stab = emp & (np.abs(x) > .15) & (z < -8.7) & (y > .2); cone = emp & ~der & ~stab & (z < -9.2); qv = emp & (y < 0) & (z < -6.9) & ~cone & ~der & ~stab; ant = emp & ~der & ~stab & ~cone & ~qv
Z = [("PEAU avant (FUSELAGE_AV)", av), ("PEAU arriere sans karmans (FUSELAGE_AR)", ar & ~kar), ("  dont noeuds mobiles", ar & ~kar & ~fix), ("karmans", kar), ("derive+direction+tab", der), ("stab+profondeurs+tabs", stab), ("cone de queue", cone), ("quilles + bas arriere", qv), ("antennes, grille, petits equipements", ant), ("OUVRANTS fixes (FUSELAGE_MESH)", ouv & fix), ("OUVRANTS mobiles", ouv & ~fix), ("CABINE", fu & (ft == "CABINE")), ("ETIQUETTES", fu & (ft == "ETIQUETTES")), ("verres", fu & np.isin(ft, ("PARE_BRISE", "HUBLOTS")))]
c = fm == "CAPOT"; Z += [("CAPOT peau", c & (ft == "CAPOT")), ("CAPOT_INT", c & (ft == "CAPOT_INT"))]
for m in ("AILE_GAUCHE", "AILE_DROITE"):
    g = fm == m
    if g.any(): Z += [(m + " peau AILE", g & (ft == "AILE")), (m + " VOILURE volet", g & (ft == "VOILURE") & np.char.startswith(fn.astype(str), "VOLET")), (m + " VOILURE aileron, tab, spoiler", g & (ft == "VOILURE") & np.array([str(n).startswith(("AILERON", "TAB", "SPOILER")) for n in no])[M]), (m + " VOILURE saumon, radar, carenages", g & (ft == "VOILURE") & (fn == "AILES_G_MESH" if m.endswith("GAUCHE") else g & (ft == "VOILURE") & (fn == "AILES_D_MESH"))), (m + " MECANISME", g & (ft == "MECANISME_AILE")), (m + " ETIQ", g & (ft == "AILE_ETIQUETTES")), (m + " GLACE", g & (ft == "GLACE_FEUX")), (m + " TRAIN", g & (ft == "TRAIN_PRINCIPAL"))]
print("classes presentes", sorted(set(cl.tolist())))
for n, k in Z: print("%-46s %7d | " % (n, k.sum()) + "  ".join("%d:%6d" % (q, (k & (cl == q)).sum()) for q in range(4)) + "  | vus %6.2f m2" % A[k & (cl == 0)].sum())
