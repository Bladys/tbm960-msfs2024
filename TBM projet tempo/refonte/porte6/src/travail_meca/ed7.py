f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,n)
r('l, u = S_PENE[k]; z = _dehors(np.array([l]))[0]; M = TR_.M(l, u);','l, u = S_PENE[k]; M = TR_.M(l, u); z = _dehors(np.array([l]))[0]; z = _n(z + PENCHE.get(k, 0) * M[:3, 2]);')
r('def rep_pene(k):','PENCHE = {"PP_PENE_HAUT": 1.0, "PP_PENE_AV": 1.0}                                      # 0 : parallele a la garniture ; 1 : a mi-chemin de la normale de la tranche\ndef rep_pene(k):')
r('r_t=1.2, prof_t=6.0','r_t=1.2, prof_t=3.4'); r('A = pt(x, y, 5.0); B = pt(X_, Y_, 6.4)','A = pt(x, y, 3.0); B = pt(X_, Y_, 4.2)')
r('dz=5.0, fin="noir_mat"','dz=2.8, fin="noir_mat"')
r('TIGE6 = tuple(np.round(np.array(v, float) + _yt * 6.5 / MM, 4) for v in (np.array([23.60, -4.03, -116.66]), np.array([23.45, -4.00, -117.43])))','TIGE6 = tuple(np.round(np.array(v, float) + _yt * 6.5 / MM + TR_.M(2478.0, 12.0)[:3, 2] * d / MM, 4) for v, d in (((23.60, -4.03, -116.66), 6.5), ((23.45, -4.00, -117.43), 0)))')
r('elle ne coupe plus le bord de la tranche','elle ne coupe plus le bord de la tranche ; la chape recule de 6,5 mm vers le cadre')
r('fe = fe + tige(-.30, .30, .055, 10, DORE, .012).T(X.repere(A, M[:3, 0]))','''fe = fe + tige(-6.4 / MM, 6.4 / MM, 1.4 / MM, 10, DORE, .012).T(X.repere(A, M[:3, 0])); h = float(a[2]) * MM; y = float(a[1]) * MM; x = float(a[0]) * MM
    for sx in (-1, 1): fe = fe + X.bloc(_pm(X.enveloppe([(y, h, 4.2), (y + 3, .5, 5.5), (y - 3, .5, 5.5)], 14)), -.75 / MM, .75 / MM, .4 / MM, "acier_phosphate", bas=.4 / MM).T(M @ tra((x + sx * 4.9) / MM, 0, 0) @ rot("Z", 90) @ rot("X", 90))''')
r('_plaque(N_, l, u, _poly(40, 18, 4), -1.0, 1.4, .6, "plastique_noir", [_poly(17, 12, 3)]); c = _rec(N_, l, u, 17, 12, 3)','_plaque(N_, l, u, _poly(34, 17, 4), -1.0, 1.4, .6, "acier_phosphate") + somme([vis_laiton(2.4, n=8).T(M @ tra(x / MM, 0, 1.4 / MM)) for x in (-12.5, 12.5)])')
open(f,"w",encoding="utf-8").write(s)
f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_meca/passages.py"; s=open(f).read()
r('                C=B[i][0]; q=np.array([C[P[i][3][a]].mean(0) for a,b in o]); k=(P[i][0],P[j][0]);','''                k=(P[i][0],P[j][0]); w=1 if k[1].startswith(("PP_PENE","PP_CORDON")) else 0; w=0 if k[0].startswith(("PP_PENE","PP_CORDON")) else w; ij=(i,j)[w]; ou=(j,i)[w]; C=B[ou][0]; q=np.array([C[P[ou][3][ab[1-w]]].mean(0) for ab in o])
                if k[w].startswith("PP_CORDON"):          # attaches : voulues a moins de 12 mm
                    a_,b_=Z.MV.TIGE if k[w]=="PP_CORDON_BAS" else Z.MV.CORDON; b_=pt(M["PORTE_PILOTE"],np.array(b_)); q=q[np.minimum(np.linalg.norm(q-a_,axis=1),np.linalg.norm(q-b_,axis=1))>.47]
                    if not len(q): AT.add(k); continue''')
r('VU={}','AT=set(); VU={}'); r('if kk: r=','if kk and (len(VU[k])==1 or t==1): r=')
s+='\nprint("contacts limites aux attaches (moins de 12 mm) :",sorted(AT))\n'
open(f,"w").write(s)
