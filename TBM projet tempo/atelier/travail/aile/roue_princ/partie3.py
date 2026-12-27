

# ================================================================== 5. disque 159-02700
Z_DISQUE = (2.37, 2.75)                                   # x 79,07 a 79,45 : les languettes tournent dans les encoches de la couronne [O] ; G.ROUE_X["disque"] le mettait dans le voile


def trou_serrure(r_bord, r_trou, r0, demi, n, a):
    """Fente radiale terminee par un trou rond, ouverte sur le bord : points dans le sens direct du contour exterieur, au droit de l'angle a."""
    t = math.degrees(math.asin(demi / r0)); C = [(r_bord, -demi)] + [(r_trou + r0 * math.cos(b * RAD), r0 * math.sin(b * RAD)) for b in np.linspace(-t, t - 360, n + 1)] + [(r_bord, demi)]; return tourne2(C, a)


def disque():
    """Neuf languettes au droit des encoches, neuf fentes en trou de serrure a mi-chemin, un lamage autour de chaque trou cote frein [O]"""
    r, C, D, L = 4.53, [], [], []; z0, z1 = Z_DISQUE
    for t in T_CLES:
        lang = [(4.52, -.325), (4.60, -.255), (4.815, -.255), (4.85, -.22), (4.85, .22), (4.815, .255), (4.60, .255), (4.52, .325)]; arc = [polaire(r, t - 19.4), polaire(r, t - 11)] + tourne2(lang, t) + [polaire(r, t + 11), polaire(r, t + 19.4)]
        C += arc + trou_serrure(r - .004, 3.56, .14, .04, 8, t + 20); D += arc + trou_serrure(r - .004, 3.56, .313, .04, 12, t + 20)
        L.append((trou_serrure(3.56 + .31, 3.56, .313, .04, 12, t + 20)[1:-1], trou_serrure(3.56 + .31, 3.56, .14, .04, 8, t + 20)[1:-1]))
    b = boucle(2.80, 40); s, a = "disque_acier", "acier_sombre"; zc = z1 - .058; F_ = []
    p = plan([C, b], z0, s) + plan([D, b], z1, s, 20) + paroi(b, z0, b, z1, a, 40); u = 0.0
    for k in range(9):                                                                                      # tranche : une bande par secteur, plus basse entre le lamage et le dos
        q = C[k * 23:(k + 1) * 23 + 1] if k < 8 else C[k * 23:] + C[:1]; d = D[k * 27:(k + 1) * 27 + 1] if k < 8 else D[k * 27:] + D[:1]; dec = 100 + 60 * k
        p = p + bande_ouverte(z3(q[:12], z0), z3(d[:12], z1), a, dec) + bande_ouverte(z3(q[-2:], z0), z3(d[-2:], z1), a, dec + 20)
        e, i = L[k]; m0, m1 = (e[0], i[0]), (e[-1], i[-1])                                                  # e : cercle du lamage, i : trou ; la fente les relie
        p = p + bande_ouverte(z3(e, z1), z3(e, zc), a, dec + 25) + bande_ouverte(z3(i, zc), z3(i, z0), a, dec + 30) + plan([[*e, *i[::-1]]], zc, s, dec + 40)
        for x, y, b0 in ((q[12 - 1], e[0], i[0]), (q[-2], e[-1], i[-1])): p = p + polygone([(*x, z0), (*x, z1), (*y, z1), (*y, zc), (*b0, zc), (*b0, z0)], a, dec + 50)
    return lisse(p, 40)


# ================================================================== 6. frein : plateau de reaction, garnitures, plateau de pression
X_FREIN = 80.83                                           # face du corps de frein ; empilement des plans Parker cale sur la fourche de G [O]
ZQ = X_FREIN - XJ                                         # z du corps -> repere de la roue
Z_PLATEAU, Z_PRESSION = (2.11, 2.24), (2.87, 3.00)
BLOCS = [(2.80, -.37), (2.80, .37), (2.91, .50), (4.29, .745), (4.43, .62), (4.465, 0), (4.43, -.62), (4.29, -.745), (2.91, -.50)]      # garniture, 16 par face [O]


def plateau():
    """Plateau de reaction et tube de couple, boulonnes au corps par six vis [O] ; forme du tube simplifiee"""
    p = revolution([(2.11, 2.09), (2.11, 4.44), (2.13, 4.475), (2.22, 4.475), (2.24, 4.45), (2.24, 2.74), (2.30, 2.56), (2.42, 2.40), (2.62, 2.34), (3.038, 2.34), (3.038, 1.75), (2.93, 1.75), (2.93, 2.09)], 40, "acier_phosphate", ferme=True, seuil=40)
    for t in (72, 162, 252, 342): p = p + bloc(rect(.46, .44, .03, 2.44, 0, 45), 2.40, 3.02, .02, "acier_nu").T(rot("Z", t))       # cles du tube, qui guident le plateau de pression [O]
    return p


def garnitures(): return somme([extrusion(BLOCS, a, b, fin="garniture_frein").T(rot("Z", 22.5 * k)) for a, b in ((2.225, 2.355), (2.763, 2.885)) for k in range(16)])


def pression():
    """Plateau de pression : quatre fentes radiales en trou de serrure, rivets des garnitures sur deux cercles [O]"""
    C = []; a, b = Z_PRESSION
    for k in range(4):
        t = 10.5 + 90 * k; C += [polaire(4.51, t - 90 + d) for d in np.linspace(1.4, 88.6, 10)] + trou_serrure(4.506, 3.65, .155, .045, 8, t)
    p = extrusion(C, a, b, [boucle(2.74, 36)], "acier_phosphate", "acier_phosphate"); r = revolution([(b - .01, 0), (b - .01, .165), (b + .012, .15), (b + .012, 0)], 7, "bronze"); return p + somme([r.T(tra(*polaire(4.13, 22.5 * k))) for k in range(16)])


# ================================================================== 7. corps du frein, fonderie
#FORGE#


_TRAVAIL = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail", "aile", "roue_princ"))      # maillages deja calcules, seulement pour gagner du temps ; tout se refait sans eux


def forge(fonction, lo, hi, nom, triangles, fin, M, pas=.05, vif=.03):
    """fonction() rend (champ, zones) dans le repere du corps de frein"""
    f, zones = fonction(); cle = hashlib.md5((inspect.getsource(fonction) + repr((lo, hi, triangles, pas, CONTOUR, PORT, AXE_PORT)) + inspect.getsource(_aretes) + inspect.getsource(_repare)).encode()).hexdigest()[:16]
    d = os.path.join(_TRAVAIL, "cache"); fic = os.path.join(d, "%s_%s.npz" % (nom, cle)); m0 = fd.maille

    def m1(f_, lo_, hi_, pas_=.05):
        if os.path.exists(fic): z = np.load(fic); return z["V"], z["F"]
        V, F = _ferme(*m0(f_, lo_, hi_, pas_)); V, F = _repare(f_, *_reduit(f_, _aretes(f_, V, F, pas_), F, triangles))
        if os.path.isdir(_TRAVAIL):
            os.makedirs(d, exist_ok=True)
            for q in os.listdir(d):
                if q.startswith(nom + "_"): os.remove(os.path.join(d, q))
            np.savez(fic, V=V, F=F)
        return V, F
    fd.maille = m1
    try: return coule(f, lo, hi, nom, None, fin, M, pas, zones=zones, vif=vif)
    finally: fd.maille = m0


FREIN = ROUE @ tra(0, 0, ZQ)                               # repere du corps : X arriere, Y haut, z = 0 sur sa face exterieure, z < 0 vers la roue
CONTOUR = [(0, -4.16), (.89, -4.16), (1.40, -3.99), (1.64, -3.48), (1.63, -3.20), (3.41, -1.09), (3.81, -1.03), (4.10, -.81), (4.25, -.48), (4.26, -.20), (4.16, .35), (4.02, 1.14), (3.80, 2.43), (3.85, 2.51), (2.245, 3.50), (0, 3.50)]      # demi-contour, symetrique [O]
PORT, AXE_PORT = (3.05, 3.03, -.48), (.525, .851, 0)       # raccords sur les epaules [O]
A_BOULONS, A_PISTONS = (24, -6, -75, -105, 186, 156), (26, -4.5, -75.5, -104.5, 184.5, 154)      # degres, sur r 1,99 et 3,52 [O]


def champ_corps():
    I = np.eye(4); D = CONTOUR; C = adouci(D + [(-x, y) for x, y in D[:0:-1] if x > 0], [0, .0, .25, .25, .12, .10, .25, .25, .25, .3, .5, .5, .06, .12, .12, 0] + [.12, .12, .06, .5, .5, .3, .25, .25, .25, .10, .12, .25, .25, 0][:len([1 for x, y in D[:0:-1] if x > 0])], 15)
    f = prisme(C, I, -1.085, 0, .07); m = lambda x: (lambda g: (lambda Q: g(np.column_stack([np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]]))))(x)      # symetrie gauche-droite
    f = union(f, m(cylindre((4.155, .77, -.97), (4.155, .77, -.30), .33, .05)), r=.10)                                                    # bossages des temoins d'usure
    P, A = np.array(PORT), np.array(AXE_PORT); b = inter(cylindre(P - 1.10 * A + (0, 0, .02), P + (0, 0, .02), .56, .05), pave(repere(P - .55 * A, A), 1.4, .98, 1.12, .16), r=.03); f = union(f, m(b), r=.06)      # raccords, en relief sur la face
    f = union(f, tourne([(-1.95, 0), (-1.95, 1.22), (-1.90, 1.27), (-1.0, 1.36), (-1.0, 0)], I), r=.12)                                    # moyeu arriere, sur l'essieu
    f = moins(f, tourne([(.5, 0), (.5, 3.23), (0, 2.856), (-.73, 2.17), (-.87, 1.98), (-.905, 1.85), (-1.03, 1.55), (-1.10, 1.49), (-1.32, 1.49), (-1.32, 0)], I), r=.05)      # cuvette
    f = moins(f, prisme([(-1.75, 0), (1.75, 0), (1.75, 4.5), (-1.75, 4.5)], I, -.845, .5, .02), r=.05)                                      # passage de la demi-fourche, 3,5 in
    f = moins(f, cylindre((0, 4.194, -2), (0, 4.194, 1), 1.484, .01), r=.05)                                                               # haut de la paroi arriere, creux
    f = moins(f, m(prisme(adouci([(1.60, 2.05), (2.68, 2.05), (2.68, 3.9), (1.60, 3.9)], [.10, .30, 0, 0]), I, -.25, .5, .02)), r=.03)      # logement des cales
    for a in A_BOULONS: x, y = polaire(1.99, a); f = moins(f, cylindre((x, y, -1.045), (x, y, .3), .30, .02), r=.03)
    f = moins(f, cylindre((0, 0, -2.2), (0, 0, 0), .835, .01), r=.02); f = moins(f, m(cylindre(P + .02 * A, P + .4 * A, .43, .01)), r=.02)
    return f, []


def p_corps(): return forge(champ_corps, (-4.6, -4.3, -2.0), (4.6, 3.75, .25), "ROUEP_FREIN_CORPS", 3500, "frein_gris", FREIN)


