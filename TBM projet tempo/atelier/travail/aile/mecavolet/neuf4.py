def croix(r, h=0.0, prof=2.6, fin="vis_peinte", ang=0.0, n=12, pf=1.5, fond="fond_vis"):
    """vis cruciforme fermee, tete a z = h, fond de l'empreinte a h - pf ; h > .5 : tete a peine bombee posee sur la peinture (le fond de l'empreinte reste au-dessus de la surface), sinon fraisee"""
    l, w = r * .58, r * .17; v = w * 1.12; X = [(l, -w), (l, w), (v, v), (w, l), (-w, l), (-v, v), (-l, w), (-l, -w), (-v, -v), (-w, -l), (w, -l), (v, -v)]; C = rond(0, 0, r, n); p = Piece(); g8 = [(a * .8, b * .8) for a, b in X]
    p = p + _face([C, X[::-1]], h, 1, fin) + _face([g8], h - pf, 1, fond) + _lac(g8, h - pf, X, h, -1, fond); q = 1.07 if h > .5 else .62; D = [(a * q, b * q) for a, b in C]
    return (p + _lac(D, h - prof, C, h, 1, fin) + _face([D], h - prof, -1, fin)).T(rot("Z", ang))


def _normales(P):
    """normales de la coque, vers l'exterieur (vers le bas a la quille)"""
    n, m = P.shape[:2]; N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); return N * (1 if N[n // 2, m // 2, 1] < 0 else -1)


def _decors():
    """JACKING POINT sur la face vers le bout d'aile du carenage central fixe ; plaquettes des paliers, des verins, references des bielles"""
    L = []; w = lambda M, *p: tuple(float(v) for v in (M @ np.array([*(np.array(p) * K), 1.0]))[:3]); d = lambda M, *v: np.array(norme_(M[:3, :3] @ np.array(v, float)))

    def pose(nom, sur, M, o, n, u, l, h, libelle, ref, **k):
        """o, n, u : point (mm), normale et haut du texte dans le repere M"""
        nn, uu = d(M, *n), d(M, *u); uu = uu - (uu @ nn) * nn; L.append(dict(nom=nom, sur="MVOLET_" + sur, o=w(M, *o), n=tuple(map(float, nn)), x=tuple(map(float, norme_(np.cross(uu, nn)))), l=l * K, h=h * K, libelle=libelle, ref=ref, **k))
    P = coque("C", "fixe"); X_, Y_ = _surface(P, _normales(P), -186.0, 29.0, 1); pose("mv_jacking_point", "CARENAGE_FIXE_C", MR["C"], X_, Y_, (0, 1, 0), 60, 52, "Autocollant JACKING POINT sur le carénage central", "[C] N101NX, redessiné", rug=.35)
    q = -38 * RAD; e = np.array([math.cos(q), math.sin(q), 0])
    for j in range(3): pose("mv_palier_%d" % (j + 1), "PALIER_%d" % (j + 1), _axe(j), 20 * e + [0, 0, -3.2], e, (0, 0, 1), 32, 19, "Plaquette PALIER AVIAC, cases vides", "[C] pièce Z00.N7680235591, redessinée", image="mv_palier_aviac", rug=.34, met=.4)
    for k, nom, l, x in (("E", "externe", 52.0, 90.5), ("I", "interne", 37.0, 83.0)): r = V.VERIN[k]["r_tube"]; a = math.sqrt(.5); pose("mv_verin_" + nom, "VERIN_" + k, MV[k], (x, -a * r, ZV + a * r), (0, -a, a), (0, a, a), l, 7.5, "Réglette Date / Amendt / Cle du vérin, cases vides", "[C] pièce 2-5297, redessinée", rug=.4)
    for i in range(1, 5):
        a, b = map(np.array, G.BIELLES[i]); M = FO.repere(tuple(a), tuple(b - a), (0, 1, 0)); n = np.array([-.62, -.785, 0]); pose("mv_bielle_%d" % i, "BIELLE_%d" % i, M, G.R_BIELLE * 25.4 * n + [0, 0, B_DEB[i] + 130.0], n, (1, 0, 0), 44, 9, "Référence de la bielle " + ("5687-969", "5687-958", "5687-857", "5687-1209")[i - 1], "[O] références officielles", rug=.4)
    return L


DECORS = _decors()
