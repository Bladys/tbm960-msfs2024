import io
D='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/moteur/src/'
def fichier(n, subs):
    s=io.open(D+n,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in s else '\n'
    for a,b in subs:
        a=a.replace('\n',nl); b=b.replace('\n',nl); assert s.count(a)==1,(n,s.count(a),a[:110]); s=s.replace(a,b)
    io.open(D+n,'w',encoding='utf-8',newline='').write(s); print(n,len(subs))
fichier('pieces_moteur.py',[
# moyeu : metal plus clair, comme les vues officielles
('p = disque(cercle(0, 0, K.R_BRIDE, 72), 0, .53, t, "acier_usine", c=.05)','p = disque(cercle(0, 0, K.R_BRIDE, 72), 0, .53, t, "visserie", c=.05)'),
('p = p + rev([(-.40, 0), (-.40, 1.28), (-.34, 1.34), (.02, 1.34)], 48, "acier_usine")','p = p + rev([(-.40, 0), (-.40, 1.28), (-.34, 1.34), (.02, 1.34)], 48, "visserie")'),
# cuvette continue
('(7.3, 4.20), (7.65, 4.40), (8.0, 4.62), (8.3, 4.87), (8.6, 5.14), (8.85, 5.42), (9.1, 5.72), (9.3, 6.0), (9.5, 6.28), (9.72, 6.52),','(7.3, 4.20), (7.65, 4.40), (7.9, 4.55), (8.1, 4.70), (8.3, 4.87), (8.45, 5.0), (8.6, 5.14), (8.73, 5.28), (8.86, 5.43), (9.0, 5.59), (9.15, 5.78), (9.3, 6.0), (9.5, 6.28), (9.72, 6.52),'),
('fond = np.where((d > 0) & (b > 0) & corps, b - np.sqrt(np.maximum(d, 0)), 99.0)','fond = np.where((b > 0) & corps, b - np.where(d > 0, 1, -1.5) * np.sqrt(abs(d)), 99.0)'),
# ecrans
('def traversees(e, jeu=.10):','def traversees(e, jeu=.14):'),
('def cloison(e, contour, r_int, nb, r_b, fin="noir_satin", ep=.07):','def cloison(e, contour, r_int, nb, r_b, fin="noir_satin", ep=.07, t_ar=.10):'),
('+ couronne(ecrou(.17, tige_=.10, n=8), nb, e + ep, r_b, 3, "ar")\n\n\ndef cloison_1','+ couronne(ecrou(.17, tige_=t_ar, n=8, rondelle=t_ar > 0), nb, e + ep, r_b, 3, "ar")\n\n\ndef cloison_1'),
('return cloison(e, courbe(ECRAN_1, 2), 9.0, 24, 9.22) +','return cloison(e, courbe(ECRAN_1, 2), 9.0, 24, 9.22, t_ar=0) +'),
('return cloison(K.E_ECRANS[2], c, 8.3, 20, 8.9)','return cloison(K.E_ECRANS[2], c, 8.3, 20, 9.22)'),
('(b - .33, 7.0), (b - .33, 8.22), (b - .03, 8.22), (b, 8.18), (b, 7.0)]','(b - .33, 7.0), (b - .33, 8.22), (b - .05, 8.22), (b - .01, 8.18), (b - .01, 7.0)]'),
# reservoir et voyant
('balaye(b, .075, 8, f).T(M) + balaye(coude([(1.42, 1.9, z), (1.42, -3.05, z), (1.79, -3.05, z), (1.79, 1.9, z)], .17), .075, 8, f).T(M)','balaye(b, .10, 10, f).T(M) + balaye(coude([(1.40, 1.9, z), (1.40, -3.05, z), (1.76, -3.05, z), (1.76, 1.9, z)], .17), .10, 10, f).T(M)'),
('extrusion(rect(3.05, 3.05, .35), 8.3, 9.0, fin=f).T(radial(ev + .15, 196))','extrusion(rect(3.05, 3.05, .35), 8.3, 9.0, fin=f).T(radial(ev + .30, 196))'),
('M = radial(K.E_VOYANT + .15, 196)','M = radial(K.E_VOYANT + .30, 196)'),
('r = .675; h0, h1 = -2.43, 2.43; g, d = .14, (-2.30, 2.20)','r = .675; h0, h1 = -2.43, 2.43; g, d = .115, (-2.30, 2.20)'),
('p = bloc(stade(.78), 0, .07, .03, "primaire_vert") + bloc(stade(.72), .06, .115, .02, "noir_satin")','p = bloc(stade(.94), 0, .07, .03, "primaire_vert") + bloc(stade(.80), .06, .115, .02, "noir_satin")'),
# tubes du flanc droit : au-dessus des joints bleus, passe-parois dans la paroi arriere
('p = tuyau([P(236, 9.3, 55.0), P(236, 9.3, 53.5), P(233, 9.25, 41.2), P(232.3, 9.5, 39.6),','p = tuyau([P(236, 9.42, 55.0), P(236, 9.42, 50.6), P(233, 9.42, 41.2), P(232.3, 9.6, 39.6),'),
('raccord(.24, "inox").T(repere(P(236, 9.3, 55.2), (0, 0, 1)))','raccord(.24, "inox").T(repere(P(236, 9.42, 55.2), (0, 0, 1)))'),
('P(th + 1, R + .4, 37.6), P(th, R - .25, 40.2), P(th, R - .35, 46.0), P(th - 1, R - .5, 54.5), P(th - 3, 8.2, 58.2)]','P(th + 1, R + .4, 37.6), P(th, 9.36, 40.2), P(th, 9.36, 50.6), P(th - 1, 9.15, 54.4), P(th - 3, 8.2, 58.2)]'),
('+ manchette(polaire(R + .4, th), r)\n','+ manchette(polaire(R + .4, th), r) + passe_paroi(polaire(9.36, th), r)\n'),
('for e, k in ((28.0, .4), (42.6, -.29), (50.0, -.42)):\n        p = p + collier(P(262, 9.55 + k, e), (0, 0, 1), .15, polaire(1, 280) + (0,), l=.5, lp=.35, vis=False) + collier(P(268, 9.75 + k, e), (0, 0, 1), .19, polaire(1, 270) + (0,), l=.5, lp=.35)',
 'for e, a, b in ((27.0, 9.95, 10.15), (42.6, 9.36, 9.36), (47.0, 9.36, 9.36)):\n        p = p + collier(P(262, a, e), (0, 0, 1), .15, polaire(1, 280) + (0,), l=.5, lp=.35, vis=False) + collier(P(268, b, e), (0, 0, 1), .19, polaire(1, 270) + (0,), l=.5, lp=.35)'),
('"inox") + manchette(polaire(9.97, 232), .24)','"inox") + manchette(polaire(9.97, 232), .24) + passe_paroi(polaire(9.42, 236), .24)'),
('''    for q in (a[8], b[4]):                                                                                                   # passe-parois dans la paroi arriere du plenum
        p = p + revolution([(-.16, .30), (-.16, .56), (-.10, .62), (.10, .62), (.16, .56), (.16, .30)], 18, "gaine_noire", seuil=60).T(repere((q[0], q[1], A_E - 50.42), (0, 0, 1)))
    return p + manchette((6.78, -7.45), .40) + manchette((7.8, -6.65), .30)
''','''    return p + manchette((6.78, -7.45), .40) + manchette((7.8, -6.65), .30) + passe_paroi((6.35, -7.12), .40) + passe_paroi((7.05, -6.45), .30)


def passe_paroi(q, r):
    """Passe-paroi de caoutchouc dans la paroi arriere du plenum (rayon 12,1 a e = 49,45, puis 9,1 a e = 50,59)."""
    e = 50.59 - (math.hypot(*q) - 9.1) * .38
    return revolution([(-.22, r), (-.22, r + .16), (-.16, r + .22), (.16, r + .22), (.22, r + .16), (.22, r)], 18, "gaine_noire", seuil=60).T(repere((*q, A_E - e), (0, 0, 1)))
'''),
# harnais
('a, t = au_long(S, f * longueur(S)[-1]); pt = patte or tuple(-np.array([a[0], a[1], 0]) / max(np.hypot(a[0], a[1]), 1e-6)); k = k + collier(a, t, r, pt, l=.42, lp=.42)',
 'a, t = au_long(S, f * longueur(S)[-1]); pt = patte or tuple(-np.array([a[0], a[1], 0]) / max(np.hypot(a[0], a[1]), 1e-6)); pose_ = 37.4 < A_E - a[2] < 50 and np.hypot(a[0], a[1]) > 12; k = k + collier(a, t, r, pt, l=.42, lp=.10 if pose_ else .42, vis=not pose_)      # pose_ : couche sur la virole du plenum'),
('P(133, 11.2, 30.0), P(129, 11.9, 33.0), P(128, 12.35, 35.85), P(128, 12.68, 38.2), P(129, 12.66, 41.0), P(134, 12.63, 45.6), P(150, 12.6, 48.0), P(180, 12.58, 48.6), P(202, 12.55, 48.7), P(216, 12.5, 50.2)','P(133, 11.1, 30.0), P(129, 11.6, 33.0), P(128, 12.05, 35.85), P(128, 12.68, 38.2), P(129, 12.66, 41.0), P(134, 12.64, 45.4), P(144, 12.64, 47.4), P(157, 12.64, 48.3), P(174, 12.64, 48.6), P(190, 12.64, 48.7), P(204, 12.6, 48.9), P(216, 12.5, 50.2)'),
('P(217, 12.4, 51.7), P(227, 13.1, 53.2), P(231, 12.9, 55.4)]','P(217, 12.4, 51.7), P(227, 12.8, 53.2), P(231, 12.85, 55.4)]'),
('fil([P(128, 12.3, 35.8), P(128, 11.6, 36.3),','fil([P(128, 12.0, 35.7), P(128, 11.6, 36.3),'),
('P(176, 10.15, 38.4), P(175, 9.85, 39.6), P(166, 9.6, 40.9), P(158, 9.5, 42.2), P(152, 9.5, 43.6), P(147, 9.5, 44.9)], .165, (.40, .85))','P(175, 10.15, 38.3), P(175.5, 9.85, 39.6), P(167, 9.5, 40.7), P(159, 9.15, 41.8), P(153, 9.15, 43.0), P(149, 9.4, 44.0), P(147, 9.5, 44.9)], .165, (.40,))'),
('fil([P(174, 10.2, 38.2), P(186, 10.1, 38.5), P(199, 9.9, 39.4), P(206, 9.55, 40.9), P(207, 9.4, 42.2)], .165, (.2,))','fil([P(175.3, 9.88, 39.45), P(180, 9.8, 40.1), P(190, 9.8, 40.5), P(200, 9.7, 40.8), P(206, 9.5, 41.4), P(207, 9.4, 42.2)], .165, (.45,))'),
])
fichier('finitions.py',[('"fonte_reducteur": ((.150, .147, .141), .42,','"fonte_reducteur": ((.205, .202, .195), .42,')])
fichier('cotes_moteur.py',[('E_INJECTEURS = 28.95','E_INJECTEURS = 28.75')])
fichier('decors.py',[('gris, noir_, ciel, or_ = (108, 107, 105, 255)','gris, noir_, ciel, or_ = (125, 124, 122, 255)'),('brun, sombre, bout, bl = (104, 42, 32, 255), (58, 36, 29, 255)','brun, sombre, bout, bl = (100, 48, 42, 255), (60, 42, 38, 255)')])
