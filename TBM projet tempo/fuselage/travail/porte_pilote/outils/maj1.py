# nouveau levier interieur, bouton, bague
f = "blocs/40_poignee.py"; t = open(f, encoding="utf8").read(); i = t.index("# ================================================================== levier et bouton interieurs")
n = '''# ================================================================== levier et bouton interieurs [M] poignee_porte_pilote (gros plan), t980_pilote_z, hls_vyb, n964bl_46_pilote, planche 088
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
    L = []; M = rep_int(MV.INT); zm = MV.INT[0] - x_fond(MV.INT[2]); l, r, b = LI_L, LI_R, LI_B; ep = lambda x: .46 - .22 * np.clip(x / l, 0, 1)                    # zm : hauteur de la paroi, derriere le levier ; ep : epaisseur du corps noir
    p = X.bloc(olive(0, r, l, b, 17), 0, .17, .045, "chrome"); c = X.bloc(olive(0, r - .035, l, b - .035, 12), -1.0, .02, .001, "plastique_noir", bas=.12); k = c.v[:, 2] < 0; c.v[k, 2] *= ep(c.v[k, 0]); p = p + c
    p = p + ourlet(0, r - .003, -1, 78, lambda v: .005 + .235 * math.sqrt(max(1 - (v / 78) ** 2, 0))) + ourlet(l, b - .003, 1, 80, lambda v: .005 + .245 * min(1.0, (80 - v) / 42) ** .7)
    S_ = [(-.36, .575, 1.42, .55), (-.475, .60, 1.05, .565), (-.55, .635, .74, .58), (-.63, .685, .48, .60), (-.72, .75, .28, .64), (-.81, .82, .14, .72), (-.90, .87, .05, .83), (zm - .13, .88, .02, .86)]
    p = p + coque(np.array([np.c_[olive(0, a, x, c, 13), np.full(26, z)] for z, a, x, c in S_]), "plastique_noir")
    L.append(dict(p=p.T(M @ rot("Z", MV.INT_REPOS)), nom="PP_LEVIER_INT", os_="PP_LEVIER_INT", atlas="C", densite=1.6, eclate=(-16, 0, 0), ref="[P] poignee_porte_pilote [M] t980_pilote_z, hls_vyb", libelle="Levier intérieur : lame chromée polie sur un corps noir ; on le tire et on le monte pour ouvrir la porte"))
    b = revolution([(-.115, 0), (-.115, .55), (-.10, .565), (-.03, .565), (-.008, .55), (0, .515), (-.012, .45), (-.03, .36), (-.03, 0)], 28, "plastique_noir")
    L.append(dict(p=b.T(rep_int(MV.BOUTON)), nom="PP_BOUTON", os_="PP_BOUTON", atlas="C", densite=1.4, eclate=(-18, 0, 0), ref="[M] hls_vyb, n330kt_ml_pil", libelle="Bouton de déverrouillage : on le tient enfoncé pour pouvoir bouger le levier"))
    zb = MV.BOUTON[0] - x_fond(MV.BOUTON[2]); q = revolution([(zb - .10, .60), (zb - .10, 1.035), (zb + .010, 1.03), (zb + .05, .975), (zb + .12, .90), (zb + .175, .83), (zb + .19, .765), (zb + .175, .71), (zb + .13, .655), (zb + .075, .605)], 32, "garniture_noire", ferme=True, seuil=60)
    L.append(dict(p=q.T(rep_int(MV.BOUTON)), nom="PP_BAGUE_BOUTON", os_=PP, atlas="C", densite=1.2, eclate=(-14, 0, 0), ref="[P] poignee_porte_pilote [M] hls_vyb, n330kt_ml_pil", libelle="Cuvette moulée autour du bouton de déverrouillage"))
    return L
'''
t = t[:i] + n; compile(t, f, "exec"); open(f, "w", encoding="utf8", newline="\n").write(t); print("bloc 40 ecrit")
