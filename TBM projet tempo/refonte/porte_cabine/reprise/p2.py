F="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/pieces_fus_porte_cabine.py"
s=open(F,encoding="utf-8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("pied = np.where(a > -205.0, np.interp(x, *_PIED) - y, w);","pied = np.where(a > -205.0, np.minimum(np.interp(x, *_PIED) - y, np.maximum(w, a + 199.72)), w);")
# coin bas arriere : pan arrondi, coiffe pleine sur la structure noire
r("u - 3.30, ub - u, _bout_bande(u) - .05 - a, r=.12), a + 233.4)","u - 3.30, ub - u, (_bout_pan(y, u) - a) * .92, r=.12), a + 233.4)")
r("np.minimum(np.minimum(-.25 - w, 2.9 - u), a + 240.0))","np.minimum(np.minimum(-.25 - w, 2.9 - u), a + 237.72))")
r('''def champ_bosse(P):''','''def _bout_pan(y, u):
    """bord arriere du pan plat : droit contre le mur du chant, puis une courbe douce qui rejoint le flanc de la bosse, sans pointe [M] F-HAHF, N960DH."""
    k = rampe(y, -14.9, -12.1); return (_bout_bande(u) - .05) * (1 - k) + (_a_ar(y) + .12) * k


def champ_bosse(P):''')
r("corps = _smax(corps, -creux, r=.05); return B._u2(corps, pan, .20)","corps = _smax(corps, -creux, r=.05); corps = np.maximum(corps, np.minimum(-.16 - w, -237.66 - a)); return B._u2(corps, pan, .20)      # au bout arriere, la garniture coiffe la structure")
# bourrelet plus gros, poche fermee sous lui
r(".08 + .32 * np.sin(",".08 + .37 * np.sin(")
r("C_POCHE; u, v = (a - a0) / (l - b), np.maximum(y - y0, 0) / (h - b);","C_POCHE; l = l - 1.0 * rampe(-y, -1.75, -.6); u, v = (a - a0) / (l - b), np.maximum(y - y0, 0) / (h - b);")
r("np.minimum(r0 + .22 - x, 2.0 - y)","np.minimum(r0 + .27 - x, 2.0 - y)")
# sangle : la bande entiere, avec ses deux coutures, ramenee a la largeur de la sangle
r('''; l, e = .92, .040
    return RB.ruban(''','''; l, e = 1.10, .040
    p = RB.ruban(''')
r('''"sangle_sombre", section=[(-l / 2, e), (l / 2, e)])
''','''"sangle_sombre", section=[(-l / 2, e), (l / 2, e)]); b = RB.B["sangle_sombre"]; k = b["haut_mm"] / 25.4 / (l + .20); m = (b["v0"] + b["v1"]) / 2; p.uv = [[(u * k, m + (v - m) * k) for u, v in q] for q in p.uv]; return p
''')
r("rect(1.62, .92, .20, 0, 0, 30)","rect(1.78, .92, .20, 0, 0, 30)"); r("rect(1.16, .24, .10, 0, 0, 30)","rect(1.34, .24, .10, 0, 0, 30)"); r("for v in (-.62, .62): p = p + _vis(.125","for v in (-.66, .66): p = p + _vis(.125")
# hublot : baie a cadres emboites
r('''    y = K.point(P)[:, 1]; h = .17 * rampe(y, 11.55, 12.75) + .15 * rampe(y, 12.4, 17.5); h = h * rampe(_dist_ligne(P, bords[0]), .10, 2.7)
    for q in bords[1:]: h = h * rampe(_dist_ligne(P, q), .10, 2.0 if len(q) and np.ptp(q[:, 1]) > 3 else .5)
    return h''','''    _BORDS[:] = [np.array(q) for q in bords]; y = K.point(P)[:, 1]; h = .17 * rampe(y, 11.55, 12.75) + .15 * rampe(y, 12.4, 17.5)
    for q in bords[1:]:
        if np.ptp(q[:, 1]) > 3: h = h + .34 * rampe(-_dist_ligne(P, q), -3.2, -.1) * rampe(y, 11.9, 14.6)      # la garniture avance autour du hublot : la baie a de la profondeur
        else: h = h * rampe(_dist_ligne(P, q), .10, .5)
    return h * rampe(_dist_ligne(P, bords[0]), .10, 2.7)


_BORDS = []


def _tour_cadre(e=0.0):
    """contour de l'encadrement interieur du hublot (module vitrage) a l'ecart e, son dehors, et l'etroitesse voulue en bas, au ras du levier."""
    VI = __import__("pieces_fus_vitrage"); k, C_ = VI.bord_interieur("F3"); w = T._dehors(C_); R_ = C_ + VI.largeur_conge("F3", w)[:, None] * w; R_ = T.serre(T.propre(T.direct(K.de_theta(np.stack([T.tour(k.theta(R_[:, 0], R_[:, 1])), R_[:, 1]], 1)))), 4.0, 6.0); w = T._dehors(R_); f = .22 + .78 * rampe(K.point(R_)[:, 1], 11.8, 13.8); return R_ + (e * f)[:, None] * w, w, f


def cadre_hublot_int():
    """baie du hublot vue de la cabine : deux gradins clairs emboites entre la garniture et le conge du module vitrage, et le joint noir au bord de la vitre teintee [M] gradins et trait sombre des photos de cabine du 960 et de 930_8 ; largeurs [E]."""
    R_, w, f = _tour_cadre(); h = galbe_haut(R_ + (.68 * f)[:, None] * w, list(_BORDS)); g = -F.GARNI; sec = [(-.05, .03, 0), (0, -.045, 0), (.05, -.065, 0), (.25, -.065, 0), (.30, -.085, .45), (.34, -.10, .45), (.53, -.10, .45), (.58, -.07, 1), (.62, -.10, 1), (.74, -.10, 1), (.79, -.06, 1), (.79, .06, 1)]
    p = moul(np.stack([np.stack([e * f, g + z - k * h], 1) for e, z, k in sec], 1), ["garniture_grise"] * 3 + ["garniture_claire"] * 8 + ["garniture_grise"], R_, w)
    k, C_ = __import__("pieces_fus_vitrage").bord_interieur("F3"); C_ = T.serre(C_, 4.0, 6.0); w = T._dehors(C_); s = [(-.075, -2.18), (-.07, -2.25), (-.03, -2.285), (.045, -2.285), (.075, -2.18)]; n = len(C_); V = np.concatenate([k.point(C_ + e * w, d) for e, d in s]); L_ = T.longueur(C_); Fa, U = [], []
    for q in range(5):
        for i in range(n): j, t = (i + 1) % n, (q + 1) % 5; Fa.append((q * n + i, t * n + i, t * n + j, q * n + j)); U.append([(L_[i], .1 * q + 900), (L_[i], .1 * q + 900.1), (L_[i + 1], .1 * q + 900.1), (L_[i + 1], .1 * q + 900)])
    return lisse(p, 50) + lisse(Piece().ajoute(V, Fa, U, "joint_noir"), 60)''')
r('__import__("pieces_fus_vitrage").trou_garniture(K, "F3", .045)','T.decale(_tour_cadre(.70)[0], -.045)')
r('''    q = tablette()
''','''    ajoute(cadre_hublot_int(), "PC_HUBLOT_CADRE", "PORTE_CABINE", "Baie du hublot de la porte, vue de la cabine : deux gradins clairs emboîtés et joint noir au bord de la vitre", "[P] [M] [E]", (-12, 0, 0), "P", 1.0, detail="GARNITURE")
    q = tablette()
''')
# ferrures : platines satinees, galets cercles, gaines
r('else "rouge_brique"      # brun-rouge des poulies en toile bakelisee, sRGB (120, 66, 56) a (140, 62, 45) sur N330KT ; rouge_brique est la finition existante la plus proche','else "bois_vernis"      # brun-rouge des poulies en toile bakelisee vernie, sRGB (120, 66, 56) a (140, 62, 45) sur N330KT ; bois_vernis est la finition existante la plus proche\nFIN_PLAT = "gris_boitier"                                        # platines : satin plus clair que le chant, comme sous le soleil des photos')
r('r = .433; a = np.array(q[:2]','r = .475; a = np.array(q[:2]')
r('p = bloc(rect(1.62, .86, .17, 0, .06, 45), -.02, .045, .016, "peinture_noire") + revolution([(.03, 0), (.03, r - .02), (.06, r), (.155, r), (.175, r - .02), (.175, .335),','p = bloc(rect(1.66, .92, .17, 0, .06, 45), -.02, .055, .028, FIN_PLAT) + revolution([(.03, 0), (.03, r - .02), (.06, r), (.150, r), (.190, r - .03), (.190, r - .085), (.175, r - .10), (.175, .335),')
r('fins=[br] * 5 + [ni] * 3 + [vi] * 4, seuil=60)\n    p = p + bloc(adouci(','fins=[br] * 3 + [ni] * 3 + [br] + [ni] * 3 + [vi] * 4, seuil=50)\n    p = p + bloc(adouci(')
r('p = p + _vis(.082, "cadmium_jaune").T(tra(x, -.20, .044))','p = p + _vis(.105, "cadmium_jaune").T(tra(x, -.20, .054))')
r('9), -.02, .05, .018, "peinture_noire", trous','9), -.02, .055, .026, FIN_PLAT, trous'); r('_vis(.088, "cadmium_jaune").T(Mp @ tra(x, 0, .049))','_vis(.105, "cadmium_jaune").T(Mp @ tra(x, 0, .054))')
r('bloc(rect(.90, .40, .10, -.05, 0, 45), -.02, .10, .025, "peinture_noire")','bloc(rect(.90, .40, .10, -.05, 0, 45), -.02, .10, .025, FIN_PLAT)')
r('6), -.02, .08, .025, "peinture_noire") + axe(z)','6), -.02, .08, .030, FIN_PLAT) + axe(z)'); r('.14, 45), -.02, .09, .025, "peinture_noire")','.14, 45), -.02, .09, .030, FIN_PLAT)')
r('.045, 8, "acier_nu")\n','.062, 8, "gaine_noire")\n')
open(F,"w",encoding="utf-8",newline="").write(s); print("ok")
