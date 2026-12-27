f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,n)
r('return tend(np.stack([A, B], 1), "noir_mat", True, vers=M[:3, 2]) + puits(B, B - np.outer(h + PROF_L / MM, M[:3, 2]), "noir_mat")','Q = _sous_S(B - np.outer(h + PROF_L / MM, M[:3, 2]), M[:3, 1]); B = _sous_S(B, M[:3, 1]); return tend(np.stack([A, B], 1), "noir_mat", True, vers=M[:3, 2]) + puits(B, Q, "noir_mat")')
r('PROF_L = 44.0','''def _sous_S(P, y, h=6.5):
    """pousse vers la tole (y) les points qui seraient a moins de h mm derriere S : un logement ne perce jamais la garniture"""
    P = np.array(P, float)
    for _ in range(5): q = K.vers_carte(P, "S"); q = np.asarray(q[0] if isinstance(q, tuple) else q)[:, :2]; S = K.point(q, 0.0); N = _u(K.point(q, 10.0) - S); d = -((P - S) * N).sum(1) * MM; P = P + np.outer(np.maximum(h - d, 0) / MM / max(.5, float(-(N @ y).mean())), y)
    return P


PROF_L = 44.0''')
r('CL.M(l, float(CL.w(l)) * .50, -5.5)','CL.M(l, float(CL.w(l)) * .50, -3.4)'); r('(1.0, r0 - .9), (1.0, 0)), 30','(3.7, r0 - .9), (3.7, 0)), 30'); r('["mastic_creme"] * 3 + ["noir_mat"]','["mastic_creme"] * 3 + ["caoutchouc_noir"]')
r('f((0, r1), (5.7, r1)','f((2.0, r1), (5.7, r1)')
open(f,"w",encoding="utf-8").write(s)
