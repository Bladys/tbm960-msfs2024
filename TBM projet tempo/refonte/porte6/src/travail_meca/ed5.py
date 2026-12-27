f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,n)
r('PENES6 = {}\nfor _k, (_l, _v) in S_PENE.items():\n    _M = TR_.M(_l, _v);','''PENES6 = {}


def rep_pene(k):
    """repere d'un pene : origine sur la tranche, Z vers le cadre PARALLELE a la garniture (le logement ne la perce pas), Y vers la tole, X le long du contour"""
    l, u = S_PENE[k]; z = _dehors(np.array([l]))[0]; M = TR_.M(l, u); y = M[:3, 1]; y = _n(y - (y @ z) * z); M[:3, 0], M[:3, 1], M[:3, 2] = np.cross(y, z), y, z; return M


for _k, (_l, _v) in S_PENE.items():
    _M = rep_pene(_k);''')
r('M = N_.M(l, u); pt = lambda','M = rep_pene(k); pt = lambda')
r('    for k, lib in noms.items(): M = TR_.M(*S_PENE[k]);','    for k, lib in noms.items(): M = rep_pene(k);')
r('M = TR_.M(*S_PENE[k]); o = (M @ [G_PENE','M = rep_pene(k); o = (M @ [G_PENE')
open(f,"w",encoding="utf-8").write(s)
