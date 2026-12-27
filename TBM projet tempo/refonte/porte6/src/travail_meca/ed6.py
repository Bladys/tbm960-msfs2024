f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,n)
r('return 6.0 + 28.0 * lisse_','return 8.0 + 26.0 * lisse_'); r('(np.asarray(h0(l)) - 6) / 28','(np.asarray(h0(l)) - 8) / 26'); r('def _cA(l): return IN_(l, 2.6, 6)','def _cA(l): return IN_(l, 2.6, 8)')
r('"PP_PENE_HAUT": (497.0, 16.0), "PP_PENE_AV": (184.0, 15.0), "PP_PENE_BAS": (1862.0, 26.0)','"PP_PENE_HAUT": (497.0, 24.5), "PP_PENE_AV": (184.0, 24.5), "PP_PENE_BAS": (1862.0, 27.0)')
r('cx, cz = bx - 2.0, -11.0','cx, cz = bx - 2.0, -6.0')
r('q([(px, pz, 7.0), (cx, cz, 4.6)]','q([(px, pz, 6.4), (cx, cz, 4.6)]')
r('B - np.outer(h + 33.0 / MM, M[:3, 2])','B - np.outer(h + PROF_L / MM, M[:3, 2])')
r('def logis(N_, k):','PROF_L = 41.0                                                                          # fond des logements, derriere la tranche\ndef logis(N_, k):')
# tige : attaches decalees vers la tole, a la mesure de la nouvelle tranche
r('applique_mouvement()\nFENTE','applique_mouvement()\nFENTE')
r('PENES6 = {}\n','_yt = TR_.M(2478.0, 12.0)[:3, 1]; TIGE6 = tuple(np.round(np.array(v, float) + _yt * 6.5 / MM, 4) for v in (np.array([23.60, -4.03, -116.66]), np.array([23.45, -4.00, -117.43])))          # tige basse : les deux attaches glissent de 6,5 mm vers la tole, elle ne coupe plus le bord de la tranche\nPENES6 = {}\n')
r('mv.GROUPES[k]["origine"] = tuple(mv.axe_pene(mv.PENES[k])[0])','mv.GROUPES[k]["origine"] = tuple(mv.axe_pene(mv.PENES[k])[0])\n    mv.TIGE = TIGE6; mv.GROUPES["PP_CORDON_BAS"]["origine"] = tuple(TIGE6[0])')
r('_rec(TR_, *Q_TIGE, 34, 14.0, 6.8, 0, 3)','_rec(TR_, Q_TIGE[0], 13.0, 13, 16.8, 5, .7, 3)')
r('_plaque(TR_, l, u, _poly(40, 17.5, 8.6, pas=30), -1.0, 1.4, .6, "plastique_noir", [_poly(31.5, 11.5, 5.7)])','_plaque(TR_, l, 13.0, _poly(20, 21.0, 6, .7, pas=30), -1.0, 1.2, .5, "plastique_noir", [_poly(12.6, 16.4, 4.8, .7)])')
r('t = (tige(0, d, .095, 12','t = (tige(0, d, .080, 12')
# joint : recule de 2 mm la ou il longe la tole en tournant
r('V = np.stack([EX(l, E_TUBE + R_TUBE * math.cos(v)','et = E_TUBE - 2.2 * lisse_(l, 2290, 2350) * (1 - lisse_(l, 2430, 2470)); V = np.stack([EX(l, et + R_TUBE * math.cos(v)')
# cordon : par-dessus le caisson
r('b, .095, 8' if 'b, .095, 8' in s else 'b], .095, 8','F.applique(P1, EX(np.array([Q_CORDON[0]]), 3.5, D0(Q_CORDON[0]) + 4.0))[0], F.applique(P1, EX(np.array([Q_CORDON[0]]), -8.0, D0(Q_CORDON[0]) + 24.0))[0], b], .085, 8')
r('EX(np.array([lc]), -3.5, 34.0)','EX(np.array([lc]), -6.5, 36.0)'); r('EX(np.array([lc]), -3.8, 12.0)','EX(np.array([lc]), -5.5, 12.0)'); r('EX(np.array([lc]), -3.2, -3.0)','EX(np.array([lc]), -4.5, -5.0)')
open(f,"w",encoding="utf-8").write(s)
f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_meca/passages.py"; s=open(f).read()
r('VU.setdefault(k,[]).append((round(t,3),len(o),q.mean(0).round(1).tolist()))','VU.setdefault(k,[]).append((round(t,3),len(o),q.mean(0).round(1).tolist()))\n                kk=next((x for x in k if x.startswith("PP_PENE")),None)\n                if kk: r=(np.c_[q,np.ones(len(q))]@np.linalg.inv(M["PORTE_PILOTE"]@Z.rep_pene(kk)).T)[:,:3]*25.4; print("   ",k,"t",round(t,3),"repere du pene, min",r.min(0).round(1),"max",r.max(0).round(1))')
open(f,"w").write(s)
