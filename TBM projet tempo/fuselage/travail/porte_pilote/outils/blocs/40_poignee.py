# ================================================================== poignee exterieure, serrure [M] planche 087 du manuel et hf_pilote
LEV_L, LEV_H, LEV_R = 5.50, 1.04, .665                                               # longueur du levier depuis son axe, hauteur, rayon du bout rond


def contour_levier(j=0.0, x1=None):
    """contour du levier exterieur dans son repere (X vers le bout, Y vers le bas), agrandi de j"""
    r, h, l = LEV_R + j, LEV_H / 2 + j, (LEV_L if x1 is None else x1) + j; a0 = math.degrees(math.asin(h / r)); a = np.linspace(a0, 360 - a0, 25); P = [(r * math.cos(v * RAD), r * math.sin(v * RAD)) for v in a]; c = .07 + j
    return P + [(l - c, -h), (l - .3 * c, -h + .3 * c), (l, -h + c), (l, h - c), (l - .3 * c, h - .3 * c), (l - c, h)]


def contour_trou(j=0.0):
    """ouverture de la cuvette autour du levier : elle le suit de pres, sauf devant le bout avant, ou un croissant noir laisse le bout s'enfoncer quand on appuie sur PUSH [M] hf_pilote, planche 087"""
    h, l = LEV_H / 2 + .055 + j, LEV_L + .055 + j; r = lambda v: .735 + j + .13 * (1 - lisse_(abs(v - 180), 22, 46)); a0 = math.degrees(math.asin(h / (.735 + j))); c = .07 + j
    return [(r(v) * math.cos(v * RAD), r(v) * math.sin(v * RAD)) for v in np.r_[np.linspace(a0, 130, 6), np.linspace(134, 226, 13), np.linspace(230, 360 - a0, 6)]] + [(l - c, -h), (l - .3 * c, -h + .3 * c), (l, -h + c), (l, h - c), (l - .3 * c, h - .3 * c), (l - c, h)]


def poignee():
    L = []; M = M_POI; Z = rep_poignee(); st = stade(STADE[0] - .04, STADE[1] - .04, cx=CX_POI); tr = contour_trou()
    pla = T.tole("PP_POIGNEE_CUVETTE", K, plat(M, st), trous=[plat(M, tr)], d0=-.05, d1=-.006, maille=(1.0, 1.6), biseau=.012, fin="alu_poli_ext", fin_dos="alu_poli_ext", fin_chant="alu_poli_ext", bord=(.6, 1.2))
    L.append(dict(p=pla, nom="PP_POIGNEE_CUVETTE", os_=PP, atlas="D", densite=1.6, eclate=(17, 0, 0), ref="[O] planche 087 [M] hf_pilote", libelle="Cuvette polie de la poignée extérieure, découpée autour du levier"))
    # boite du mecanisme sous la platine : bride, parois, fond, palier de l'axe
    c2 = contour_trou(.02); c2 = c2[:25:2] + c2[25:]; b = extrusion(stade(STADE[0] + .30, STADE[1] + .30, cx=CX_POI, n=9), -.115, -.075, trous=[c2], fin="peinture_noire") + gobelet(c2, -.70, -.080, "noir_mat") + tige(-.69, -.52, .30, 14, "acier_phosphate", .03)
    # serrure : bague chromee, barillet de bronze, fente de la cle, couvercle de poussiere
    s = revolution([(-.09, .27), (-.004, .3025), (.012, .295), (.018, .275), (.012, .245), (-.012, .236)], 24, "chrome", ferme=True) + revolution([(-.012, .24), (.004, .222), (.004, .0)], 20, "bronze") + X.bloc(X.rect(.20, .046, .02), .0045, .010, .003, "fond_vis") + X.bloc(X.rect(.05, .10, .02, cx=-.065), .0045, .0095, .003, "fond_vis")
    L.append(dict(p=(b + s.T(tra(CX_POI + STADE[0] / 2 - .94, 0, -.004) @ rot("Z", 90))).T(M), nom="PP_POIGNEE_BOITE", os_=PP, atlas="D", densite=1.2, ouvert=1, eclate=(13, 0, 0), ref="[O] planche 087 [M]", libelle="Boîte du mécanisme de la poignée extérieure et serrure à clé"))
    # levier affleurant : plaque a bout rond, trait pres du bout, nervure dessous
    z0, z1 = -.245, -.008; xt = LEV_L - .38; a = X.bloc([p for p in contour_levier(0, xt - .012) if True], z0, z1, .022, "alu_poli_ext", bas=.03); e = X.bloc(X.rect(LEV_L - xt - .012, LEV_H, .05, cx=(LEV_L + xt + .012) / 2, pas=30), z0, z1, .022, "alu_poli_ext", bas=.03); n = X.bloc(X.rect(4.42, .66, .10, cx=3.19), -.345, -.20, .01, "alu_poli_ext", bas=.05)
    n = n + X.bloc(X.rect(.26, .90, .02, cx=xt), -.215, -.05, .005, "peinture_noire") + tige(-.40, -.22, .20, 16, "acier_poli", .02)
    L.append(dict(p=(a + e + n).T(Z), nom="PP_LEVIER_EXT", os_="PP_LEVIER_EXT", atlas="D", densite=1.6, eclate=(22, 0, 0), ref="[O] planche 087 [M] hf_pilote", libelle="Levier extérieur affleurant : on appuie sur PUSH, le bout sort, puis on le tourne vers le bas"))
    # reperes : PUSH se lit de bas en haut au bout avant ; fleche et lettres noires, sans fond, derriere la cuvette [M] hf_pilote
    o = (Z @ [-.10, 0, 0, 1])[:3]; DECORS.append(dict(nom="pp_push", sur="PP_LEVIER_EXT", o=tuple(o), n=tuple(Z[:3, 2]), x=tuple(-Z[:3, 1]), l=DE.TAILLES["pp_push"][0], h=DE.TAILLES["pp_push"][1], forme="rect", libelle="Marquage PUSH gravé sur le bout avant du levier", ref="[O] planche 087"))
    o = (Z @ [CX_POI + STADE[0] / 2 + .72, -.20, 0, 1])[:3]; DECORS.append(dict(nom="pp_turn_to_open", sur="PP_PEAU", o=tuple(o), n=tuple(Z[:3, 2]), x=tuple(Z[:3, 0]), l=DE.TAILLES["pp_turn_to_open"][0], h=DE.TAILLES["pp_turn_to_open"][1], forme="rect", libelle="Autocollant TURN TO OPEN, flèche vers le bas", ref="[M] hf_pilote, planche 087"))
    return L


# ================================================================== levier et bouton interieurs [M] poignee_porte_pilote (gros plan), t980_pilote_z, hls_vyb, n964bl_46_pilote, planche 088
LI_L, LI_R, LI_B = 5.98, .66, .53                                                    # entraxe des deux bouts ronds du levier interieur, rayon du cote de l'axe, rayon du bout


def rep_int(o):
    """repere d'une commande interieure : X vers l'avant, Y vers le haut, Z vers la cabine"""
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, 0, 1), (0, 1, 0), (-1, 0, 0), o; return M


def olive(x1, r1, x2, r2, n):
    """contour convexe de deux cercles poses sur l'axe X, n points par bout, pris aux memes directions quelle que soit la taille"""
    f = math.acos(np.clip((r1 - r2) / max(x2 - x1, 1e-6), -1, 1)); a, b = np.linspace(-f, f, n), np.linspace(f, 2 * math.pi - f, n); return np.r_[np.stack([x2 + r2 * np.cos(a), r2 * np.sin(a)], 1), np.stack([x1 + r1 * np.cos(b), r1 * np.sin(b)], 1)]


def ourlet(x, r, sens, ang, haut, m=13):
    """bout chrome du levier : la tranche polie y descend plus bas que le long des cotes, jusqu'a une limite courbe ; haut(t) : descente a l'angle t (degres) compte depuis l'axe"""
    V = []
    for v in np.linspace(-ang, ang, m): c, s, h = sens * math.cos(v * RAD), math.sin(v * RAD), haut(abs(v)); V.append([(x + q * c, q * s, z) for q, z in ((r, .02), (r, -h), (r - .07, -h), (r - .07, .02))])
    return coque(np.array(V), "chrome")


def levier_int():
    """lame plate a bouts ronds, plus large vers l'axe : face et tranche chromees ; corps noir en retrait derriere elle, qui s'evase en un socle rond pose sur la paroi"""
    L = []; M = rep_int(MV.INT); zm = MV.INT[0] - x_fond(MV.INT[2]); l, r, b = LI_L, LI_R, LI_B; ep = lambda x: .46 - .037 * x                    # zm : hauteur de la paroi, derriere le levier ; ep : epaisseur du corps noir
    p = X.bloc(olive(0, r, l, b, 17), 0, .17, .045, "chrome"); o1, o2 = olive(0, r - .035, l, b - .035, 12), olive(0, r - .08, l, b - .08, 12); p = p + coque(np.array([np.c_[o2, -ep(o2[:, 0])], np.c_[o1, .045 - ep(o1[:, 0])], np.c_[o1, np.full(24, .02)]]), "plastique_noir")
    p = p + ourlet(0, r - .003, -1, 78, lambda v: .005 + .235 * math.sqrt(max(1 - (v / 78) ** 2, 0))) + ourlet(l, b - .003, 1, 80, lambda v: .005 + .245 * min(1.0, (80 - v) / 42) ** .7)
    S_ = [(-.36, .575, 1.95, 0), (-.475, .60, 1.62, 0), (-.55, .635, 1.34, 0), (-.63, .685, 1.12, 0), (-.72, .75, .98, 0), (zm + .085, .82, .90, 1), (zm + .03, .885, .90, 1), (zm + .008, .94, .94, 1), (zm + .008, .53, .53, 1), (zm - .22, .53, .53, 0)]; t = np.arange(28) * 2 * math.pi / 28; pn = (x_fond(MV.INT[2] - .5) - x_fond(MV.INT[2] + .5))          # socle : (z, rayon, avancee sous la lame, suit la pente de la paroi) ; il s'evase et se pose sur elle, son axe y entre
    p = p + coque(np.array([np.stack([np.where(np.cos(t) > 0, xf, R_) * np.cos(t), R_ * np.sin(t), z + sp * pn * np.where(np.cos(t) > 0, xf, R_) * np.cos(t)], 1) for z, R_, xf, sp in S_]), "plastique_noir")
    L.append(dict(p=p.T(M @ rot("Z", MV.INT_REPOS)), nom="PP_LEVIER_INT", os_="PP_LEVIER_INT", atlas="C", densite=1.6, eclate=(-16, 0, 0), ref="[P] poignee_porte_pilote [M] t980_pilote_z, hls_vyb", libelle="Levier intérieur : lame chromée polie sur un corps noir ; on le tire et on le monte pour ouvrir la porte"))
    b = revolution([(-.115, 0), (-.115, .55), (-.10, .565), (-.03, .565), (-.008, .55), (0, .515), (-.012, .45), (-.03, .36), (-.03, 0)], 28, "plastique_noir")
    L.append(dict(p=b.T(rep_int(MV.BOUTON)), nom="PP_BOUTON", os_="PP_BOUTON", atlas="C", densite=1.4, eclate=(-18, 0, 0), ref="[M] hls_vyb, n330kt_ml_pil", libelle="Bouton de déverrouillage : on le tient enfoncé pour pouvoir bouger le levier"))
    zb = MV.BOUTON[0] - x_fond(MV.BOUTON[2]); q = revolution([(zb - .10, .60), (zb - .10, 1.075), (zb + .012, 1.075), (zb + .150, .8525), (zb + .168, .70), (zb + .150, .665), (zb + .11, .635), (zb + .07, .605)], 28, "garniture_noire", ferme=True, seuil=60)
    L.append(dict(p=q.T(rep_int(MV.BOUTON)), nom="PP_BAGUE_BOUTON", os_=PP, atlas="C", densite=1.2, eclate=(-14, 0, 0), ref="[P] poignee_porte_pilote [M] hls_vyb, n330kt_ml_pil", libelle="Cuvette moulée autour du bouton de déverrouillage"))
    return L
