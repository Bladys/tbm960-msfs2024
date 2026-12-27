# -*- coding: utf-8 -*-
"""Phare de roulage et d'atterrissage a diodes du TBM 960 de 2024 (Whelen Aerospace Technologies, taille PAR-36, huit optiques), son collier, son support et ses fils.
Tout appartient a la partie fixe de la jambe (JAMBE).

Trois reperes locaux, tous donnes en matrices vers T (repere de la jambe) :
  MC  repere C du phare : origine au centre de la levre avant du collier, x vers la gauche de l'avion, y vers le haut, z = axe du phare, vers l'avant
  ML  le meme, tourne de ROULIS autour de l'axe : la platine des optiques n'est pas montee tout a fait droite dans son collier
  MS  repere du support : X, Y de la jambe dans le plan de la face avant (Z = FACE), profondeur suivant z, dessus du bras parallele a l'axe du phare
La face visible (optiques, textes, vis, joint, levre, pattes, bras, ecrous) est relevee sur la photo de face du TBM 960 de 2024 [P]. L'arriere du phare, la profondeur du
boitier et le trajet des fils ne sont visibles sur aucune photo : [E]."""
import math
import numpy as np
from geo import *
from formes import *
import cotes_train as K

# ------------------------------------------------------------------ pose lue sur la photo de face, exprimee par rapport a celle de K
DECAL = (-.030, .084, 0.0)                         # [P] centre du collier dans le plan de la glace de K : un peu a droite et plus haut
PENTE = (.113, .015)                               # [P] pentes de l'axe par rapport a la normale de K : 6,4 deg de lacet vers la droite de l'avion, 0,9 deg vers le bas
ROULIS = -2.04                                     # [P] rotation de la platine des optiques dans le collier
OEIL = (2.822, -9.353, 29.033)                     # appareil photo de la vue de face, dans ML : ce qui est lu dans le plan z = 0 est ramene a sa vraie profondeur par vise()
_c, _s = math.cos(math.radians(K.PHARE_INCL)), math.sin(math.radians(K.PHARE_INCL)); _GK = np.stack([[1, 0, 0], [0, _c, _s], [0, -_s, _c]], 1)


def _base(a, b):
    n = norme((-a, -b, 1.0)); x = norme(np.array([1.0, 0, 0]) - n[0] * n); return np.stack([x, np.cross(n, x), n], 1)


MC = np.eye(4); MC[:3, :3] = _GK @ _base(*PENTE); MC[:3, 3] = np.array(K.PHARE_T) + _GK @ np.array(DECAL)
ML = MC @ rot("Z", ROULIS)
AXE = MC[:3, 2]                                    # axe reel du phare dans T
FAISCEAU = dict(o=K.PHARE_T, d=(0, -.218, .976))   # demande par la fiche, pour placer la lumiere (T) ; axe lu sur la photo : AXE
R_GLACE, R_COLLIER = 1.935, K.PHARE_R[1]           # [P] la partie vitree fait 1,94 de rayon ; les 2,17 de K comprennent le joint noir
R_LEVRE = 2.245                                    # [P] bord interieur de la levre blanche du collier


def vise(x, y, z):
    """Point lu dans le plan z = 0 de ML -> position a la profondeur z qui se projette au meme endroit de la photo."""
    k = z / OEIL[2]; return x + (OEIL[0] - x) * k, y + (OEIL[1] - y) * k


# ------------------------------------------------------------------ outils propres au module
def secteur(profil, a0, a1, n, fin):
    """Profil ferme [(z, R)] tourne de a0 a a1 degres autour de Z, bouts pleins."""
    k = len(profil); P = np.array(profil, float); per = np.r_[0, np.cumsum(np.hypot(*(np.roll(P, -1, 0) - P).T))]; Rm = P[:, 1].max(); V, F, UV = [], [], []; pas = math.radians(a1 - a0) / n * Rm; bande = max(1, int(9.0 / pas))
    for j in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * j / n); V += [(r * math.cos(t), r * math.sin(t), z) for z, r in profil]
    for j in range(n):
        u = (j % bande) * pas + 60.0 * (j // bande)
        for i in range(k):
            h = (i + 1) % k; F.append((j * k + i, j * k + h, (j + 1) * k + h, (j + 1) * k + i)); UV.append([(u, per[i]), (u, per[i + 1]), (u + pas, per[i + 1]), (u + pas, per[i])])
    p = Piece().ajoute(V, F, UV, fin)
    for j, d in ((0, 3000), (n, 3010)):
        t = math.radians(a0 + (a1 - a0) * j / n); p.ajoute([(r * math.cos(t), r * math.sin(t), z) for z, r in profil], [tuple(range(k))], [[(d + z, r) for z, r in profil]], fin)
    return p


def tole(P, ep, z0, z1, fin, ch=.012):
    """Tole pliee : ligne moyenne P dans le plan XY, epaisseur ep, largeur de z0 a z1 (nombres, ou un par point) ; aretes cassees."""
    P = np.asarray(P, float); m = len(P); z0, z1 = np.broadcast_to(np.asarray(z0, float), m), np.broadcast_to(np.asarray(z1, float), m); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1)
    N = np.vstack([n[:1], n[1:] + n[:-1], n[-1:]]); N /= np.linalg.norm(N, axis=1)[:, None]; N[1:-1] /= np.maximum((N[1:-1] * n[1:]).sum(1), .6)[:, None]; e = ep / 2; c = min(ch, ep * .3); L = longueur(P); V, F, UV = [], [], []
    for i in range(m):
        V += [(*(P[i] + N[i] * x), z) for x, z in ((-e, z0[i] + c), (-e + c, z0[i]), (e - c, z0[i]), (e, z0[i] + c), (e, z1[i] - c), (e - c, z1[i]), (-e + c, z1[i]), (-e, z1[i] - c))]
    l = float((z1 - z0).max()); s = np.cumsum([0, c * 1.4, ep - 2 * c, c * 1.4, l - 2 * c, c * 1.4, ep - 2 * c, c * 1.4, l - 2 * c])
    for i in range(m - 1):
        for j in range(8):
            h = (j + 1) % 8; F.append((i * 8 + j, i * 8 + h, (i + 1) * 8 + h, (i + 1) * 8 + j)); UV.append([(s[j], L[i]), (s[j + 1], L[i]), (s[j + 1], L[i + 1]), (s[j], L[i + 1])])
    for i in (0, m - 1):
        F.append(tuple(i * 8 + j for j in range(8))); UV.append([(50 + 10 * (i > 0) + s[j] % l, j * .01) for j in range(8)])
    return Piece().ajoute(V, F, UV, fin)


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def le_long(p, d, x=None):
    """Matrice locale : Z suivant d, origine p (tout dans le meme repere)."""
    return repere(p, d, x)


# ------------------------------------------------------------------ la face : platine, optiques, diodes, textes
Z_FOND = -.045                                     # platine des optiques, derriere la levre du collier
PAS_X, PAS_Y, CX, CY = .9396, .8175, -.005, .023  # [P] reseau hexagonal serre : pas de 0,94 in, lu sur les huit diodes (ecart quadratique 0,5 pixel)
OPTIQUES = [(CX + PAS_X * i, CY + PAS_Y * j) for i, j in ((-1, 1), (0, 1), (1, 1), (-1.5, 0), (1.5, 0), (-1, -1), (0, -1), (1, -1))]
LAMAGES = [(-.490, 1.406), (.472, 1.410), (-.473, -1.338), (.450, -1.350)]       # [P] centres des quatre puits de vis ; rayon 0,25
R_LAMAGE, Z_LAMAGE = .250, -.345                   # [P] profondeur 0,30 in, deduite du decalage apparent des vis au fond


def optique(k):
    """Une optique : hexagone pointe en haut, onze cannelures verticales bombees, sommets en ogive, dome central et diode. Projection de face pour les UV."""
    cx, cy = OPTIQUES[k]; w = PAS_X / 2 - .003; nc = 11; h = .0185; X = np.linspace(-w, w, 3 * nc + 1); fl = np.array([0 if j % 3 == 0 else h for j in range(3 * nc + 1)]); zr = -.068; V, F, UV = [], [], []; ou = cx + 10 * k + 5
    bas = np.interp(np.abs(X), [0, .438, w], [-.516, -.268, -.075]); haut = np.interp(np.abs(X), [0, w], [.531, .263]); cr = lambda y: -.012 * (1 - (y / .5) ** 2) - .0185
    for x, f, b, t in zip(X, fl, bas, haut):
        y1, y3 = b + .034, t - .042 - 2.2 * f; y2 = (y1 + y3) / 2
        V += [(x, b, zr), (x, y1, cr(y1) + f), (x, y2, cr(y2) + f), (x, y3, cr(y3) + f), (x, t, zr)]
    pl = lambda q: [(ou + V[i][0], cy + V[i][1]) for i in q]; m = len(X)
    for j in range(m - 1):
        for i in range(4):
            q = (5 * j + i, 5 * (j + 1) + i, 5 * (j + 1) + i + 1, 5 * j + i + 1); F.append(q); UV.append(pl(q))
    for j in (0, m - 1):
        q = tuple(5 * j + i for i in range(5)); F.append(q); UV.append([(200 + 3 * k + V[i][2] + (j > 0), V[i][1]) for i in q])
    q = [5 * j for j in range(m)] + [5 * j + 4 for j in reversed(range(m))]; F.append(tuple(q)); UV.append([(300 + 3 * k + V[i][0], V[i][1]) for i in q])
    p = Piece().ajoute(V, F, UV, "phare_optique")
    d = revolution([(-.050, .100), (-.012, .110), (.012, .104), (.023, .088), (.021, .070), (.008, .056), (-.014, .052), (-.014, 0), ], 16, "phare_optique", seuil=80, fins=["phare_optique"] * 6 + ["phare_fond"]) + revolution([(-.050, .100), (-.050, 0)], 16, "phare_fond")
    d.uv = [[(a + 400 + 3 * k, b) for a, b in u] for u in d.uv]
    e = bloc(rect(.074, .070, .008, pas=90), -.026, .006, .006, "phare_diode"); e.uv = [[(a + 700 + 3 * k, b) for a, b in u] for u in e.uv]
    return (p + d + e).T(tra(cx, cy, 0))


def platine():
    """Platine grise des optiques : un seul volume ferme, avec ses quatre puits de vis borgnes et le rebord qui porte la glace."""
    n = 64; f = "gris_boitier"; R0 = 1.893; ronds = [cercle(*vise(x, y, Z_FOND), R_LAMAGE, 22) for x, y in LAMAGES]; e = extrusion(cercle(0, 0, R0, n), 0, 1, ronds, f); m = n + 22 * 4; g = [i for i, a in enumerate(e.f) if all(x < m for x in a)]
    p = Piece(); v = e.v.copy(); v[:, 2] = Z_FOND; p.v = v; p.f = [e.f[i] for i in g]; p.uv = [e.uv[i] for i in g]; p.m = [f] * len(g); p = propre(p)
    p = p + revolution([(Z_FOND, R0), (.040, 1.905), (.044, 1.912), (.044, 1.924), (.036, 1.930), (-.372, 1.930), (-.372, 0)], n, f, fins=[f] * 5 + ["phare_corps"])
    for q in ronds:
        q = q[::-1]; k = len(q); V = [(x, y, Z_FOND) for x, y in q] + [(x, y, Z_LAMAGE) for x, y in q]; u = [2 * math.pi * R_LAMAGE * i / k for i in range(k + 1)]
        p.ajoute(V, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], [[(800 + u[i], 0), (800 + u[i + 1], 0), (800 + u[i + 1], .3), (800 + u[i], .3)] for i in range(k)], f); p.ajoute([(x, y, Z_LAMAGE) for x, y in q], [tuple(range(k))], [[(810 + x, y) for x, y in q]], f)
    return p


def vis_platine():
    """Les quatre vis au fond des puits : tete claire a rebord, empreinte creuse."""
    v = revolution([(-.02, .088), (.030, .094), (.040, .086), (.036, .052), (.012, .046), (.012, 0)], 14, "visserie", seuil=50, fins=["visserie"] * 4 + ["acier_nu"]) + revolution([(-.02, .088), (-.02, 0)], 14, "visserie")
    return somme([v.T(tra(*vise(x, y, Z_LAMAGE), Z_LAMAGE)) for x, y in ((-.455, 1.300), (.482, 1.294), (-.438, -1.447), (.485, -1.447))])


def lettres(contours, z0, z1, fin):
    return somme([extrusion(c[0], z0, z1, c[1:], fin) for c in contours])


# « WAT » : trois lettres larges accolees, relevees sommet par sommet [P]
WAT = [[[(-.700, .203), (-.500, -.176), (-.432, -.176), (-.347, .045), (-.215, -.176), (-.142, -.176), (.030, .203), (-.082, .203), (-.186, -.012), (-.283, .203), (-.397, .203), (-.474, -.010), (-.586, .203)]],
       [[(.047, .203), (.140, .203), (.304, -.176), (.205, -.176), (.166, -.082), (.050, -.082), (.010, -.176), (-.124, -.176)]],
       [[(.152, .203), (.600, .203), (.586, .127), (.420, .127), (.420, -.176), (.330, -.176), (.330, .127), (.184, .127)]]]
# « FLYWAT.COM » : caracteres batons traces dans une case de 0,125 in de haut, largeur en dernier ; angle = position sur l'arc, depuis le bas [P]
_H, _t = .125, .021
_O = lambda rx, ry, a0=0, a1=360, n=12: [(rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (a1 - a0 < 359))]
ALPHABET = {"F": ([[(0, 0), (_t, 0), (_t, .052), (.072, .052), (.072, .073), (_t, .073), (_t, _H - _t), (.085, _H - _t), (.085, _H), (0, _H)]], .085),
            "L": ([[(0, 0), (.080, 0), (.080, _t), (_t, _t), (_t, _H), (0, _H)]], .080),
            "Y": ([[(.0355, 0), (.0565, 0), (.0565, .052), (.092, _H), (.068, _H), (.046, .073), (.024, _H), (0, _H), (.0355, .052)]], .092),
            "W": ([[(.022, 0), (.045, 0), (.0625, .078), (.080, 0), (.103, 0), (.125, _H), (.103, _H), (.0905, .047), (.0735, .117), (.0515, .117), (.0345, .047), (.022, _H), (0, _H)]], .125),
            "A": ([[(0, 0), (.022, 0), (.0315, .030), (.0765, .030), (.086, 0), (.108, 0), (.065, _H), (.043, _H)], [(.038, .050), (.070, .050), (.054, .098)]], .108),
            "T": ([[(.0355, 0), (.0565, 0), (.0565, _H - _t), (.092, _H - _t), (.092, _H), (0, _H), (0, _H - _t), (.0355, _H - _t)]], .092),
            ".": ([[(0, 0), (.022, 0), (.022, .022), (0, .022)]], .022),
            "C": ([[(x + .049, y + _H / 2) for x, y in _O(.049, _H / 2, 48, 312, 9) + _O(.049 - _t, _H / 2 - _t, 312, 48, 9)]], .092),
            "O": ([[(x + .052, y + _H / 2) for x, y in _O(.052, _H / 2)], [(x + .052, y + _H / 2) for x, y in _O(.052 - _t, _H / 2 - _t)]], .104),
            "M": ([[(0, 0), (_t, 0), (_t, .084), (.053, .012), (.072, .012), (.104, .084), (.104, 0), (.125, 0), (.125, _H), (.098, _H), (.0625, .044), (.027, _H), (0, _H)]], .125)}
TEXTE = (("F", -17.36), ("L", -13.5), ("Y", -9.1), ("W", -4.64), ("A", 0.0), ("T", 3.97), (".", 6.9), ("C", 9.4), ("O", 13.8), ("M", 18.8))
R_TEXTE, C_TEXTE = 1.726, (-.029, .017)            # [P] ligne de base en arc, presque concentrique a la glace


def marquage():
    """Logo « WAT » en leger relief sur la platine, « FLYWAT.COM » imprime sous la glace."""
    Z = Z_FOND + .007; p = lettres([[[vise(x, y, Z) for x, y in c] for c in l] for l in WAT], Z_FOND - .023, Z, "anodise_gris")
    for l, a in TEXTE:
        C, w = ALPHABET[l]; t = math.radians(a); r, u = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); o = np.array(C_TEXTE) - R_TEXTE * u
        p = p + lettres([[[vise(*(o + (x - w / 2) * r + y * u), .036) for x, y in c] for c in C]], .034, .041, "mastic_noir")
    return p


def glace():
    """Glace mince : face avant plate jusqu'a R 1,80, puis bord abattu ; disque ferme de 0,06 in."""
    return revolution([(.055, 0), (.055, 1.922), (.062, 1.933), (.074, R_GLACE), (.086, 1.922), (.104, 1.860), (.115, 1.800), (.115, 0)], 72, "phare_glace", seuil=60)


def joint():
    """Double anneau de caoutchouc a nervures, entre la glace et la levre du collier."""
    return revolution([(-.330, 1.946), (-.040, 1.946), (-.016, 1.974), (-.018, 1.990), (-.038, 2.022), (-.082, 2.037), (-.048, 2.052), (-.051, 2.076), (-.090, 2.096), (-.047, 2.122), (-.062, 2.170), (-.102, 2.198), (-.098, 2.262), (-.057, 2.280), (-.057, 2.343), (-.330, 2.343)], 72, "caoutchouc_noir", ferme=True, seuil=60)


# ------------------------------------------------------------------ collier fendu et ses pattes
FENTE = (-.034, .163)                              # [P] milieu et demi-largeur de la fente du bas, dans MC
BANDE = .580                                       # [P] largeur visible de la bande du collier, d'apres son bord arriere
VIS_Y, VIS_Z = -2.650, -.230                       # [P] vis de serrage : hauteur ; profondeur au milieu des pattes
PATTES = ((-.2265, -2.842), (.1575, -2.826))       # [P] milieu de tole et bas de chaque patte


def collier_phare():
    R = R_COLLIER; e = .045; a = [math.degrees(math.atan2(s * FENTE[1] + FENTE[0], 2.36)) for s in (-1, 1)]
    p = secteur([(-e, R_LEVRE), (-.004, R_LEVRE + .006), (0, R_LEVRE + .018), (-.002, R - .058), (-.020, R - .016), (-.056, R), (-BANDE + .022, R), (-BANDE, R - .020), (-BANDE, R - .085), (-BANDE + e, R - .085), (-BANDE + e, R - e), (-e, R - e)], 270 + a[1], 630 + a[0], 72, "train_blanc")
    for s, (x, y) in zip((-1, 1), PATTES):
        z0, z1 = VIS_Z - .175, VIS_Z + .175; yb = -math.sqrt((R - .024) ** 2 - x * x); p = p + tole([(x, yb), (x, -2.52), (x, y + .075), (x, y + .025), (x, y)], e, [z0, z0, z0, z0 + .022, z0 + .070], [z1, z1, z1, z1 - .022, z1 - .070], "train_blanc", .010)
        xo = x + s * e / 2; r = .062; q = [(xo - s * .004, -2.375), (xo - s * .004, -2.375 - .012 - r)] + [(xo + s * r * (1 - math.cos(t)), -2.381 - r * (1 - math.sin(t))) for t in np.radians((0, 30, 60, 90))]; q[-1] = (q[-1][0], -math.sqrt((R - .002) ** 2 - q[-1][0] ** 2)); q.append((q[-1][0], -math.sqrt((R - .03) ** 2 - q[-1][0] ** 2)))
        p = p + bloc(q, z0 + .012, z1 - .012, .004, "train_blanc", bas=.004)
    return p


# ------------------------------------------------------------------ berceau : anneau arriere, selle et deux equerres posees sur le bras
Y_BRAS, EP_BRAS, FACE = -2.561, .262, 2.92         # [P] dessus du bras dans MC, epaisseur du bras ; [P] face avant du support : Z de la jambe, au ras de la nervure
EP_TOLE = .070
Z_G, Z_D = (-1.680, -1.040), (-1.835, -1.170)      # [P] largeur des deux equerres, le long de l'axe du phare
PIED = Y_BRAS + .011 + EP_TOLE / 2                 # ligne moyenne des pieds


def berceau():
    f = "train_blanc"; p = revolution([(-.640, 2.268), (-.655, 2.290), (-.640, 2.325), (-.370, 2.325), (-.360, 2.315), (-.360, 2.268)], 48, f, ferme=True, seuil=60)      # anneau, vu dans la fente du collier [P]
    p = p + secteur([(-.600, 2.300), (-.648, 2.300), (-.690, 2.200), (-.780, 2.075), (-1.690, 2.040), (-1.690, 1.985), (-.760, 2.020), (-.660, 2.130), (-.600, 2.240)], 236, 304, 12, f)      # selle [E]
    g = [(-.692, -1.925)] + arc(-.902, PIED + .210, .210, 0, -90, 5) + [(-1.255, PIED), (-1.300, PIED)]; d = [(.588, -1.935)] + arc(.403, PIED + .185, .185, 0, -90, 5) + [(-.560, PIED)]; n = len(g)
    p = p + tole(g, EP_TOLE, [Z_G[0]] * (n - 1) + [Z_G[0] + .05], [Z_G[1]] * (n - 1) + [Z_G[1] - .03], f) + tole(d, EP_TOLE, *Z_D, f)
    y = PIED + EP_TOLE / 2 + .010; p = p + bloc(rect(.857, .600, .05, .0185, 1.515, pas=45), 0, .066, .010, f, bas=.010).T(repere((0, y, 0), (0, 1, 0), (1, 0, 0)))          # plaquette serree sous la tete du boulon [P]
    return p


# ------------------------------------------------------------------ support : equerre taillee dans une plaque, face avant au ras de la nervure
N_ = K.NERVURE_PHARE; PENTE_S = float(MC[2, 1] / MC[1, 1]); PROF = .80              # pente du bras et profondeur du support, suivant Z [P]
MS = np.eye(4); MS[1, 2] = -PENTE_S; MS[2, 3] = FACE
X_P = (N_["x"][1] + .012, .457)                    # plaque verticale : contre le flanc gauche de la nervure ; face interieure lue a X 0,44
Y_ARETE = float((MC @ np.array([0, Y_BRAS, 0, 1]))[1]) + (float((MC @ np.array([0, Y_BRAS, 0, 1]))[2]) - FACE) * PENTE_S         # dessus du bras au droit de la face avant
BOULON_Z = -1.530                                  # [P] boulon vertical, dans MC : au milieu du bras, sur l'axe du phare


def support():
    yb = min(16.271, N_["trous_y"][1] - PENTE_S * (FACE - N_["trous_z"]) - .225); yt = max(18.40, N_["trous_y"][0] - PENTE_S * (FACE - N_["trous_z"]) + .26); a, b = X_P; h = Y_ARETE; e = EP_BRAS / .9725; x = 2.311
    c = adouci([(a, yb), (b, yb), (b, h - e), (x, h - e), (x, h), (b, h), (b, yt), (a, yt)], [.05, .05, .075, .05, .05, .075, .12, .05], 30)
    p = bloc(c, -PROF, 0, .018, "train_blanc", bas=.018).T(MS)
    g = [(1.829, 16.846), (1.920, 16.846), (1.912, 16.905), (1.893, 16.955), (1.874, 16.985), (1.856, 16.952), (1.836, 16.900)]                                             # coulure de peinture rouge au-dessus de l'ecrou [P]
    return p + extrusion(g, FACE - .025, FACE + .009, fin="rouge_vif")


# ------------------------------------------------------------------ boulonnerie
def filets(z0, z1, r, pas, fin, n=8, creux=.018):
    """Tige filetee simplifiee : un anneau en V par filet."""
    k = max(2, round((z1 - z0) / pas)); q = [(z0, 0)]; d = (z1 - z0) / k
    for i in range(k):
        q += [(z0 + d * i, r - creux), (z0 + d * (i + .5), r)]
    return revolution(q + [(z1, r - creux), (z1, 0)], n, fin, seuil=20)


def boulons():
    jaune, sombre, gris = "cadmium_jaune", "acier_phosphate", "visserie"; p = Piece()
    # deux boulons transversaux M5 : tete et rondelles a gauche, grande rondelle, ecrou noirci et bout filete a droite, touches de peinture rouge
    for y in N_["trous_y"]:
        g = le_long((X_P[1], y, N_["trous_z"]), (1, 0, 0), (0, 0, 1)); p = p + (tube(.010, .031, .09, .195, 18, jaune, .006) + tube(.037, .058, .09, .195, 18, jaune, .006) + six_pans(.315, .132, fin=jaune, z0=.057) + tige(N_["x"][0] - X_P[1] - .21, .07, .095, 10, sombre)).T(g)
        d = le_long((N_["x"][0], y, N_["trous_z"]), (-1, 0, 0), (0, 0, 1)); q = revolution([(.010, .10), (.010, .285), (.020, .300), (.042, .300), (.052, .285), (.052, .10)], 24, jaune, ferme=True, seuil=20)
        q = q + revolution([(.045, 0), (.045, .170), (.066, .170), (.076, .150), (.076, 0)], 12, sombre, seuil=30) + six_pans(.276, .105, fin=sombre, z0=.070) + revolution([(.165, 0), (.165, .128), (.205, .128), (.222, .112), (.222, 0)], 12, sombre, seuil=30) + filets(.215, .345, .098, .044, sombre)
        q = q + secteur([(.040, .150), (.058, .150), (.060, .200), (.056, .268), (.040, .268)], -20, 38, 3, "rouge_vif") + secteur([(.168, .110), (.168, .133), (.207, .133), (.226, .112), (.226, .100)], -50, 70, 4, "rouge_vif") + secteur([(.236, .080), (.236, .101), (.330, .101), (.330, .080)], -60, 80, 4, "rouge_vif")
        p = p + q.T(d)
    # vis de serrage du collier : tete bombee cruciforme a gauche de l'avion, ecrou carre peint, rondelle a dents, filets apparents
    V = le_long((0, VIS_Y, VIS_Z), (-1, 0, 0), (0, 0, 1)); xg, xd = PATTES[0][0] - .0225, PATTES[1][0] + .0225
    p = p + (tige(-xd - .02, .50, .056, 8, jaune) + filets(-xd + .040, -xg - .040, .069, .047, jaune, 7, .014) + filets(.368, .553, .069, .047, jaune, 7, .014)).T(MC @ V)
    t = revolution([(.004, 0), (.004, .134), (.040, .134), (.078, .108), (.100, .062), (.106, 0)], 16, gris, seuil=60) + boite((-.060, .060), (-.013, .013), (.070, .1075), fin=sombre) + boite((-.013, .013), (-.060, .060), (.070, .1078), fin=sombre)
    p = p + t.T(MC @ le_long((xd, VIS_Y, VIS_Z), (1, 0, 0), (0, 0, 1)))
    dents = [polaire(.158 if i % 2 else .132, 360 * i / 28) for i in range(28)]; p = p + extrusion(dents, .004, .020, [cercle(0, 0, .075, 8)], jaune).T(MC @ le_long((xg, VIS_Y, VIS_Z), (-1, 0, 0), (0, 0, 1)))
    p = p + bloc(rect(.300, .285, .02, pas=90), .024, .131, .014, "train_blanc", bas=.014).T(MC @ le_long((xg, VIS_Y + .012, VIS_Z), (-1, 0, 0), (0, 0, 1)) @ rot("Z", 4))
    # boulon vertical : tete plate sur la plaquette, ecrou frein sous le bras, trait de peinture rouge
    y1 = Y_BRAS - EP_BRAS; B = MC @ le_long((0, y1, BOULON_Z), (0, -1, 0), (0, 0, 1)); y2 = PIED + EP_TOLE / 2 + .010 + .066
    p = p + revolution([(0, 0), (0, .17), (.012, .20), (.060, .20), (.076, .17), (.076, 0)], 14, gris, seuil=30).T(MC @ le_long((0, y2 - .008, BOULON_Z), (0, 1, 0), (0, 0, 1))) + tige(-.40, .02, .125, 12, gris).T(B)
    q = six_pans(.4375, .232, fin=gris, z0=.010, deux_faces=True).T(rot("Z", 30)) + revolution([(.225, 0), (.225, .205), (.262, .205), (.300, .186), (.318, .160), (.318, .128), (.285, .122), (.285, 0)], 18, gris, seuil=40, fins=[gris] * 5 + ["teflon"] * 2) + tige(.24, .345, .118, 12, sombre)
    q = q + extrusion([(.004, .022), (.098, .020), (.092, .228), (.020, .226)], .205, .2235, fin="rouge_vif").T(repere((0, 0, 0), (1, 0, 0), (0, 1, 0)))
    p = p + q.T(B)
    # vis du pied gauche : tete plate peinte sur le pied, bout rive sous le bras
    x, z = -1.075, -1.410; p = p + revolution([(0, 0), (0, .125), (.020, .118), (.040, .075), (.046, 0)], 14, "train_blanc", seuil=60).T(MC @ le_long((x, PIED + EP_TOLE / 2 - .004, z), (0, 1, 0), (0, 0, 1)))
    p = p + revolution([(-.02, 0), (-.02, .125), (.052, .125), (.074, .106), (.074, .050), (.040, .044), (.040, 0)], 14, "train_blanc", seuil=40).T(MC @ le_long((x, y1, z), (0, -1, 0), (0, 0, 1)))
    return p


# ------------------------------------------------------------------ boitier : arriere jamais photographie [E]
PROFIL = [(-.930, 1.900), (-1.300, 1.850), (-1.500, 1.690), (-1.670, 1.440), (-1.800, 1.080), (-1.880, .620), (-1.905, 0)]       # enveloppe des ailettes : passe la nervure, le support et l'oreille gauche


def corps():
    f = "phare_corps"; p = revolution([(-.385, 0), (-.385, 2.240), (-.400, 2.255), (-.500, 2.255), (-.520, 2.235), (-.530, 1.960), (-.560, 1.925), (-.950, 1.920), (-.985, 1.880), (-1.120, 1.720), (-1.290, 1.380), (-1.400, .900), (-1.440, .400), (-1.440, 0)], 48, f, seuil=30)
    for i in range(-6, 7):
        x = .270 * i; q = [(z, math.sqrt(r * r - x * x)) for z, r in PROFIL if r > abs(x) + .02]; zf = float(np.interp(-abs(x), [-r for z, r in PROFIL], [z for z, r in PROFIL])); c = [(-.900, q[0][1])] + q + [(zf, 0.0)]; c = c + [(z, -y) for z, y in reversed(c[:-1])]
        p = p + extrusion([(y, z) for z, y in c], -.034, .034, fin=f).T(repere((x, 0, 0), (1, 0, 0), (0, 1, 0)))
    p = p + revolution([(-1.40, 0), (-1.40, .42), (-1.985, .42), (-2.010, .395), (-2.010, 0)], 20, f, seuil=30)                                                                       # bossage du passage de cable
    p = p + (six_pans(.62, .150, fin="gris_boitier", z0=.0) + revolution([(.140, 0), (.140, .285), (.190, .285), (.330, .250), (.390, .185), (.390, .125), (.370, 0)], 16, "gaine_noire", seuil=40)).T(repere((0, 0, -2.004), (0, 0, -1), (1, 0, 0)))
    return p.T(rot("Z", ROULIS))


# ------------------------------------------------------------------ fils : du presse-etoupe a la jambe, puis le long du fut [E]
def fils():
    inv = lambda q: np.array(q, float); s = (MC @ np.array([0, 0, -2.36, 1]))[:3]; r0 = K.R_CORPS + .085; p = Piece()
    def fut(t, y, r=r0): return inv((r * math.cos(math.radians(t)), y, -r * math.sin(math.radians(t))))
    base = [s, s - .22 * AXE, inv((2.33, 19.93, 1.72)), inv((2.52, 19.45, 1.25)), inv((2.52, 18.85, .86)), inv((2.33, 18.48, .36)), inv((2.10, 18.66, -.10)), fut(17, 19.40, r0 + .11), fut(30, 20.15), fut(36, 21.10), fut(38, 22.00), fut(38, 23.10), fut(38, 23.65, r0 + .06), fut(38, 24.10, r0 + .13), fut(38, 24.60, r0 + .04), fut(38, 25.05, r0 - .30)]
    for s_ in (-1, 1):
        Q = []
        for i, q in enumerate(base):
            o = MC[:3, 0] * .062 if i < 2 else (inv((.045, 0, .045)) if i in (2, 3, 4) else np.array([-math.sin(math.radians(38 if i > 8 else 20)), 0, -math.cos(math.radians(38 if i > 8 else 20))]) * .062); Q.append(q + s_ * o)
        p = p + balaye(allege(souple(Q, .22), 9.0, 1.2), .054, 7, "cable_blanc")
    for t, y in ((33.5, 20.65), (38, 22.55)):                                                                                                                                # embases collees et colliers de frettage
        o = fut(t, y, K.R_CORPS); n = inv((math.cos(math.radians(t)), 0, -math.sin(math.radians(t)))); M = repere(o, n, (0, 1, 0)); p = p + bloc(rect(.46, .52, .05, pas=45), -.03, .034, .012, "teflon").T(M)
        p = p + tole([(-.150, .010), (-.146, .100), (-.085, .152), (.085, .152), (.146, .100), (.150, .010)], .030, -.050, .050, "gaine_noire", .006).T(M @ repere((0, 0, 0), (1, 0, 0), (0, 1, 0)))
    return p


# ------------------------------------------------------------------ liste
def pieces():
    C, L, T = K.T2H @ MC, K.T2H @ ML, K.T2H; n = np.array(K.dt(*AXE)); av = lambda d, *q: tuple(float(v) for v in d * n + np.array(q if q else (0, 0, 0)))
    face = somme([platine(), vis_platine()] + [optique(k) for k in range(8)])
    return [
        dict(p=corps().T(C), nom="PHARE_CORPS", os_="JAMBE", libelle="Boîtier du phare : aluminium anodisé noir, ailettes arrière qui refroidissent les diodes", ref="[E] arrière et profondeur jamais vus en photo ; diamètre et position [P]", eclate=av(1.5), densite=.8),
        dict(p=face.T(L), nom="PHARE_OPTIQUES", os_="JAMBE", libelle="Huit optiques à diodes en trois rangées, qui étalent la lumière pour le roulage et l'atterrissage", ref="[P] photo de face d'un TBM 960 de 2024", eclate=av(6.5), densite=1.4),
        dict(p=marquage().T(L), nom="PHARE_MARQUAGE", os_="JAMBE", libelle="Marque du fabricant du phare, Whelen Aerospace Technologies", ref="[P]", eclate=av(8.0), densite=1.4, niv=1),
        dict(p=glace().T(L), nom="PHARE_GLACE", os_="JAMBE", libelle="Glace qui protège les optiques du phare", ref="[P] contour ; [E] épaisseur", eclate=av(10.5)),
        dict(p=joint().T(C), nom="PHARE_JOINT", os_="JAMBE", libelle="Joint de caoutchouc nervuré qui serre le phare dans son collier et amortit les vibrations", ref="[P]", eclate=av(13.0)),
        dict(p=collier_phare().T(C), nom="PHARE_COLLIER", os_="JAMBE", libelle="Collier fendu qui maintient le phare dans son berceau, serré en bas par une vis", ref="[P]", eclate=av(16.5), densite=1.2),
        dict(p=berceau().T(C), nom="PHARE_BERCEAU", os_="JAMBE", libelle="Berceau du phare : anneau arrière et deux pattes pliées, posées sur le bras du support", ref="[P] pattes, plaquette et anneau ; [E] selle cachée derrière le collier", eclate=av(0.0, 1.5, -.6, 0)),
        dict(p=support().T(T), nom="PHARE_SUPPORT", os_="JAMBE", libelle="Équerre boulonnée sur la nervure de la jambe : elle porte le phare", ref="[P]", eclate=(2.5, -4.0, 0.0), densite=1.1),
        dict(p=boulons_places(), nom="PHARE_BOULONS", os_="JAMBE", libelle="Boulons du support, vis du collier et écrou frein repéré à la peinture rouge", ref="[P]", eclate=(4.5, -6.5, 1.0), densite=1.3, niv=1),
        dict(p=fils().T(T), nom="PHARE_FILS", os_="JAMBE", libelle="Fils d'alimentation du phare, attachés le long de la jambe", ref="[E] trajet non visible sur les photos", eclate=(5.0, 0.0, -2.5), niv=1),
    ]


def boulons_places():
    return boulons().T(K.T2H)


DECORS = []                                        # les deux textes sont en vraie matiere (PHARE_MARQUAGE) : une etiquette opaque aurait masque les puits de vis sous « FLYWAT.COM »
