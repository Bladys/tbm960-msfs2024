"""pese.py : triangles de mes petites aides et de chaque tube des tresses"""
from base_cm import *
from collections import defaultdict
tri = lambda p: sum(len(f) - 2 for f in p.f)
P = np.array([[0, 0, z] for z in np.linspace(0, 5, 6)])
for nom, p in dict(fiche18=PM.fiche(.4, .25, 18), fiche18lien=PM.fiche(.4, .25, 18, lien=True), fiche18coudee=PM.fiche(.4, .165, 18, coudee=1.55), fiche14nue=PM.fiche(.205, .15, 14, vis=False), cosse=PM.cosse(.13, .23, 45, n=14)[0], attache16=PM.attache((0, 0, 0), (0, 0, 1), .2), attache12=PM.attache((0, 0, 0), (0, 0, 1), .13, n=12), molette18=PM.molette(0, 1, 1, 18), vis6=PM.tete_vis(.1, 6), vis8=PM.tete_vis(.1, 8), bride=PM.bride_coussin((0, 0, 0), (0, 0, 1), .2)).items(): print("%-14s %5d" % (nom, tri(p)))
h, n_ = PA.tresses_avant(); print("tresses_avant", tri(h), tri(n_))
def par_fin(p):
    d = defaultdict(int)
    for f, m in zip(p.f, p.m): d[m] += len(f) - 2
    return dict(sorted(d.items(), key=lambda x: -x[1]))
print(par_fin(h)); print(par_fin(n_))
