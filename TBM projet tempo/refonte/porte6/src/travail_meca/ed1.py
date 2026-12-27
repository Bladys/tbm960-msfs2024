f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
r('def _cE(l): return EX(l, 5.0, D0(l) + 15.0)','def _cE(l): return EX(l, 4.0, D0(l) + 15.0)')
r('_dehors(l) * (1.5 / MM)','_dehors(l) * (.8 / MM)'); r('_dehors(l) * (6.5 / MM)','_dehors(l) * (5.0 / MM)')
r('S_PENE = {"PP_PENE_AR": (1024.0, 16.0), "PP_PENE_HAUT": (497.0, 15.0), "PP_PENE_AV": (184.0, 15.0), "PP_PENE_BAS": (1862.0, 34.0)}','S_PENE = {"PP_PENE_AR": (1024.0, 16.5), "PP_PENE_HAUT": (497.0, 16.0), "PP_PENE_AV": (184.0, 16.0), "PP_PENE_BAS": (1862.0, 26.0)}')
r('G_PENE = {"PP_PENE_AR": dict(pivot=(-36, -19.0), bout=(0, 17.0)), "PP_PENE_HAUT": dict(pivot=(-31, -16.0), bout=(0, 20.0)), "PP_PENE_AV": dict(pivot=(-31, -16.0), bout=(0, 20.0)), "PP_PENE_BAS": dict(pivot=(-31, -18.0), bout=(0, 20.0))}',
 'G_PENE = {"PP_PENE_AR": dict(pivot=(-52, -19.0), bout=(0, 25.0)), "PP_PENE_HAUT": dict(pivot=(-46, -20.0), bout=(0, 26.0)), "PP_PENE_AV": dict(pivot=(-42, -20.0), bout=(0, 26.0)), "PP_PENE_BAS": dict(pivot=(-46, -20.0), bout=(0, 26.0))}')
r('FENTE = {"PP_PENE_AR": (58, 22, 6), "PP_PENE_HAUT": (56, 17, 8.4), "PP_PENE_AV": (56, 17, 8.4), "PP_PENE_BAS": (56, 19, 9.4)}','FENTE = {"PP_PENE_AR": (52, 20, 6), "PP_PENE_HAUT": (52, 17, 8.4), "PP_PENE_AV": (52, 17, 8.4), "PP_PENE_BAS": (50, 19, 9.4)}')
r('DX = -14.0  ','DX = 1.0  ')
r('R["tige"] = _rec(TR_, *Q_TIGE, 25, 10.5, 5, 0, 3); R["cordon"] = _rond(*Q_CORDON, 4.6, 12); return R','R["tige"] = _rec(TR_, *Q_TIGE, 34, 14.0, 6.8, 0, 3); return R')
r('Q_TIGE, Q_CORDON = _traverse(*MV.TIGE, 2400, 2560), _traverse(*MV.CORDON, 2560, 2700)','Q_TIGE, Q_CORDON = _traverse(*MV.TIGE, 2400, 2560), TR_.pied(np.array(MV.CORDON[1]), 2560, 2700)')
r('bande(TR_, L_AR + .75, L_AV - .75, extra=NICHE)','bande(TR_, L_AR + .75, L_AV - .75, [(Q_CORDON[0], 8.0, float(TR_.w(Q_CORDON[0])) - 13.0)])')
r('("PP_PENE_BAS", "centreur", "anneau", "tige", "cordon")','("PP_PENE_BAS", "centreur", "anneau", "tige")')
# logements plus grands que la fente
r('def tranche():','''def logis(N_, k):
    """logement noir d'un pene, plus grand que sa fente (le bras y tourne) : retour sombre derriere le bord, puis boite"""
    l, u = S_PENE[k]; L_, H, r = FENTE[k]; c = _rec(N_, l, u, L_, H, r, DX); px = G_PENE[k]["pivot"][0]; s = 1.0 if N_.M(l, u)[:3, 0] @ (N_.p(l + 1, u)[0] - N_.p(l - 1, u)[0]) > 0 else -1.0; x, y = (c[:, 0] - l) * s, c[:, 1] - u; x0, x1 = px - 11.0, DX + L_ / 2 + 4.0; X_ = x0 + (x - DX + L_ / 2) / L_ * (x1 - x0); Y_ = y / (H / 2) * max(H / 2 + 1.5, 10.5)
    M = N_.M(l, u); pt = lambda a, b, dz: N_.p(l + s * a, u + b) - N_.n(l + s * a, u + b) * (dz / MM); A = pt(x, y, 5.0); B = pt(X_, Y_, 6.4); h = (B - M[:3, 3]) @ M[:3, 2]; return tend(np.stack([A, B], 1), "noir_mat", True, vers=M[:3, 2]) + puits(B, B - np.outer(h + 33.0 / MM, M[:3, 2]), "noir_mat")


def tranche():''')
r('for k in S_PENE: fe = fe + fond_trou(TR_, R[k], 31.0)','for k in S_PENE: fe = fe + logis(TR_, k)')
r('(("PP_PENE_AR", (72, 32, 7)), ("PP_PENE_BAS", (74, 36, 14)))','(("PP_PENE_AR", (72, 29, 7)), ("PP_PENE_BAS", (72, 34, 14)))')
r('(("PP_PENE_AR", 32.2), ("PP_PENE_BAS", 32.6))','(("PP_PENE_AR", 31.2), ("PP_PENE_BAS", 31.0))')
r('_poly(31, 16, 8, pas=30), -1.0, 1.4, .6, "plastique_noir", [_poly(22.5, 8.2, 4)])','_poly(40, 17.5, 8.6, pas=30), -1.0, 1.4, .6, "plastique_noir", [_poly(31.5, 11.5, 5.7)])')
r('''    l, u = Q_CORDON; M = TR_.M(l, u); fe = fe + fond_trou(TR_, R["cordon"], 24.0) + X.lisse(revolution(f((-1, 9.5), (1.0, 9.5), (1.8, 8.7), (1.8, 5.2), (.8, 4.2), (-6, 4.0)), 16, "visserie", seuil=40), 50).T(M)
''','''    M = X.repere(MV.CORDON[1], TR_.n(*Q_CORDON)[0], TR_.M(*Q_CORDON)[:3, 0]); fe = fe + X.bloc(_pm(_poly(13, 9, 2)), -4.5 / MM, -2.6 / MM, .02, "alu_brosse").T(M)
''')
r('def _poly(L, H','def _pm(P): return [(x / MM, y / MM) for x, y in P]\ndef _poly(L, H')
# prises : AR traite comme les deux gaches, en noir
r('for k in ("PP_PENE_HAUT", "PP_PENE_AV"):\n        l, u = _u_tot(k)','for k in GACHES:\n        l, u = _u_tot(k)')
r('GACHE = (33.0, 21.0)','GACHES = ("PP_PENE_HAUT", "PP_PENE_AV", "PP_PENE_AR"); GACHE = (33.0, 21.0)')
r('for k in ("PP_PENE_AR", "PP_PENE_BAS") for c in T_(BN, k)','for k in ("PP_PENE_BAS",) for c in T_(BN, k)')
r('bande(CL, av + .75, L_AR - .75, A), T_(CL, "PP_PENE_AR"), r=3.0','bande(CL, av + .75, L_AR - .75, A), r=3.0')
r('for k in ("PP_PENE_HAUT", "PP_PENE_AV"): g, _ = gache(k); go = go + g; fe = fe + logement(k)','for k in GACHES:\n        g, _ = gache(k); fe = fe + logement(k)\n        if k == "PP_PENE_AR": g.m = ["acier_phosphate" if m == DORE else m for m in g.m]; fe = fe + g          # receptacle arriere : meme construction, noir [P] ref. 01\n        else: go = go + g')
r('for k in ("PP_PENE_AR", "PP_PENE_BAS"):\n        q = p[k]','for k in ("PP_PENE_BAS",):\n        q = p[k]')
r('for k in ("PP_PENE_AR", "PP_PENE_BAS")] + [(DOIGT_C','for k in ("PP_PENE_BAS",)] + [(DOIGT_C')
open(f,"w",encoding="utf-8").write(s)
