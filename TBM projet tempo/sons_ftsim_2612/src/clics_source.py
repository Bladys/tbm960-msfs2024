from vol_essai import claquements; from matiere import *
for n in range(1, 21): c = claquements(piste(n)); k = sorted({round(float(a), 2) for a, v in c}); print("%02d" % n, len(k), "instants", k[:4], "...", k[-3:]) if k else print("%02d aucun" % n)
