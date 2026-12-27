# premiere serie : verin, support, durites, palier droit
import re
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/src/"
def lit(f): 
    b=open(S+f,"rb").read(); return b.decode("utf-8").replace("\r\n","\n"), b"\r\n" in b
def ecrit(f,t,crlf): open(S+f,"wb").write((t.replace("\n","\r\n") if crlf else t).encode("utf-8"))
def rem(t,a,b,n=1):
    assert t.count(a)==n,(t.count(a),a[:90]); return t.replace(a,b)
# ---- cotes
t,c=lit("cotes_train.py")
t=rem(t,"R_VERIN = 1.475                                   # corps de 75 mm [P] ; proportions de l'image du fabricant : ferme 7,35 D, sorti 10,45 D, tige 0,45 D",
"R_VERIN = 1.422                                   # corps de 72 mm : les longueurs 20,90 et 29,72 in donnent 7,35 D et 10,45 D, les proportions de l'image du fabricant, pour D = 2,844 in [O] ; mesure directe 75 mm [P] ; tige 0,45 D")
t=rem(t,"(-8.0, -22.6), (-6.42, -22.6), (-6.42, -16.62), (-4.5, -16.62), (-4.5, -8.80)]","(-8.0, -22.6), (-6.42, -22.6), (-6.42, -13.70), (-4.5, -13.70), (-4.5, -8.80)]")
ecrit("cotes_train.py",t,c)
# ---- verin
t,c=lit("pieces_train_verin.py")
t=rem(t,"V0, V1, LS = v_(K.VERIN_AR), v_(K.AXE_VERIN), K.L_SORTI; AXV = (V1 - V0) / LS; D = 2 * K.R_VERIN\nMV = repere(V0, AXV, HAUT); ME = repere(V0, (0, AXV[1], AXV[2]), HAUT); MO = repere(V1, (0, AXV[1], AXV[2]), HAUT)",
"V0, V1, LS = v_(K.VERIN_AR), v_(K.AXE_VERIN), K.L_SORTI; AXV = (V1 - V0) / LS; D = 2.95          # toutes les cotes du corps sont ecrites pour D = 2,95 in ; ECH les ramene au diametre reel\nECH = 2 * K.R_VERIN / D; ME0 = repere(V0, (0, AXV[1], AXV[2]), HAUT)\nMV = repere(V0, AXV, HAUT) @ np.diag([ECH, ECH, ECH, 1]); ME = ME0 @ np.diag([ECH, ECH, ECH, 1]); MO = repere(V1, (0, AXV[1], AXV[2]), HAUT)")
t=rem(t,"r1, rg = K.R_VERIN, 1.49","r1, rg = .5 * D, 1.49")
t=rem(t,"def tige_chrome(): return rond(17.30, LS - 2.70, RTIGE, 36, \"chrome\").T(MV)","def tige_chrome(): return rond(17.30, (LS - 2.36) / ECH, RTIGE, 36, \"chrome\").T(MV)")
t=rem(t,"def contre_ecrou(): return (tige(-2.72, -2.25, .62, 24, OCRE, .04) + propre(six_pans(1.46, .41, fin=OCRE, z0=-2.275, deux_faces=True))).T(MO)",
"def contre_ecrou(): return (tige(-2.38, -2.00, .62, 24, OCRE, .04) + propre(six_pans(1.46, .36, fin=OCRE, z0=-2.06, deux_faces=True))).T(MO)          # verin ferme, la levre du nez s'arrete a 2,4 in de l'oeil [O]")
a=t.index("# ------------------------------------------------------------------ support arriere et flexibles : fixes"); b=t.index("def _bout(p, d, r=.27, l=.80):")
t=t[:a]+'''# ------------------------------------------------------------------ support arriere et flexibles : fixes
PIED = dict(x=(-6.40, -5.90), base=(-76.95, -75.22, -16.05, -13.75), r=.80)      # patte de l'axe arriere (repere H) : ses deux faces, son embase sur la paroi droite (a, a, y, y), rayon autour de l'axe [E]


def support_ar():
    """Patte forgee qui porte en porte-a-faux l'axe de l'oeil arriere, du cote de la paroi droite. Cote roue on ne voit que l'oeil rond et sombre du verin, une rondelle et l'ecrou a creneaux au milieu : image 6:50
    de la video d'un TBM 900 [V]. Les deux grosses durites passent, sur cette image, la ou un pied rejoindrait la paroi droit derriere l'oeil : la patte part donc vers l'avant et le haut ; elle est cachee par l'oeil et estimee [E]."""
    o, x0, x1 = v_(K.VERIN_AR), *PIED["x"]; a0, a1, y0, y1 = PIED["base"]; Mx = repere((0, 0, 0), (0, 1, 0), (0, 0, 1)); xp = -K.DEMI_SOUTE + .012
    f = prisme(enveloppe([(o[1], o[2], PIED["r"]), (-14.95, -76.15, .72)], 40), PYZ, x0, x1, .05); f = union(f, pave(tra((xp + .20 + x1) / 2, -14.95, -76.02), x1 - xp - .20, 1.35, .74, .10), r=.22)
    f = union(f, pave(tra(xp + .125, (y0 + y1) / 2, (a0 + a1) / 2), .25, y1 - y0, a1 - a0, .05), r=.20)
    p = rond(1.10, (o[0] - x0 + .02) / ECH, .50, 18, ACIER).T(ME @ Mx) + revolution([(1.225, .49), (1.225, .74), (1.255, .76), ((o[0] - x1) / ECH - .005, .76), ((o[0] - x1) / ECH - .005, .49)], 22, ACIER, ferme=True, seuil=40).T(ME @ Mx)
    p = p + rond(-1.225, -1.10, .50, 18, ACIER).T(ME @ Mx) + (revolution([(1.205, 0), (1.205, .70), (1.225, .72), (1.262, .72), (1.275, .705), (1.275, 0)], 24, SOMBRE, seuil=40).T(repere((0, 0, 0), (0, -1, 0), (0, 0, 1))) + ecrou_goupille(.95, .20, .36, ACIER, .12, n=14).T(repere((0, -1.265, 0), (0, -1, 0), norme((1, 0, .4))))).T(ME)
    p = p + somme([vis6(.34, .15, "visserie", 0).T(repere((xp + .25, y, a), (1, 0, 0), (0, 0, 1)) @ rot("Z", 37 * a)) for y in (y0 + .30, y1 - .30) for a in (a0 + .27, a1 - .27)])
    return reunit("VERIN_SUPPORT_AR", usine(f, (xp - .02, min(y0, o[1] - PIED["r"]) - .05, o[2] - PIED["r"] - .05), (x1 + .02, y1 + .05, a1 + .05), "VERIN_SUPPORT_AR_f", 620, CORPS, None, .055, plan=40, soin=[((x0, o[1], o[2]), (x1, o[1], o[2]), PIED["r"])]), lisse(p, 40))


'''+t[b:]
a=t.index("def flexibles():"); b=t.index("def _embout_durite(b, d):")
t=t[:a]+'''def flexibles():
    q = lambda *a: pt(MV, *a); p = Piece(); av = v_((0, 0, 1.0))
    # deux flexibles hydrauliques : raccord tournant sur le tuyau du verin, embout, boucle qui remonte vers l'arriere le long du plafond [V], coude sur la paroi droite [E]
    for (X, Y), fin_ in ((RAC1, (-11.10, -87.25)), (RAC2, (-12.35, -86.45))):
        m = q(X, Y, Z_RAC); p = p + (six6(.62, .42, ALU, .175) + revolution([(1.20, 0), (1.20, .175), (.38, .175), (.38, .26), (1.02, .28), (1.06, .25), (1.95, .25), (1.95, 0)], 10, ALU, seuil=30)).T(repere(m, -AXV))
        c, b = _coude(fin_, av); e = b + av * 1.16; p = p + c + _bout(e, -av); d = q(X, Y, Z_RAC - 1.90 / ECH)
        k = .42 * np.linalg.norm(e - d); B = [d, d - AXV * k, e + av * k, e]; p = p + balaye([sum(c_ * q_ for c_, q_ in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), B)) for t in np.linspace(0, 1, 14)], .20, 10, "flexible_noir")
    # deux grosses durites anti-feu lisses [V] : l'image 6:50 d'un TBM 900 montre leur croisement, B devant A
    for k, P in enumerate((DURITE_A, DURITE_B)):
        c, b = _coude((P[0][1], -86.6), av); P = souple([v_(q_) for q_ in P], 1.0); l = longueur(P)[-1]; p = p + c + _embout_durite(b, av) + balaye(P, .37, 12, "flexible_rouge")
        if k == 0:                                                              # A : bandes de reperage bleue, jaune et blanche juste au-dessus du tube a ressort [V], puis coude de bout cache par ce tube [E]
            c, b = _coude((P[-1][1] - 2.02, P[-1][2]), (0, 1, 0)); p = p + c + _embout_durite(b, (0, 1, 0)); s0 = float(longueur(P)[int(np.abs(P[:, 1] + 19.05).argmin())])
            for s, fin in ((s0, "silicone_bleu"), (s0 + .32, "jaune_vif"), (s0 + .64, "cable_blanc")): a, t = au_long(P, s); p = p + rond(-.155, .155, .400, 14, fin).T(repere(a, t))
        else:                                                                   # B : virole serree a mi-chemin, ligature blanche au coude, puis raccord droit tourne vers l'avant [V], recoupe sur la photo de face du 960 (28kemb) [P], visse dans un petit bloc du rebord fixe [E]
            a, t = au_long(P, float(longueur(P)[int(np.abs(P[:, 2] + 80.4).argmin())])); p = p + revolution([(-.42, 0), (-.42, .385), (-.39, .405), (-.12, .405), (-.09, .425), (.09, .425), (.12, .405), (.39, .405), (.42, .385), (.42, 0)], 14, ALU, seuil=40).T(repere(a, t))
            i = int(np.hypot(P[:, 1] + 18.75, P[:, 2] + 67.75).argmin()); M = repere(P[i], norme(P[i + 1] - P[i - 1]), (1, 0, 0)); p = p + rond(-.07, .07, .392, 14, "cable_blanc").T(M) + boite((.34, .50), (-.10, .10), (-.11, .11), fin="cable_blanc", chanfrein=.02).T(M)
            d = norme(P[-1] - P[-2]); M = repere(P[-1], d); p = p + (rond(-.42, .30, .412, 14, ALU) + rond(.28, .62, .30, 12, ALU) + six_pans(.74, .30, fin=ALU, z0=.60) + rond(.88, 1.24, .22, 12, ALU) + six_pans(.56, .20, fin=ALU, z0=1.22)).T(M)
            e = P[-1] + d * 1.38; p = p + bloc([(-.30, -.62), (.34, -.62), (.34, .34), (-.30, .34)], 0, .34, .05, CORPS, bas=.05).T(repere(e, (0, 0, 1), (-1, 0, 0)) @ rot("Z", 180)) + vis6(.25, .11, "visserie", 0).T(repere(e + (0, -.44, .33), (0, 0, 1)))
    return p


# Trajets des deux durites, du premier raccord (paroi droite) au dernier, lus point par point sur l'image 6:50 d'un TBM 900 [V] (moyenne de deux calages de la camera) ; l'ecart en x, qu'une seule image ne donne pas,
# est choisi pour que B passe devant A et a cote du verin [E]. A longe la paroi derriere l'oeil du verin ; B la croise devant, longe le verin puis descend jusqu'a son raccord, recoupe en (-6,0 ; -23,2 ; -64,3) avec la photo de face du 960 [P].
DURITE_A = [(-6.928, -10.60, -85.18), (-6.93, -10.95, -84.1), (-6.93, -12.00, -82.9), (-6.93, -13.50, -80.9), (-6.93, -14.80, -79.1), (-6.93, -15.95, -77.95), (-6.92, -17.20, -76.85), (-6.86, -18.30, -76.15), (-6.80, -19.30, -75.80), (-6.86, -20.20, -75.72), (-6.928, -21.00, -75.72)]
DURITE_B = [(-6.928, -14.30, -85.18), (-6.86, -14.75, -84.0), (-6.62, -15.80, -82.6), (-6.52, -16.50, -81.3), (-6.42, -16.95, -80.2), (-6.32, -17.30, -79.0), (-6.22, -17.70, -77.2), (-6.20, -17.60, -74.5), (-6.18, -17.62, -72.0), (-6.12, -17.85, -69.9), (-6.05, -18.30, -68.2), (-6.00, -19.30, -67.65),
            (-5.95, -20.60, -67.60), (-5.90, -21.80, -67.10), (-5.93, -22.55, -65.95), (-5.98, -22.85, -65.25)]


'''+t[b:]
ecrit("pieces_train_verin.py",t,c)
print("ok")
