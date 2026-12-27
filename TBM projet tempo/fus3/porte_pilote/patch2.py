W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/"
f=W+"src/pieces_fus_porte_pilote.py"; s=open(f,encoding="utf8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('''def ouvre(s, PR):
    """section de l'habillage echancree devant les gaches : au milieu de l'ouverture il ne reste que la bande du cote de la cabine ; les points sautes se rangent sur la tranche, qui reste fermee"""
    PR = PR.copy(); D1 = [float(np.interp(RANG_BANDE, np.arange(10), PR[i, :10, 1])) for i in range(len(s))]
    for i, v in enumerate(s):
        t = min(max((DEMI_REC - min(abs(v - c) for c in S_RECEPT)) / (DEMI_REC - DEMI_BANDE), 0.0), 1.0)''',
'''def ouvre(s, PR, centres=S_RECEPT, demi=DEMI_REC, fond=DEMI_BANDE, rang=RANG_BANDE):
    """section de l'habillage echancree devant les gaches : au milieu de l'ouverture il ne reste que la bande du cote de la cabine ; les points sautes se rangent sur la tranche, qui reste fermee.
    demi, fond : demi-largeurs de l'echancrure au bord et au fond ; rang : point de la section ou elle s'arrete"""
    PR = PR.copy(); D1 = [float(np.interp(rang, np.arange(10), PR[i, :10, 1])) for i in range(len(s))]
    for i, v in enumerate(s):
        t = min(max((demi - min(abs(v - c) for c in centres)) / (demi - fond), 0.0), 1.0)''')
r('''    def bande(a, b, fin, pas=2.6, plus=()): s = pas_s(a, b, pas=pas, tol=.02, fin=.55, plus=plus); PR = retour(habit(s), K.point(au(s)[0])[:, 1]); return file_(s, ouvre(s, PR) if len(plus) else PR, fin)
    cl = bande(s_ar, s_av, "garniture_claire", plus=[c + e * v for c in S_RECEPT for e in (-1, 1) for v in (DEMI_REC, 1.19, 1.08, .97, DEMI_BANDE, .30)])          # une seule piece : elle passe derriere les gaches
    for a, b in ((S0, s_ar - .03), (s_av + .03, TOUR + BAS[0])): gr = gr + bande(a, b, "gris_boitier", 3.4)''',
'''    def bande(a, b, fin, pas=2.6, ec=None):
        plus = [c + e * v for c in ec[0] for e in (-1, 1) for v in np.r_[np.linspace(ec[1], ec[2], max(2, math.ceil((ec[1] - ec[2]) / .12) + 1)), .35 * ec[2]]] if ec else (); s = pas_s(a, b, pas=pas, tol=.02, fin=.55, plus=plus); PR = retour(habit(s), K.point(au(s)[0])[:, 1]); return file_(s, ouvre(s, PR, *ec) if ec else PR, fin)
    cl = bande(s_ar, s_av, "garniture_claire", ec=(S_RECEPT, DEMI_REC, DEMI_BANDE, RANG_BANDE))          # une seule piece : elle passe derriere les gaches
    for a, b in ((S0, s_ar - .03), (s_av + .03, TOUR + BAS[0])): gr = gr + bande(a, b, "gris_boitier", 3.4, ec=((S_CORDON,), .21, .17, 1.88) if a > 60 else None)          # a l'avant, echancrure d'ou sort le cordon''')
r('''def retour(P, y):
    """trois derniers points''','''S_CORDON = s_y(1.45, False)                                                          # echancrure de l'habillage gris d'ou sort le cordon de retenue [P] n330kt_XF


def retour(P, y):
    """trois derniers points''')
a=s.index('    M = sur_cadre(s_y(1.45, False), -2.18); fe = fe + X.bloc(X.rect(1.65, .62, .17, pas=30)'); z=s.index('    M = sur_cadre(s_y(2.35, False), -2.90); fe = fe + revolution(')
s=s[:a]+'''    M = rep_chant(S_CORDON, -1.96, -.004) @ RX; fe = fe + X.bloc(X.rect(1.62, .44, .17, cy=-.02, pas=30), -.014, .034, .010, "alu_brosse").T(M) + X.bloc(X.rect(.33, .34, .02, cy=.27, pas=90), -.075, -.040, .005, "alu_brosse").T(M) + tetes(M, [(-.46, .05, .02), (.46, .05, .02)], .065, "cadmium_jaune", 8)          # equerre claire du cordon, glissee sous le bord de l'habillage, et ses deux rivets [P] n330kt_XF
'''+s[z:]
a=s.index("    # cordon : trace porte ouverte"); z=s.index("    L.append(dict(p=X.lisse(p, 150), nom=\"PP_CORDON\"")
s=s[:a]+'''    # cordon : trace porte ouverte, en (d, e) devant le montant : il sort de l'echancrure, passe sur l'equerre et sur le joint, contourne l'arete de la baie, puis file vers la porte ; ramene porte fermee par l'inverse de sa pose
    P1 = F.matrice(*F.AXES["PORTE_PILOTE"]); Mo = MV.pose_cordon(P1, 1.0); b = F.applique(P1, MV.CORDON[1][None])[0]; q, w, _ = au(S_CORDON); l = [K.point(q + e * w, d)[0] for d, e in ((-2.44, .20), (-2.38, .06), (-2.22, -.12), (-1.98, -.175), (-1.45, -.225), (-.70, -.165), (-.10, -.15), (.18, -.10))]
    p = X.cable(l + [l[-1] + .43 * (b - l[-1]) + np.array([.04, 0, -.11]), b], .11, 10, "gaine_verte", pas=.24); p.v = F.applique(np.linalg.inv(Mo), p.v)
'''+s[z:]
r('ref="[M] n330kt_XF, n330kt_ml_pil", libelle="Cordon vert tressé qui retient la porte ouverte"','ref="[P] n330kt_XF [M] n330kt_ml_pil", libelle="Cordon vert tressé qui retient la porte ouverte ; il sort d\'une échancrure de l\'habillage"')
open(f,"w",encoding="utf8",newline="").write(s); compile(s,f,"exec"); print("ok")
