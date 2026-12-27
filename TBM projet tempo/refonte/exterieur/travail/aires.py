"""aires.py : surface vue du dehors (portes fermees) des grandes peaux, par zone, pour la nouvelle decoupe des textures"""
import pickle, numpy as np
from fuite3 import *
P = F["P"]; G = F["G"]; c0 = P.mean(1); no = np.array([p[1] for p in pc]); mo = np.array([p[0] for p in pc]); ma = np.array([p[2].replace("TBM960_", "") for p in pc]); vu = cl == 0
def a(m): return A[m & vu].sum()
M_ = M; fm = np.array(mo)[M_]; fn = np.array(no)[M_]; ft = np.array(ma)[M_]; x, y, z = c0.T
fus = (fm == "FUSELAGE") & np.isin(ft, ("FUSELAGE_AV", "FUSELAGE_AR", "OUVRANTS")); zc = -3.71
R = {}
R["fuselage + portes, z > -3.71"] = a(fus & (z > zc)); R["fuselage arriere gauche"] = a(fus & (z <= zc) & (x > 0)); R["fuselage arriere droit"] = a(fus & (z <= zc) & (x <= 0))
kar = (fm == "FUSELAGE") & (ft == "FUSELAGE_AR") & (y < -.2) & (z < -3.1) & (z > -5.95); R["  dont karmans"] = a(kar)
emp = (fm == "FUSELAGE") & (ft == "EMPENNAGE"); der = emp & (y > .67) & (np.abs(x) < .15); stab = emp & (np.abs(x) > .15) & (z < -8.7) & (y > .2); cone = emp & ~der & ~stab & (z < -9.2); qv = emp & (y < 0) & (z < -6.9); ant = emp & ~der & ~stab & ~cone & ~qv
R["derive + direction (2 faces)"] = a(der); R["stab + profondeurs (2 cotes)"] = a(stab); R["cone de queue"] = a(cone); R["quilles"] = a(qv); R["antennes et petits equipements"] = a(ant)
R["capot (peau)"] = a((fm == "CAPOT") & (ft == "CAPOT"))
ag = fm == "AILE_GAUCHE"; al = ag & (ft == "AILE"); vo = ag & (ft == "VOILURE"); g = G
R["aile, dessus (une aile)"] = a(al & (g[:, 1] > 0)); R["aile, dessous (une aile)"] = a(al & (g[:, 1] <= 0)); R["volet, aileron, saumon, carenages (une aile)"] = a(vo); R["mecanisme d'aile (une aile)"] = a(ag & (ft == "MECANISME_AILE"))
for n in sorted(set(no[(mo == "AILE_GAUCHE") & (ma == "VOILURE")])): R["     " + n] = a(vo & (fn == n))
R["     carenages, radar, trappes dans AILES_G_MESH"] = a(vo & (fn == "AILES_G_MESH"))
for k, v in R.items(): print("%-50s %6.2f m2   un jeu 4K donne %.2f px/mm" % (k, v, (.70 * 4096 ** 2 / max(v, 1e-6) / 1e6) ** .5))
