"""planches_neuves.py : surface vue du dehors, portes fermees, et finesse obtenue par planche 4K remplie a 80 %, pour le decoupage A F B Q D deja pose et ses variantes"""
from fuite3 import *
P = F["P"]; G = F["G"]; c0 = P.mean(1); x, y, z = c0.T; a = (z - 1.0986) / .0254 + 43.25
no = np.array([p[1] for p in pc]); mo = np.array([p[0] for p in pc]); ma = np.array([p[2].replace("TBM960_", "") for p in pc]); fm = mo[M]; fn = no[M]; ft = ma[M]; vu = cl == 0
fu = fm == "FUSELAGE"; pe = fu & np.isin(ft, ("FUSELAGE_AV", "FUSELAGE_AR")); emp = fu & (ft == "EMPENNAGE"); ou = fu & (ft == "OUVRANTS")
def d(n, m, f=.8): s = A[m & vu].sum(); print("%-58s %6.2f m2  %5.2f px/mm" % (n, s, (f * 4096 ** 2 / max(s, 1e-6) / 1e6) ** .5))
for c1, c2 in ((-146.0, -274.0), (-150.0, -270.0), (-150.0, -240.0)):
    d("A peau avant, a > %d" % c1, pe & (a > c1)); d("F peau de cabine, %d a %d" % (c1, c2), pe & (a <= c1) & (a > c2)); d("B peau arriere, a < %d" % c2, pe & (a <= c2))
d("D dehors des ouvrants", ou & (np.abs(G[:, 0]) + np.abs(G[:, 1]) > .5)); 
der = emp & (y > .67) & (np.abs(x) < .15) & (z < -7.2); stab = emp & (np.abs(x) > .15) & (z < -8.7) & (y > .2); equi = emp & (z > -7.45) & (np.abs(y) > -9)
d("Q queue entiere, sans miroir", emp); d("Q avec stabilisateur en miroir (une moitie)", emp & ~(stab & (x < 0))); d("  derive + direction", der); d("  stabilisateur + profondeurs, une moitie", stab & (x > 0)); d("  le reste (cone, quilles, antennes)", emp & ~der & ~stab)
g = fm == "AILE_GAUCHE"; d("W peau d'aile, une aile", g & (ft == "AILE")); d("Y volet, aileron, saumon, radar, carenages", g & (ft == "VOILURE")); d("X mecanisme d'aile", g & (ft == "MECANISME_AILE")); d("K capot", (fm == "CAPOT") & (ft == "CAPOT"))
print("a au joint", [(round(v, 2), round((v - 1.0986) / .0254 + 43.25, 1)) for v in (-1.88, -2.70, -3.71, -4.31, -6.96)])
print("---- karmans sur B, joint des troncons")
kar = pe & (y < -.2) & (z < -3.1) & (z > -5.95) & (np.abs(x) > .25)
for c1, c2 in ((-146.1, -274.0), (-169.7, -274.0)):
    d("A a > %.0f" % c1, pe & ~kar & (a > c1)); d("F sans karmans %.0f a %.0f" % (c1, c2), pe & ~kar & (a <= c1) & (a > c2)); d("B a < %.0f + karmans" % c2, (pe & ~kar & (a <= c2)) | kar)
d("karmans", kar)
