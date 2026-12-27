#   Dehors : filet clair, tranche grise sous la glace, second filet clair (FILET_H, TRANCHE_H, LEVRE_H) [M] N330KT, N961PG ; au-dela, un bord noir : du dehors on ne voit que lui. Dedans : quatre gradins clairs a travers la vitre teintee,
#   la vitre bordee d'un filet noir et d'un jonc, la commande de teinte en relief, puis une embrasure lisse et claire qui remonte a la garniture [M] EB237652 (F-HAHF), N960MR, [P] Daher
GRADINS = [(-.228, -.510), (-.330, -.640), (-.165, -.700), (-.125, -.865), (.010, -.905), (.17, -1.06)]      # bord noir vu du dehors, puis marche blanche, contremarche grise, marche blanche et bourrelet gris arrondi, de la glace exterieure au dos de la vitre teintee [P] N960MR 08, Daher 18, guide 22 et 23
D_TEINTE = -1.15                                  # face de la vitre teintee, cote cabine : 37 mm derriere la garniture [M] pied des commandes de R2, R3 et R4 retrouve a d -.9 a -1.45 sur trois photos calees de N960MR (ecart des rayons : 1 mm)
D_PAVE = D_TEINTE - .10                           # face de la commande de teinte, en relief devant la vitre : 25 mm plus pres du verre que dans la 0.7.0
#   L'embrasure est de niveau, pas suivant la normale a la peau : a cette profondeur la vitre teintee est .4 in plus haut et .2 in plus en arriere (.4 dans la porte) que la glace exterieure projetee suivant la normale ; son bord retombe a 5 mm pres sur F-HAHF 652 et sur N960MR (quatre photos calees)
MONTE, RECUL = .40, {"": -.20, "F3": -.40}
#   Bord de l'embrasure sur la garniture, au-dela du bord de la vitre teintee : haut, bas, avant, arriere [M] N960MR, F-HAHF, a +-.2 in. En haut une arete vive et de niveau, qui file un peu au-dela des coins ; ailleurs un conge large
OUV_GARNI = {"": (1.35, 1.20, 1.10, 1.20), "F2": (1.35, 1.20, 1.10, 1.05), "R4": (1.35, 1.20, 1.10, 1.00)}; R_OUV = (1.8, 3.4)      # rayons des coins hauts et bas
CONGE = ([(0, 0), (.20, .42), (.55, .83), (1, 1)], [(0, 0), (.45, .465), (.925, .95), (1, 1)])      # sections (part de la largeur, part de la profondeur) : conge doux ; soffite du haut, plat puis arrondi serre de 3 mm
E_CONGE, D_CONGE = .10, D_TEINTE - .10            # depart du conge, sous le jonc
JONC_H = [(-.090, -.004), (-.006, -.042), (.050, -.136), (.124, -.108)]              # (ecart au bord de la vitre, saillie) : filet noir de 2 mm pose sur la vitre, puis jonc metallique de 3 mm


def tour_hublot(nom):
    """(carte, contour) du bord exterieur d'un hublot : les points du contour commun (corde a moins de .005 in), les memes que ceux du trou de la peau"""
    k, c = F.contour(nom); return k, T.serre(T.propre(T.direct(c)), 3.8, 5.0)


_BORDS = {}


def _bords(nom):
    """(carte, bord de la vitre teintee, bord de l'embrasure sur la garniture, decalage de niveau, bord de la vitre en points serres) : un point de l'un pour un point de l'autre"""
    if nom in _BORDS: return _BORDS[nom]
    k, c = F.contour(nom); m = c.mean(0); y = k.point(np.array([m, m + [.5, 0]]), D_TEINTE)[:, 1]; v = np.array([.5 * MONTE / (y[1] - y[0]), RECUL.get(nom, RECUL[""])]); D = T.direct(courbe(T.direct(c), .12)); n = len(D); e0, e1 = D - np.roll(D, 1, 0), np.roll(D, -1, 0) - D; an = np.arctan2(e0[:, 0] * e1[:, 1] - e0[:, 1] * e1[:, 0], (e0 * e1).sum(1)); l = .5 * (np.linalg.norm(e0, axis=1) + np.linalg.norm(e1, axis=1))
    f = np.ones(7) / 7; kap = np.convolve(np.r_[an[-3:], an, an[:3]], f, "valid") / np.convolve(np.r_[l[-3:], l, l[:3]], f, "valid"); co = kap > .15; i0 = int(np.nonzero(co & ~np.roll(co, 1))[0][0]); D, co, an, l = (np.roll(x, -i0, 0) for x in (D, co, an, l)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]      # commence au debut d'un coin
    b = np.r_[0, np.nonzero(co[1:] != co[:-1])[0] + 1, n]; W = T._dehors(D); s = F.cote(nom); h, ba, av, ar = OUV_GARNI.get(nom, OUV_GARNI[""]); Y = s * D[:, 0]; y0, y1, x0, x1 = Y.min() - ba, Y.max() + h, D[:, 1].min() - ar, D[:, 1].max() + av; R = np.empty_like(D); A = []      # Y vers le haut
    if len(b) != 9: raise ValueError("%s : %d coins" % (nom, (len(b) - 1) // 2))
    axe = lambda w: (np.sign(w[1]), 0.0) if abs(w[1]) > abs(w[0]) else (0.0, np.sign(s * w[0]))
    for q in range(4):                                                              # les coins, a meme direction de normale
        i, j = b[2 * q], b[2 * q + 1]; w = W[(i + j) // 2]; sy, sx = np.sign(s * w[0]), np.sign(w[1]); r = R_OUV[0 if sy > 0 else 1]; cx, cy = (x1 if sx > 0 else x0) - sx * r, (y1 if sy > 0 else y0) - sy * r; (u0, v0), (u1, v1) = axe(W[i]), axe(W[j - 1]); a0 = np.arctan2(v0, u0); d = (np.arctan2(v1, u1) - a0 + np.pi) % (2 * np.pi) - np.pi; t = np.cumsum(an[i:j]); g = a0 + d * (t - t[0]) / (t[-1] - t[0]); R[i:j] = np.stack([s * (cy + r * np.sin(g)), cx + r * np.cos(g)], 1); A.append((R[i].copy(), R[j - 1].copy()))
    for q in range(4):                                                              # les cotes : meme fraction de la longueur
        i, j = b[2 * q + 1], b[2 * q + 2]; p, z = A[q][1], A[(q + 1) % 4][0]; l0, l1 = L[i - 1], (L[j] if j < n else L[-1] + np.linalg.norm(D[0] - D[-1])); t = (L[i:j] - l0) / (l1 - l0); R[i:j] = p + t[:, None] * (z - p)
    C = leger(k, D, .013, 4.6, plan=.013); I = np.linalg.norm(C[:, None] - D[None], axis=2).argmin(1); _BORDS[nom] = (k, D[I] + v, R[I] + v, v, D + v); return _BORDS[nom]


def bord_interieur(nom):
    """(carte, contour) du bord de la vitre teintee, de niveau avec la glace exterieure"""
    return _bords(nom)[:2]


def trou_garniture(carte, nom, b=.03):
    """trou a percer dans une garniture autour d'un hublot, dans la carte de cette garniture : apres l'arrondi de bord b de la tole, sa face vue s'arrete point pour point sur le bord de l'embrasure (cadre_hublot). `cabine_parois` : b = 0 ; `porte_cabine` : trou de la liste `petits` de coussin, b = .045 ; garniture de l'issue : b = .04"""
    k, _, R = _bords(nom)[:3]; Q = T.direct(carte.de_theta(np.stack([T.tour(k.theta(R[:, 0], R[:, 1])), R[:, 1]], 1))); return T.decale(Q, -b) if b else Q
