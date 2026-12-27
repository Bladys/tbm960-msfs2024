f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,n)
r('IN_(l, -3.4 - .2','IN_(l, -2.9 - .7')
r('for l, d, u in B])','for l, d, u in B], u0=-4.0)')
r('_PR = {}\n','''def fond_joint(N_, l, larg=5.0, dz=4.0):
    """bande noire derriere le joint de 1,5 mm entre clair et sombre"""
    q = np.array([l - larg, l, l + larg]); w = N_.w(q); return garde_sens(tend(np.stack([N_.p(q, w * f) - N_.n(q, w * np.clip(f, .02, .98)) * (dz / MM) for f in np.linspace(0, 1, 7)], 1), "noir_mat", vers=N_.n(q, w * .5)))


def fond_encoche(N_, l, d, u0, u1, prof=14.0):
    """fond noir d'une echancrure ouverte sur un bord"""
    c = _rec(N_, l, (u0 + u1) / 2, 2 * d + 2, u1 - u0 + 2, 5, 0, 3); return fond_trou(N_, c, prof)


_PR = {}
''')
r('    # passages de la tige et du cordon','    fe = fe + fond_joint(TR_, L_AR) + fond_joint(TR_, L_AV) + fond_encoche(TR_, Q_CORDON[0], 8.0, float(TR_.w(Q_CORDON[0])) - 13.0, float(TR_.w(Q_CORDON[0])) + 2)\n    # passages de la tige et du cordon')
r('    # receptacles arriere et bas','    w = float(CL.w(Q_CC[0])); fe = fe + fond_joint(CL, L_AR) + fond_joint(CL, L_AV) + fond_encoche(CL, Q_CC[0], 9.0, w - 13.0, w)\n    # receptacles arriere et bas')
open(f,"w",encoding="utf-8").write(s)
f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_meca/fentes.py"; s=open(f,encoding="utf-8").read()
r(' and "JOINT_PORTE" not in n]',']'); r('G={"PORTE_PILOTE"','JG=[]; G={"PORTE_PILOTE"')
r('    if g not in G: continue\n','    if g not in G: continue\n    jg="JOINT_PORTE" in o.name\n'); r('met(g,c,t.reshape(-1,3))\nz=','(JG.append((c,t.reshape(-1,3))) if jg else met(g,c,t.reshape(-1,3)))\nz=')
r('B={g:BVH','GF=[list(G["FUSELAGE"][0]),list(G["FUSELAGE"][1])]\nif JG: GF[0].append(JG[0][0]); GF[1].append(JG[0][1]+G["FUSELAGE"][2])\nB={g:BVH'); r('for g,v in G.items()}\n','for g,v in (("PORTE_PILOTE",G["PORTE_PILOTE"]),("FUSELAGE",GF))}\n')
r('list(R.items())[:8]','Counter(k[1] for k in R.elements())')
r('passe("cadre clair"','print("(cadre : l 2098 a 2345 est la place du seuil)"); passe("cadre clair"')
open(f,"w",encoding="utf-8").write(s)
