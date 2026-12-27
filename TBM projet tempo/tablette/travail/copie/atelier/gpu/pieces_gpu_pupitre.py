# -*- coding: utf-8 -*-
"""Module « pupitre » du groupe de parc : façade noire, poche et face des commandes, commandes, poignées encastrées, sortie du câble, arceau et ses brides, face arrière (grille, verrou, prises, sectionneur).

Tout est dessiné en millimètres VRAIS (hauteurs déjà réduites par G.hauteur) dans des repères locaux vus de l'extérieur : x vers la droite de l'observateur, y vers le haut, z vers lui ; la conversion en pouces
se fait à la création des solides (K). Les panneaux noirs passent RT = 2,5 mm derrière la face de la tôle blanche.
Écarts voulus avec G, faute de place ou parce que les planches disent autre chose : pied de l'arceau (LAT_PIED), hauteur des brides (H_BRIDE), haut de la poche (PO_HAUT), haut de la grille arrière (GR), renfoncement des prises (NICHE).
À lire par les voisins : S_PIED, LAT_PIED, Y_PIED (pied de l'arceau, platine du châssis).
[M] mesuré sur les planches (cotes de G), [P] vu sur les planches, [E] estimé."""
import math
import numpy as np
from geo import *
from formes import repere, bloc, adouci, coude, norme
import tolerie as T
import cotes_gpu as G
import mouv_gpu_pupitre as MV
try:                                                                              # direction et rayon des deux brins : ceux du module « câble » quand il existe
    from mouv_gpu_cable import DIR_SORTIE as _D, R_BRIN as _R
    DIR_CABLE, R_CABLE = norme(_D), float(_R) * G.IN
except Exception:
    DIR_CABLE, R_CABLE = norme((0, -.72, .69)), 16.0

K, R, RT = 1 / G.IN, MV.R, MV.RETRAIT
NOIR, PLAST, SOMBRE, VIS = "gpu_chassis", "plastique_noir", "gpu_fond", "visserie"


# ================================================================== outils
def xy(C): return [(float(x) * K, float(y) * K) for x, y in C]


def rc(l, h, r=0.0, cx=0.0, cy=0.0, pas=22.5): return adouci([(cx - l / 2, cy - h / 2), (cx + l / 2, cy - h / 2), (cx + l / 2, cy + h / 2), (cx - l / 2, cy + h / 2)], r, pas)


def cadre(x0, x1, y0, y1, r=4.0, cotes=(), k=4):
    """rectangle à coins ronds, sens direct, toujours k + 1 points par coin ; cotes : hauteurs des points ajoutés sur les deux côtés ; r : un rayon ou quatre (bas gauche, bas droit, haut droit, haut gauche)"""
    r = list(r) if hasattr(r, "__len__") else [r] * 4; C = []
    for i, (cx, cy, sx, sy) in enumerate(((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1))):
        q = r[i]; C += [(cx + sx * q + q * math.cos(math.radians(180 + 90 * (i + j / k))), cy + sy * q + q * math.sin(math.radians(180 + 90 * (i + j / k)))) for j in range(k + 1)]
        C += [(x1, y) for y in cotes] if i == 1 else [(x0, y) for y in list(cotes)[::-1]] if i == 3 else []
    return np.array(C, float)


def rv(profil, n=32, fin=PLAST, **k): return revolution([(z * K, r * K) for z, r in profil], n, fin, **k)


def bl(C, z0, z1, c=1.0, fin=NOIR, bas=0.0, trous=(), fin_haut=None): return bloc(xy(C), z0 * K, z1 * K, c * K, fin, bas * K, [xy(t) for t in trous], fin_haut)


def bo(x, y, z, fin=NOIR): return boite([v * K for v in x], [v * K for v in y], [v * K for v in z], fin)


def dep(x=0.0, y=0.0, z=0.0): return tra(x * K, y * K, z * K)


def dans(M, C, z=0.0):
    """contour plan (x, y) à la hauteur z (nombre, ou une valeur par point) du repère M : points 3D en mm"""
    C = np.asarray(C, float); return (np.c_[C, np.broadcast_to(np.asarray(z, float), (len(C),))] * K @ M[:3, :3].T + M[:3, 3]) / K


def loft(L, fin=NOIR, bouts=True, boucle=False, fins=None, lg=26.0):
    """coque tendue sur une suite de contours fermés (k, 3), en mm, de même nombre de points. bouts : couvercles aux deux extrémités ; boucle : le dernier contour rejoint le premier ; fins : une finition par intervalle.
    UV en pouces, coupés en îlots de lg au plus."""
    L = [np.asarray(c, float) * K for c in L]; k, n = len(L[0]), len(L); F, UV, M = [], [], []; e = np.max([np.linalg.norm(np.roll(c, -1, 0) - c, axis=1) for c in L], axis=0); arc, blc = np.zeros(k), np.zeros(k, int); s = b = 0
    for i in range(k):
        if s + e[i] > lg and s > 0: s = 0; b += 1
        arc[i], blc[i] = s, b; s += e[i]
    h, dec = 0.0, 0
    for a in range(n if boucle else n - 1):
        q = (a + 1) % n; l = float(np.linalg.norm(L[q] - L[a], axis=1).mean())
        if h + l > lg and h > 0: h = 0.0; dec += 1
        for i in range(k):
            j = (i + 1) % k; x = 60.0 * blc[i] + 1000.0 * dec + arc[i]; F.append((a * k + i, a * k + j, q * k + j, q * k + i)); UV.append([(x, h), (x + e[i], h), (x + e[i], h + l), (x, h + l)]); M.append(fins[a] if fins else fin)
        h += l
    if bouts and not boucle:
        for a, g in ((0, -1), (n - 1, 1)):
            c = L[a] - L[a].mean(0); u = norme(c[0]); w = norme(np.cross(np.cross(c[0], c[k // 4]), u)); f = tuple(a * k + i for i in range(k))[::g]; F.append(f); UV.append([(-3000.0 * g + float(c[i - a * k] @ u), float(c[i - a * k] @ w)) for i in f]); M.append((fins[0] if a == 0 else fins[-1]) if fins else fin)
    return Piece().ajoute(np.concatenate(L), F, UV, M)


def vis(r=3.6, h=2.0, n=10, fin=VIS):
    """petite vis à tête bombée, six pans creux ; ouverte dessous (la base est noyée dans la tôle)"""
    return rv([(-.7, r), (.42 * h, r), (h, .52 * r), (.42 * h, .42 * r), (.42 * h, 0)], n, fin, fins=[fin] * 2 + ["fond_vis"] * 2, seuil=50)


def pose(p, M, P): return somme([p.T(M @ dep(*q)) for q in P])


class Pliage:
    """panneau plié en haut, posé RT mm derrière la tôle blanche : (u, v) en pouces, u vers la droite de l'observateur, v développé depuis le bas. profil : trois points (s, y) de la tôle blanche, de bas en haut"""
    def __init__(self, profil):
        Q = np.array([(-s, y) for s, y in profil], float) * K; t = np.diff(Q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); r = RT * K; self.t, self.q0, self.q1 = t, Q[0] - r * n[0], Q[1] - r * (n[0] + n[1]) / (1 + n[0] @ n[1])
        self.vc = float(np.linalg.norm(self.q1 - self.q0)); self.n = np.c_[np.zeros(2), n[:, 1], n[:, 0]]; self.m = (self.n[0] + self.n[1]) / (1 + self.n[0] @ self.n[1])

    def v(self, y):
        """hauteur vraie (mm) -> position développée (mm)"""
        y0, y1 = self.q0[1] / K, self.q1[1] / K; return y - y0 if y <= y1 else self.vc / K + (y - y1) / self.t[1, 1]

    def normale(self, P):
        """normale sortante ; sur le pli, vecteur d'onglet (les faces décalées restent planes et parallèles)"""
        v = np.asarray(P, float).reshape(-1, 2)[:, 1]; return np.where((np.abs(v - self.vc) < 1e-4)[:, None], self.m, np.where((v < self.vc)[:, None], self.n[0], self.n[1]))

    def point(self, P, d=0.0):
        P = np.asarray(P, float).reshape(-1, 2); u, v = P.T; X = np.where((v <= self.vc)[:, None], self.q0 + v[:, None] * self.t[0], self.q1 + (v - self.vc)[:, None] * self.t[1]); d = np.asarray(d, float); return np.stack([u, X[:, 1], X[:, 0]], 1) + (d[:, None] if d.ndim else d) * self.normale(P)

    def mm(self, C, d=0.0): return self.point(np.asarray(C, float) * K, np.asarray(d, float) * K) / K


AV = Pliage([(s, R(h)) for s, h in G.COQUE[:3]])
AR = T.CartePlane(MV.P(G.LONGUEUR - RT, 0, 0), (-1, 0, 0), (0, 1, 0))                # panneau arrière : u = -lat, v = hauteur vraie
PU = T.CartePlane(MV.pupitre(0, G.PUPITRE_BAS[1]), MV.U, MV.V)                    # face des commandes : u = lat, v = distance au bord bas


def av(lat, y, d=0.0): return repere(MV.P(RT - d, y, lat), (0, 0, 1), (1, 0, 0))                              # sur la partie verticale de la façade
def ar(lat, y, d=0.0): return repere(MV.P(G.LONGUEUR - RT + d, y, lat), (0, 0, -1), (-1, 0, 0))               # sur le panneau arrière
def pu(lat, v, d=0.0): return repere(PU.point([(lat * K, v * K)], d * K)[0], MV.N, (1, 0, 0))                 # sur la face des commandes
def pum(C, d=0.0): return PU.point(np.asarray(C, float) * K, d * K) / K


def bac(M, l, h, r, prof, k=3, fond=SOMBRE):
    """bac embouti derrière une découpe : fond plat, parois en dépouille, bord rabattu sous la tôle"""
    c = lambda e, z: dans(M, cadre(-l / 2 - e, l / 2 + e, -h / 2 - e, h / 2 + e, max(r + e, 1.5), k=k), z); return loft([c(-2.5, -prof), c(.6, -1.4), c(8, -1.4), c(8, -3.2), c(-.5, -prof - 2)], fond)


def cuvette(M, l, h, r, prof, bord=5.0, h_bord=2.2, k=4, fond=SOMBRE, fin=NOIR):
    """renfoncement à bord saillant arrondi : l x h hors tout, posé dans une découpe plus petite de 1 mm"""
    c = lambda e, z: dans(M, cadre(-l / 2 - e, l / 2 + e, -h / 2 - e, h / 2 + e, max(r + e, 1.5), k=k), z)
    return loft([c(-bord - 1.6, -prof), c(-bord - .9, h_bord - 1.1), c(-bord, h_bord), c(-1.2, h_bord), c(0, h_bord - 1.2), c(0, -.6), c(-2, -.6), c(-2.6, -prof - 2)], fin, fins=[fond] + [fin] * 6)


# ================================================================== façade avant, poche, face des commandes
PLI_BLANC = 24.5                                                                  # le pli blanc du toit recouvre le haut du pan sur cette hauteur (module caisse)
_P = G.POCHE; PO_BAS, PO_HAUT = R(_P["bas"]), min(R(_P["haut"]), R(G.H_TOIT) - PLI_BLANC - 24.0); PO_FOND = _P["lat"] - 12.0      # bord haut un peu abaissé pour garder la bande noire que montrent les planches A et B ; fond plus étroit : parois en dépouille [E]
Y_HAUT = R(G.H_TOIT) - PLI_BLANC + 6.0                                             # la façade monte de 6 mm derrière le pli blanc du toit [E]
_g = G.POIGNEES_AV; POIGNEE = dict(l=_g["l"], h=R(_g["h"][1]) - R(_g["h"][0]), y=(R(_g["h"][0]) + R(_g["h"][1])) / 2, lat=max(_g["lat"]))      # posées à la même distance de l'axe des deux côtés [E]
_s = G.SORTIE_CABLE; PLATINE = dict(l=_s["platine"][0], h=R(_s["platine"][2]) - R(_s["platine"][1]), y=(R(_s["platine"][1]) + R(_s["platine"][2])) / 2)


def rive(e, d=0.0):
    """bord de la poche, à cheval sur le pli : contour décalé de e vers l'extérieur, à la hauteur d de la façade"""
    v0, v1, vc = AV.v(PO_BAS), AV.v(PO_HAUT), AV.vc / K; q = _P["lat"] + e; return cadre(-q, q, v0 - e, v1 + e, 17 + e, ((v0 + vc) / 2, vc, (vc + v1) / 2)), d


def fond_poche(e, d, bas=0.0, haut=0.0):
    """bord du fond, dans le plan des commandes ; mêmes points que rive ; bas, haut : reculs supplémentaires de ces deux bords"""
    v0, v1, vc = AV.v(PO_BAS), AV.v(PO_HAUT), AV.vc / K; L = MV.L_PUPITRE; tc = MV.montee(G.COQUE[1][1]); q = PO_FOND + e; return pum(cadre(-q, q, -e + bas, L + e - haut, max(10 + e, 1.5), np.interp(((v0 + vc) / 2, vc, (vc + v1) / 2), (v0, vc, v1), (0, tc, L))), d)


def facade():
    v1, vc, b = AV.v(Y_HAUT), AV.vc / K, G.FACE_AV["lat"] - .5; C = [(-b, 0), (b, 0), (b, vc), (b, v1), (-b, v1), (-b, vc)]; po = rive(1.2)[0]; q = max(x for x, y in po); y0 = R(G.FACE_AV["bas"])
    trous = [po] + [cadre(s * POIGNEE["lat"] - POIGNEE["l"] / 2, s * POIGNEE["lat"] + POIGNEE["l"] / 2, POIGNEE["y"] - POIGNEE["h"] / 2 - y0, POIGNEE["y"] + POIGNEE["h"] / 2 - y0, 9, k=3) for s in (-1, 1)]
    l, h = PLATINE["l"] / 2 + 4, PLATINE["h"] / 2 + 4; trous.append(cadre(-l, l, PLATINE["y"] - h - y0, PLATINE["y"] + h - y0, 19))
    return T.tole("PUPITRE_FACADE", AV, np.array(C) * K, [t * K for t in trous], -2 * K, 0.0, maille=(90, 90), bord=(90, 90), biseau=.8 * K, fin=NOIR, fin_dos=SOMBRE, fin_chant=NOIR, pliures=[np.array(p) * K for p in ([(-b, vc), (-q, vc)], [(q, vc), (b, vc)])])


def poche():
    r = lambda e, d: AV.mm(*rive(e, d)); return loft([r(3.2, -.6), r(3.2, .6), r(2.2, 1.9), r(.3, 2.1), r(-1.0, .8), fond_poche(0, -3.5), fond_poche(-14, -3.5, haut=18), fond_poche(-14, -5.5, haut=18), fond_poche(2, -5.5), r(.8, -3.0), r(.8, -.6)], NOIR, boucle=True)


PLAQUE = (237.5, 2.5, MV.L_PUPITRE - 18.0)                                        # demi-largeur, bas et haut de la plaque des commandes ; au-dessus, un replat plus profond (planches A et B)


def panneau(): return T.tole("PUPITRE_PANNEAU", PU, cadre(-PLAQUE[0], PLAQUE[0], PLAQUE[1], PLAQUE[2], 9) * K, (), -4.2 * K, 0.0, biseau=.9 * K, fin=NOIR, fin_dos=SOMBRE, fin_chant=NOIR)


# ================================================================== commandes
E_ = G.ECRAN; V_ECRAN = MV.montee(E_["h"])


def ecran_cadre():
    (l, h), (a, b), v, x = E_["cadre"], E_["lumiere"], V_ECRAN, E_["lat"]
    return T.tole("PUPITRE_ECRAN_CADRE", PU, cadre(x - l / 2, x + l / 2, v - h / 2, v + h / 2, 14) * K, [cadre(x - a / 2, x + a / 2, v - b / 2, v + b / 2, 3, k=2) * K], -.6 * K, 9 * K, biseau=2.6 * K, fin="noir_brillant", fin_dos=SOMBRE, fin_chant="noir_brillant")


def ecran_dalle(): a, b = E_["lumiere"]; return bo((-a / 2 - 1.5, a / 2 + 1.5), (-b / 2 - 1.5, b / 2 + 1.5), (-.5, 5.0), "ecran").T(pu(E_["lat"], V_ECRAN))


def touches():
    """quatre touches carrées : cadre mince d'aluminium, capuchon noir épais à coins ronds ; celle du bas à gauche porte une pastille rouge (planches A et B)"""
    c = bl(rc(30, 30, 5, pas=30), -.6, 3.2, .9, "alu_brut", trous=[rc(25.8, 25.8, 4.0, pas=45)]); C = cadre(-12.4, 12.4, -12.4, 12.4, 4.2, k=3); q = lisse(loft([dans(np.eye(4), C * k_, z) for k_, z in ((1, -.5), (1, 7.8), (.93, 9.8), (.80, 10.6))], PLAST), 40); p = Piece()
    r = rv([(10.0, 0), (10.0, 8.8), (11.6, 8.8), (12.6, 7.6), (13.1, 0)], 16, "gpu_rouge", seuil=60)
    for i, (lat, h) in enumerate(G.TOUCHES): p = p + (c + q + (r if i == 1 else Piece())).T(pu(lat, MV.montee(h)))
    return p


M_ARRET, M_MARCHE, M_BP, M_SEL = (pu(q["lat"], MV.montee(q["h"])) for q in (G.ARRET, G.MARCHE, G.ARRET_BP, G.SELECTEUR))


def arret_collerette():
    r = G.ARRET["d_jaune"] / 2; return rv([(-.6, 15.6), (-.6, r + 4), (1.8, r + 4), (2.6, r + 3.2), (2.6, r), (7.0, r), (8.4, r - 1.2), (9.6, r - 6), (10.2, 19.8), (13.8, 18.8), (13.8, 15.6)], 40, ferme=True, fins=[PLAST] * 4 + ["gpu_jaune"] * 4 + [PLAST] * 3, seuil=30).T(M_ARRET)


def arret_champignon():
    r = G.ARRET["d"] / 2; return rv([(9.0, 0), (9.0, 14.4), (20.6, 14.4), (21.8, r), (43.0, r), (45.6, r - 1.2), (47.2, r - 4), (48.4, r - 12), (48.9, 0)], 40, "gpu_rouge", seuil=40).T(M_ARRET)


def marche_corps(): r = G.MARCHE["d"] / 2 + 1; return rv([(-.6, 0), (-.6, r + 1.5), (2.2, r + 1.5), (2.8, r), (11.0, r), (12.4, r - 1.3), (12.4, r - 3.2), (1.0, r - 3.4), (1.0, 0)], 28, PLAST).T(M_MARCHE)


def marche_lentille(): r = G.MARCHE["d"] / 2 - 2.9; return rv([(5.0, 0), (5.0, r), (13.2, r), (15.4, r - 1.2), (17.2, r - 4.6), (18.4, 0)], 28, "lumiere_verte", seuil=40).T(M_MARCHE)


def arret_bp():
    r = G.ARRET_BP["d"] / 2; return rv([(-.6, 0), (-.6, r + 2.5), (2.2, r + 2.5), (2.8, r + .6), (9.4, r + .6), (9.4, r), (11.6, r - .6), (12.4, r - 2.0), (11.6, r - 3.4), (10.6, r - 3.6), (11.8, r - 5.0), (12.4, 0)], 28, fins=[PLAST] * 5 + ["inox_poli"] * 4 + [PLAST] * 2, seuil=30).T(M_BP)


def selecteur_base(): r = G.SELECTEUR["d"] / 2; return rv([(-.6, 0), (-.6, r + 4), (3.6, r + 4), (4.8, r + 2.8), (4.8, r + .4), (9.6, r), (9.6, 0)], 40, PLAST).T(M_SEL)


def selecteur_bouton():
    """bouton à seize gorges étroites, dessus rond et plat, trait blanc de repère (droit au repos)"""
    r = G.SELECTEUR["d"] / 2 - 1.5; c = lambda e, z, w=1.3: dans(M_SEL, [((r - e - (w if i % 3 == 0 else 0)) * math.cos(math.pi * i / 24), (r - e - (w if i % 3 == 0 else 0)) * math.sin(math.pi * i / 24)) for i in range(48)], z)
    return lisse(loft([c(1.2, 10.0), c(0, 11.0), c(0, 31.0), c(1.9, 33.8, 0)], PLAST), 30) + bl(rc(2.6, 15, 1.0, 0, r - 11, pas=45), 33.2, 34.4, .3, "plastique_blanc").T(M_SEL)


# ================================================================== poignées encastrées
def poignees():
    """deux poignées dans des fentes profondes : embouts saillants haut et bas, montants plus bas, barre en retrait"""
    p, b, Q = Piece(), Piece(), []; l, h = POIGNEE["l"] - 15, POIGNEE["h"] - 13; eh, eb = .20 * h, .18 * h; y0, y1 = -h / 2 + eb, h / 2 - eh
    for s in (-1, 1):
        M = av(s * POIGNEE["lat"], POIGNEE["y"]); p = p + bac(M, POIGNEE["l"], POIGNEE["h"], 9, 52)
        p = p + bl(cadre(-l / 2 + 1, l / 2 - 1, -h / 2 + 3, h / 2 - 3, 3, k=2), -11, .4, 1.0, NOIR, trous=[cadre(-l / 2 + 7, l / 2 - 7, y0 - 2, y1 + 2, 1.6, k=2)]).T(M)
        for u, v, r in ((y1, h / 2, (2, 2, 6, 6)), (-h / 2, y0, (6, 6, 2, 2))): p = p + bl(cadre(-l / 2, l / 2, u, v, r, k=3), -52.6, 4.4, 2.2, NOIR).T(M)
        b = b + rv([(y0 - 6, 0), (y0 - 6, 12), (y1 + 6, 12), (y1 + 6, 0)], 16, PLAST).T(M @ dep(0, 0, -21) @ repere((0, 0, 0), (0, 1, 0), (1, 0, 0))); Q += [M @ dep(0, (y1 + h / 2) / 2 + 4, 4.4), M @ dep(0, (y0 - h / 2) / 2 - 4, 4.4)]
    return p, b, Q


# ================================================================== sortie du câble
F_SORTIE = av(0, 0); D_BORD, Y_BORD = 89.5, R(808.7)                              # capot : arête avant à 87 mm devant la caisse, 768 mm du sol [E]
Q0 = np.array([RT - _s["bouche"][2], R(_s["bouche"][1])]); E1, E2 = np.array([.811, -.585]), np.array([.585, .811])      # milieu de la bouche (hors de la façade, hauteur) ; axe sortant et montée du plan de la bouche


def platine():
    y, l, h = PLATINE["y"], PLATINE["l"], PLATINE["h"]; return (bl(cadre(-l / 2, l / 2, -h / 2, h / 2, 15), -2.6, 2.4, 1.8, NOIR) + bl(cadre(-l / 2 - 13, l / 2 + 13, -h / 2 - 12, h / 2 + 7, 18, k=3), -5.9, -1.0, .8, SOMBRE, trous=[cadre(-l / 2 + 9, l / 2 - 9, -h / 2 + 9, h / 2 - 9, 6, k=2)])).T(av(0, y))


def capot():
    """embase et capot en coin : dessus incliné, arête avant vive, bouche inclinée vers le bas et l'avant, fond noir"""
    l = _s["boite"][0]; yh = R(_s["boite"][2]); yb = yh - 208.0; p = bl(cadre(-l / 2, l / 2, yb, yh + 1, 14), 1.8, 7.2, 1.6, NOIR).T(F_SORTIE); W = l / 2 - 14.5; f = lambda d: 1 - .10 * (d - 1.6) / 88      # largeur : 10 % de moins à l'avant (planches A, B et C)
    pente = (yh - Y_BORD) / (D_BORD - 7.2); dy = lambda t, n: Q0 + np.outer(t, E2) + np.outer(n, E1)

    def coupe(x0, t0, t1, r, n, tc, rb=4.0):
        """contour dans le plan de la bouche : x, t le long du plan, n hors du plan ; tc : point intermédiaire des côtés"""
        C = cadre(-x0, x0, t0, t1, (rb, rb, r, r), (tc,)); q = dy(C[:, 1], np.interp(C[:, 1], *n) if hasattr(n, "__len__") else np.full(len(C), n)); return dans(F_SORTIE, np.c_[C[:, 0] * f(q[:, 0]), q[:, 1]], q[:, 0])
    tA, nA = (np.array([D_BORD, Y_BORD]) - Q0) @ E2, (np.array([D_BORD, Y_BORD]) - Q0) @ E1; tC = tA - 13.0; tD = -43.0; c0 = cadre(-W, W, yb + 6, yh + pente * 5.6, (4, 4, 10, 10), (yb + 60,)); u = norme(np.array([-1.0, pente])); g = 1.6
    c1 = coupe(W, tD, tA, 3, ((tD, tC, tA), (-g, -g, nA)), tC); m = c1[:, 1] > (Y_BORD - .5); c1[m] += np.array([0, u[1], -u[0]]) * g      # arête avant abattue de 1,6 mm
    c2 = coupe(W - g, tD + g, tA - g, 3, ((tD, tC, tA), (0, 0, nA + 1.0)), tC); r = lambda e, n: coupe(W - 8 - e, tD + 10 + e, tC - 8 - e, 27, n, tC - 44, 12)
    p = p + loft([dans(F_SORTIE, c0, 1.6), c1, c2, r(0, 0), r(1.2, -1.2), r(2.6, -13)], NOIR, fins=[NOIR] * 4 + [SOMBRE])
    M = repere((0, Y_BORD * K, D_BORD * K), (0, 1.0, pente), (1, 0, 0)); H = math.hypot(yh - Y_BORD, D_BORD - 7.2)      # repère du dessus incliné : y remonte la pente
    k = np.array([(-45, 6), (45, 6), (57, .66 * H), (-57, .66 * H)]); d = np.array([(1.4, 1.6), (-1.4, 1.6), (-1.0, -1.0), (1.0, -1.0)]); q = F_SORTIE @ M      # relief en coin, plus haut vers l'arête avant : ses deux angles bas font les ombres de la planche A
    p = p + loft([dans(q, k, -.6), dans(q, k, (3.0, 3.0, .3, .3)), dans(q, k + d, (4.2, 4.2, .9, .9))], NOIR) + bl(cadre(-W + 5, W - 5, .71 * H, H - 3, (2, 2, 8, 8), k=3), -.6, 1.4, 1.0, NOIR).T(q)
    return p, F_SORTIE @ M @ dep(0, .855 * H, 1.4), (W, yb, yh)


def manchons():
    """deux passe-câbles à lèvre de caoutchouc, dans l'axe des brins"""
    r = R_CABLE + 2.6; p = rv([(-17, r), (-17, r + 7.8), (.8, r + 7.8), (3.8, r + 4.2), (2.0, r)], 24, "caoutchouc_noir", ferme=True, seuil=40); return somme([p.T(repere(G.pt(_s["bouche"][2], _s["bouche"][1], s * 34.0), DIR_CABLE, (1, 0, 0))) for s in (-1, 1)])


# ================================================================== arceau (atlas N)
A_ = G.ARCEAU; S_PIED, Y_PIED = float(A_["pied"][0]) + 6.0, float(A_["pied"][1]); BANDE = 3.1      # épaisseur de la bande noire de la caisse, devant le flanc
LAT_PIED = max(A_["pied"][2], G.DEMI + BANDE + A_["section"][0] / 2 + 1.0)        # 408 : à 392 (G) le tube entrerait de 15 mm dans la caisse ; montants droits vus de face, comme sur la planche B [E]
H_BRIDE = (A_["pied"][1] + A_["h_haut"]) / 2                                      # « à mi-hauteur » (fiche) : 1174, juste sous le pli blanc sur les planches A, B et C ; bride_h (1085) les contredit, voir le rapport


def arceau():
    sp, x, s = S_PIED, A_["lat"], A_["s"]; h, c = R(A_["h_haut"]), R(A_["h_coude"]); (lf, lc) = A_["section"]
    P = coude([(LAT_PIED, Y_PIED, -sp), (x, c, -s), (x, h, -s), (-x, h, -s), (-x, c, -s), (-LAT_PIED, Y_PIED, -sp)], [70, A_["r"], A_["r"], 70], 10.0); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; T_ = np.r_[d[:1], d[1:] + d[:-1], d[-1:]]; T_ /= np.linalg.norm(T_, axis=1)[:, None]
    S = cadre(-lf / 2, lf / 2, -lc / 2, lc / 2, A_["r_section"]); L = []
    for i, (p, t) in enumerate(zip(P, T_)):
        if p[1] > c + 40: es = np.array([0, 0, 1.0]); ef = np.cross(es, t)
        else: q = np.array([1.0, 0, 0]); ef = -np.sign(t[1]) * norme(q - (q @ t) * t); es = np.cross(t, ef)
        C = p + S[:, :1] * ef + S[:, 1:] * es
        if i in (0, len(P) - 1): C = C + np.outer((Y_PIED - C[:, 1]) / t[1], t)      # pied coupé à plat sur le pare-chocs
        L.append(C)
    q = loft(L, "gpu_arceau", lg=22.0)
    for C, u in ((L[0], T_[0]), (L[-1], T_[-1])):                                   # cordon de soudure au pied, couché le long du tube incliné
        o = C.mean(0); w = (C - o) * (1, 0, 1); w /= np.linalg.norm(w, axis=1)[:, None]; b = lambda e, y: C + w * e + u * (y / u[1]); q = q + loft([b(-.8, 4.4), b(1.6, 3.4), b(3.6, .4), b(-.8, .4)], "gpu_arceau", boucle=True)
    return q


def brides():
    """bloc noir entre l'arrière du montant et le chanfrein du poteau blanc, à mi-hauteur de l'arceau, serré par deux vis"""
    y = R(H_BRIDE); x, s = A_["lat"], A_["s"]; D, c0, cs = G.DEMI, G.FACE_AV["lat"] + 5.0, 30.0; lat = lambda s_: c0 + (D - c0) * s_ / cs - .7      # chanfrein du montant blanc tel que la caisse l'a tracé : (321, 0) -> (372, 30)
    C = [(x - 3, -s - 24), (x - 38, -s - 24), (lat(18), -18), (D - .7, -cs), (D - .7, -57), (x - 17, -57), (x - 9, -48)]; p, v = Piece(), []      # elle dépasse du montant d'une demi-largeur de tube vue sous l'angle de la planche A
    C = adouci(C, [2, 2, 1, 1, 1, 5, 6], 30)
    for g in (1, -1):
        q = bl([(g * a, b) for a, b in C][::g], -33, 33, 2.0, "gpu_arceau", 2.0).T(repere((0, y * K, 0), (0, 1, 0), (1, 0, 0)) @ np.diag([1.0, -1.0, 1.0, 1.0])); p = p + q
        a, b = np.array([x - 9, -48.0]), np.array([x - 3, -s - 24]); m = a + (b - a) * .12; n = np.array([(b - a)[1], -(b - a)[0]]); n = n / np.linalg.norm(n); n = n if n[0] > 0 else -n; v += [repere((g * m[0] * K, (y + z) * K, m[1] * K), (g * n[0], 0, n[1]), (0, 1, 0)) for z in (-17, 17)]
    return p, v


# ================================================================== face arrière
_G = G.GRILLE_AR; Y_CASSE = R(G.COQUE[4][1]); Y_AR = Y_CASSE - 1.0                # au-dessus de la cassure arrière, la caisse est blanche (planches A et C) : le panneau noir et la grille s'arrêtent dessous
GR = dict(u=_G["lat"], y0=R(_G["h"][0]), y1=min(R(_G["h"][1]), Y_CASSE - 27.0)); GI = dict(u=GR["u"] - 31.0, y0=GR["y0"] + 18, y1=GR["y1"] - 9)      # cadre de la grille, et jour entre les montants [E]
_l = G.LOQUET_AR; LOQ = dict(lat=sum(_l["lat"]) / 2, l=_l["lat"][1] - _l["lat"][0], y=(R(_l["h"][0]) + R(_l["h"][1])) / 2, h=R(_l["h"][1]) - R(_l["h"][0]))
_a = G.ARRIVEE; _y0 = max(R(_a["h"][0]), G.FACE_AV["bas"] + 7.0); _y1 = min(R(_a["h"][1]) + _y0 - R(_a["h"][0]), R(G.TRIANGLE["h"][0]) - 28.0)      # remonté d'un bloc au-dessus du bord bas du panneau (598), sans toucher au triangle [E]
NICHE = dict(l=2 * _a["lat"], y=(_y0 + _y1) / 2, h=_y1 - _y0, prof=34.0); Y_PRISES = (_y0 + _y1) / 2 - 1.0


def dos():
    b = G.FACE_AR["lat"] + 10; r = lambda lat, y, l, h, q: cadre(-lat - l / 2 + 1, -lat + l / 2 - 1, y - h / 2 + 1, y + h / 2 - 1, q - 1)
    trous = [r(0, (GR["y0"] + GR["y1"]) / 2, 2 * GR["u"], GR["y1"] - GR["y0"], 14), r(LOQ["lat"], LOQ["y"], LOQ["l"], LOQ["h"], 10), r(0, NICHE["y"], NICHE["l"], NICHE["h"], 12)]
    return T.tole("PUPITRE_ARRIERE", AR, np.array([(-b, G.FACE_AV["bas"]), (b, G.FACE_AV["bas"]), (b, Y_AR - 16), (b - 10, Y_AR), (10 - b, Y_AR), (-b, Y_AR - 16)]) * K, [t * K for t in trous], -2 * K, 0.0, biseau=.8 * K, fin=NOIR, fin_dos=SOMBRE, fin_chant=NOIR)


Z_LAMES = -7.0                                                                    # lèvre des lames, en retrait de la face du panneau


def grille_cadre():
    M = ar(0, 0); r = lambda e, z: dans(M, cadre(-GR["u"] - e, GR["u"] + e, GR["y0"] - e, GR["y1"] + e, 14 + e), z); i = lambda e, z: dans(M, cadre(-GI["u"] - e, GI["u"] + e, GI["y0"] - e, GI["y1"] + e, 3.5), z)
    return loft([r(0, -.6), r(0, .9), r(-1.1, 2.0), r(-3.4, 2.0), r(-4.6, .8), r(-5.2, -3.4), i(1.2, -3.4), i(0, -4.6), i(0, Z_LAMES - 30), i(2, Z_LAMES - 30), r(-2.4, -5.6)], NOIR, boucle=True)


def grille_lames():
    """lames inclinées à lèvre basse arrondie, et barre centrale derrière elles"""
    n = _G["lames"]; y0, y1 = GI["y0"], GI["y1"]; pas = (y1 - y0) / n; C = [(0, 0), (0, 3.2), (-.7, 4.5), (-2.0, 5.3), (-22, 16.6), (-22.7, 15.2), (-2.6, 3.4), (-2.6, 0)]; p = Piece(); M = ar(0, 0); u = GI["u"] + 1.0
    for i in range(n): p = p + loft([(np.array([(x, y0 + pas * i + 1.5 + b, Z_LAMES + a) for a, b in C]) * K @ M[:3, :3].T + M[:3, 3]) / K for x in (-u, u)], "gpu_grille")
    return p + bo((-5, 5), (y0 - 1, y1 + 1), (Z_LAMES - 28.6, Z_LAMES - 23.4), "gpu_grille").T(M)


def grille_poignee():
    y = GR["y0"] + (GR["y1"] - GR["y0"]) * (1231.0 - _G["h"][0]) / (_G["h"][1] - _G["h"][0]); M = ar(0, y, Z_LAMES); return bl(rc(94, 40, 5, pas=45), -5, 3.0, 1.5, PLAST).T(M) + bl(adouci([(-35, -12), (35, -12), (29, 13), (-29, 13)], 3, 45), 2.4, 21, 3.4, NOIR).T(M)


def loquet_ar():
    """verrou encastré : cadre arrondi, fond noir, palette et pêne d'acier"""
    M = ar(LOQ["lat"], LOQ["y"]); l, h = LOQ["l"], LOQ["h"]; return cuvette(M, l, h, 10, 19) + bl(rc(30, 14, 2, -l / 2 + 26, -10, pas=45), -19.4, -9, 1.2, "inox").T(M) + rv([(-19.4, 0), (-19.4, 5.5), (-6.4, 5.5), (-5.4, 4.5), (-5.4, 0)], 12, "inox").T(M @ dep(-l / 2 + 17, 9))


def niche(): return cuvette(ar(0, NICHE["y"]), NICHE["l"], NICHE["h"], 12, NICHE["prof"])


def prise_secteur():
    """arrivée secteur CEE 63 A 3P+N+T : embase noire, corps rouge, couvercle à ressort noir fermé, charnière en haut"""
    z, r, M = -NICHE["prof"], _a["d"] / 2, ar(_a["prises"][0][0], Y_PRISES); p = bl(rc(100, 96, 9), z - .6, z + 5, 1.4, PLAST)
    p = p + rv([(z + 4, 0), (z + 4, r - 3), (z + 20, r - 3), (z + 20, r), (z + 32, r), (z + 33, r - 1), (z + 33, r - 4.6), (z + 37, r - 5), (z + 38.6, r - 6.8), (z + 38.6, r - 19), (z + 37.2, r - 20.4), (z + 37.2, 0)], 40, fins=[PLAST] * 3 + ["gpu_rouge"] * 3 + [PLAST] * 5, seuil=30)
    return (p + bl(rc(30, 13, 2, 0, r + 1.5, pas=45), z + 4, z + 36, 1.6, PLAST) + rv([(-18, 0), (-18, 3.6), (18, 3.6), (18, 0)], 10, "inox").T(dep(0, r + 4.5, z + 33) @ rot("Y", 90)) + bl(rc(14, 9, 2, 0, -r - .5, pas=45), z + 20.8, z + 36, 1.2, PLAST)).T(M)


def prise_commande():
    """connecteur rond de la commande à distance : bague argentée, isolant noir, huit broches dorées"""
    z, r, M = -NICHE["prof"], _a["d"] / 2 - 1, ar(_a["prises"][1][0], Y_PRISES); p = rv([(z - .6, 0), (z - .6, r - 2), (z + 12, r - 2), (z + 12, r), (z + 25, r), (z + 27, r - 1.4), (z + 27, r - 5), (z + 25.4, r - 6), (z + 11, r - 6), (z + 11, 0)], 40, fins=[PLAST] * 2 + ["inox_poli"] * 6 + [PLAST], seuil=30)
    b = rv([(z + 10.4, 0), (z + 10.4, 2.7), (z + 21, 2.7), (z + 22.6, 0)], 8, "or_anodise"); p = p + somme([b.T(dep(*q)) for q in [(0, 0)] + [(21 * math.cos(2 * math.pi * (i + .5) / 7), 21 * math.sin(2 * math.pi * (i + .5) / 7)) for i in range(7)]])
    return (p + somme([bo((-3.5, 3.5), (r - 6.8, r - 3.4), (z + 10.4, z + 25), "inox_poli").T(rot("Z", t)) for t in (0, 130, 230)])).T(M)


M_VOYANT = ar(-3.5, Y_PRISES - 27, -NICHE["prof"])


def sectionneur():
    """platine à quatre vis ; manette rouge verticale au repos, tourne de 90 degrés"""
    c = G.SECTIONNEUR["cote"]; M = ar(G.SECTIONNEUR["lat"], R(G.SECTIONNEUR["h"])); q = bl(rc(c, c, 7), -.6, 9.0, 3.2, PLAST) + bl(rc(.80 * c, .80 * c, 3, pas=45), 8.4, 10.2, 1.0, PLAST); r = .27 * c
    m = rv([(11.0, 0), (11.0, r), (16.6, r), (18.6, r - 2), (18.6, 0)], 32, "gpu_rouge") + bl(adouci([(-7.6, -.415 * c), (7.6, -.415 * c), (7.6, r - 1.5), (-7.6, r - 1.5)], 2.6, 30), 17.8, 35, 2.4, "gpu_rouge") + bl(rc(3.4, 16, 1.6, 0, r - 13, pas=45), 34, 35.2, .3, "gpu_fond")
    return q.T(M), m.T(M), [M @ dep(a * .40 * c, b * .40 * c, 10.0) for a in (-1, 1) for b in (-1, 1)]


# ================================================================== assemblage
FEUX = [dict(nom="ECRAN", genre="ecran", p=tuple(PU.point([(E_["lat"] * K, V_ECRAN * K)], 5 * K)[0]), dir=tuple(MV.N), piece="PUPITRE_ECRAN"), dict(nom="BOUTON_MARCHE", genre="voyant", p=tuple((M_MARCHE @ np.r_[0, 0, 18 * K, 1])[:3]), dir=tuple(MV.N), piece="PUPITRE_MARCHE_LENTILLE")]


REF = dict(PUPITRE_FACADE="[M] G.COQUE, G.FACE_AV ; planche A", PUPITRE_POCHE="[M] G.POCHE ; bord haut abaissé de 19 mm, dépouille des parois [E]", PUPITRE_PANNEAU="[M] G.PUPITRE_BAS, G.PUPITRE_HAUT ; replat de 18 mm en haut [E]",
    PUPITRE_ECRAN_CADRE="[M] G.ECRAN ; relief de 9 mm [E]", PUPITRE_ECRAN="[M] G.ECRAN", PUPITRE_TOUCHES="[M] G.TOUCHES ; 30 mm de côté, relief de 11 mm [E]", PUPITRE_ARRET_COLLERETTE="[M] G.ARRET ; hauteurs [E]", PUPITRE_ARRET_CHAMPIGNON="[M] G.ARRET ; hauteur de 49 mm [E]",
    PUPITRE_MARCHE_CORPS="[M] G.MARCHE ; hauteurs [E]", PUPITRE_MARCHE_LENTILLE="[M] G.MARCHE ; hauteurs [E]", PUPITRE_ARRET_BP="[M] G.ARRET_BP ; hauteurs [E]", PUPITRE_SELECTEUR_BASE="[M] G.SELECTEUR ; hauteurs [E]", PUPITRE_SELECTEUR="[M] G.SELECTEUR ; seize gorges, hauteur [E]",
    PUPITRE_POIGNEES="[M] G.POIGNEES_AV, planche A ; profondeur de 52 mm, embouts [E]", PUPITRE_POIGNEES_BARRES="[E] diamètre 24 mm ; la planche A ne laisse voir qu'une fente noire", SORTIE_PLATINE="[M] G.SORTIE_CABLE", SORTIE_CAPOT="[M] G.SORTIE_CABLE, planche A ; profil du coin et bouche [E]", SORTIE_MANCHONS="[E] diamètre du brin et axe : mouv_gpu_cable",
    ARCEAU_TUBE="[M] G.ARCEAU ; pied à lat 408 au lieu de 392, coudes de rayon 70 [E]", ARCEAU_BRIDES="[P] planches A, B et C ; section, hauteur 1174 au lieu de 1085 [E]", PUPITRE_ARRIERE="[M] G.FACE_AR, planches B et C", PUPITRE_GRILLE_CADRE="[M] G.GRILLE_AR ; haut arrêté sous la cassure blanche [E]", PUPITRE_GRILLE_LAMES="[M] onze lames, G.GRILLE_AR ; section [E]",
    PUPITRE_GRILLE_POIGNEE="[P] planche B ; cotes [E]", PUPITRE_LOQUET_AR="[M] G.LOQUET_AR, planche B ; palette et pêne [E]", PUPITRE_NICHE="[M] G.ARRIVEE ; remontée de 32 mm, profondeur de 34 mm [E]", PUPITRE_PRISE_SECTEUR="[M] G.ARRIVEE ; embase et couvercle d'une CEE 63 A [E]", PUPITRE_PRISE_COMMANDE="[M] G.ARRIVEE, planche B ; huit broches [E]",
    PUPITRE_SECTIONNEUR_PLATINE="[M] G.SECTIONNEUR, planche C ; épaisseur [E]", PUPITRE_SECTIONNEUR="[M] G.SECTIONNEUR, planche C ; hauteurs [E]")


def pieces():
    L = []; n = MV.N

    def a(nom, p, libelle, ecl=(0, 0, 0), os_="CHARIOT", ref="[M] [E]", **k): L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, **{**dict(atlas="U"), **k}))
    pp = lambda z: tuple(float(v) * z for v in n)                                  # éclaté le long de la normale du pupitre
    # façade et poche
    a("PUPITRE_FACADE", facade(), "Façade avant noire, pliée comme la caisse, entre les montants blancs", (0, 0, 6), densite=.8)
    a("PUPITRE_POCHE", poche(), "Poche du pupitre, parois en dépouille et bord arrondi", (0, 1, 8), densite=.8)
    a("PUPITRE_PANNEAU", panneau(), "Face des commandes, plaque vissée aux quatre coins", pp(11))
    a("PUPITRE_ECRAN_CADRE", ecran_cadre(), "Cadre brillant de l'écran, à coins ronds", pp(14)); a("PUPITRE_ECRAN", ecran_dalle(), "Dalle de l'écran : tension et courant de sortie", pp(13), atlas="L", ref="[M]")
    a("PUPITRE_TOUCHES", touches(), "Quatre touches carrées à cadre d'aluminium, de part et d'autre de l'écran", pp(14), densite=1.3)
    a("PUPITRE_ARRET_COLLERETTE", arret_collerette(), "Collerette jaune de l'arrêt d'urgence", pp(13), densite=1.3); a("PUPITRE_ARRET_CHAMPIGNON", arret_champignon(), "Bouton coup de poing d'arrêt d'urgence : s'enfonce et se déverrouille en tournant", pp(17), "ARRET_URGENCE", densite=1.3)
    a("PUPITRE_MARCHE_CORPS", marche_corps(), "Collerette noire du bouton de marche", pp(13), densite=1.3); a("PUPITRE_MARCHE_LENTILLE", marche_lentille(), "Bouton de marche vert, lumineux", pp(16), "BOUTON_MARCHE", atlas="L", densite=1.3)
    a("PUPITRE_ARRET_BP", arret_bp(), "Bouton d'arrêt noir à bague argentée", pp(14), densite=1.3); a("PUPITRE_SELECTEUR_BASE", selecteur_base(), "Embase du sélecteur", pp(13), densite=1.3); a("PUPITRE_SELECTEUR", selecteur_bouton(), "Sélecteur cranté, trait blanc de repère", pp(16), "SELECTEUR", densite=1.3)
    # poignées, sortie du câble
    q, b, Q = poignees(); a("PUPITRE_POIGNEES", q, "Deux poignées encastrées, embouts vissés", (0, 0, 9)); a("PUPITRE_POIGNEES_BARRES", b, "Barres des poignées encastrées", (0, 0, 12))
    c, Mb, (W, yb, yh) = capot(); a("SORTIE_PLATINE", platine(), "Platine de la sortie 28 V, fixée par quatre vis", (0, 0, 9)); a("SORTIE_CAPOT", c, "Capot incliné de la sortie du câble 28 V", (0, 0, 13)); a("SORTIE_MANCHONS", manchons(), "Passe-câbles de caoutchouc des deux brins du câble", (0, -2, 16))
    # vis de l'avant
    v = vis(); g = vis(4.4, 2.6); w, h0, h1 = PLAQUE[0] - 13, PLAQUE[1] + 13, PLAQUE[2] - 13; p = pose(v, pu(0, 0), [(s * w, h) for s in (-1, 1) for h in (h0, h1)]); l, h = E_["cadre"]; p = p + pose(vis(2.4, 1.2, fin="fond_vis"), pu(E_["lat"], V_ECRAN, 9.0), [(s * (l / 2 - 11), t * (h / 2 - 12)) for s in (-1, 1) for t in (-1, 1)])
    p = p + somme([v.T(M) for M in Q]) + v.T(av(0, (PO_BAS + PLATINE["y"] + PLATINE["h"] / 2) / 2 + 2)) + somme([v.T(repere(AV.point([(s * 299 * K, (AV.v(R(G.H_TOIT) - PLI_BLANC) - 14) * K)])[0], AV.n[1], (1, 0, 0))) for s in (-1, 1)])
    a("PUPITRE_VIS_AV", p, "Vis de la face des commandes, de l'écran, des poignées et de la façade", (0, 1, 18), niv=1, ouvert=1)
    l, h = PLATINE["l"] / 2 - 15, PLATINE["h"] / 2 - 15; x = _s["boite"][0] / 2 - 7.5
    a("SORTIE_VIS", pose(g, av(0, PLATINE["y"], 2.4), [(s * l, t * h) for s in (-1, 1) for t in (-1, 1)]) + pose(g, Mb, [(-66, 0), (66, 0)]) + pose(vis(3.2, 2.0), F_SORTIE @ dep(0, 0, 7.2), [(s * x, y) for s in (-1, 1) for y in (yb + 11, yh - 12)]), "Vis de la platine et du capot de la sortie du câble", (0, 0, 18), niv=1, ouvert=1)
    # arceau
    a("ARCEAU_TUBE", arceau(), "Arceau avant, un seul tube cintré, soudé sur le pare-chocs", (0, 3, 14), atlas="N"); p, v2 = brides(); a("ARCEAU_BRIDES", p, "Brides de l'arceau sur les montants blancs", (0, 0, 10), atlas="N"); a("ARCEAU_VIS", somme([vis(6.0, 4.4).T(M) for M in v2]), "Vis des brides de l'arceau", (0, 0, 10), atlas="N", niv=1, ouvert=1)
    # face arrière
    a("PUPITRE_ARRIERE", dos(), "Panneau arrière noir, entre les montants blancs", (0, 0, -6), densite=.8); a("PUPITRE_GRILLE_CADRE", grille_cadre(), "Cadre de la grille arrière", (0, 0, -9)); a("PUPITRE_GRILLE_LAMES", grille_lames(), "Onze lames de la grille arrière et leur barre centrale", (0, 0, -12)); a("PUPITRE_GRILLE_POIGNEE", grille_poignee(), "Petite tirette de la grille arrière", (0, 0, -15))
    a("PUPITRE_LOQUET_AR", loquet_ar(), "Verrou encastré du panneau arrière", (0, 0, -9)); a("PUPITRE_NICHE", niche(), "Renfoncement des deux prises arrière", (0, 0, -9))
    a("PUPITRE_PRISE_SECTEUR", prise_secteur(), "Arrivée secteur 400 V triphasé, prise CEE rouge 63 A à couvercle", (0, 0, -14), densite=1.3); a("PUPITRE_PRISE_COMMANDE", prise_commande(), "Prise ronde de la commande à distance, broches dorées", (0, 0, -14), densite=1.3)
    a("PUPITRE_VOYANT_BAGUE", rv([(-.6, 0), (-.6, 6.4), (3.4, 6.4), (4.2, 5.6), (4.2, 0)], 14, PLAST).T(M_VOYANT), "Bague du voyant de présence secteur", (0, 0, -14)); a("PUPITRE_VOYANT_AR", rv([(3.6, 0), (3.6, 4.2), (5.4, 4.2), (7.2, 2.6), (7.8, 0)], 14, "lumiere_blanche", seuil=60).T(M_VOYANT), "Voyant blanc de présence secteur", (0, 0, -16), atlas="L")
    q, m, Q = sectionneur(); a("PUPITRE_SECTIONNEUR_PLATINE", q, "Platine du sectionneur principal", (0, 0, -9)); a("PUPITRE_SECTIONNEUR", m, "Manette rouge du sectionneur principal, un quart de tour", (0, 0, -13), "SECTIONNEUR", densite=1.3)
    B = ar(0, 0); p = somme([vis(3.8, 2.2).T(M) for M in Q]) + pose(g, B, [(s * 291, R(632) + 4) for s in (-1, 1)]) + pose(v, B @ dep(0, 0, -3.4), [(s, GR["y0"] + 11) for s in (-190, 0, 190)] + [(s * (GR["u"] - 18), GR["y1"] - 18) for s in (-1, 1)])
    x, t = NICHE["l"] / 2 - 18, NICHE["h"] / 2 - 18; p = p + pose(vis(2.8, 1.8), ar(0, NICHE["y"], -NICHE["prof"]), [(-x, t), (x, t)]) + pose(vis(3.2, 2.0), ar(_a["prises"][0][0], Y_PRISES, -NICHE["prof"] + 5), [(s * 42, u * 40) for s in (-1, 1) for u in (-1, 1)])
    a("PUPITRE_VIS_AR", p, "Vis de la face arrière : grille, panneau, prises et sectionneur", (0, 0, -18), niv=1, ouvert=1)
    for q in L: q["ref"] = REF.get(q["nom"], q["ref"])
    return L
