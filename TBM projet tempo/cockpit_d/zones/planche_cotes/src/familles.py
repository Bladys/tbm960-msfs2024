# -*- coding: utf-8 -*-
"""familles.py : pieces propres a la zone planche_cotes, forme basse et forme haute, en mm dans le repere local (X droite, Y haut, Z vers le pilote ; Z = 0 : face de la tole).
Cotes [M] lues sur les orthophotos (travail/ortho), [E] estimees."""
import math, sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); sys.dont_write_bytecode = True
import numpy as np
from geo import Piece, somme, cercle, rot, tra, aire
import pieces as P
from pieces import Famille as Famille_, tour, coussin, champ, nappe, arrondi, segs, six, cadre_local, bouche
from atelier import tole as tole_
import plan as PL, lettres
from plan import adouci, rect, decale

PI = math.pi
# finesse des formes basses : moins de 0,045 mm d'ecart au vrai rond (la planche se regarde de tout pres) ; ne touche que ma zone, la bibliotheque n'est pas modifiee
_segs, _coussin = P.segs, P.coussin
def segs(r, ecart=.12, mini=8, pas=4): return _segs(r, min(ecart, .045), mini, pas)
def coussin(l, h, r, prof, k=4, *a, **q): return _coussin(l, h, r, prof, max(k, 4) if r > 1.0 else k, *a, **q)
P.segs, P.coussin = segs, coussin
def T_(p, M): q = p.T(M); return q
def dep(p, x=0., y=0., z=0.): return p.T(tra(x, y, z))
def pcs(*L): return somme([p for p in L if p is not None])
def Famille(cle, bas, *a, **k):
    """La famille de l'atelier ; les coins presque nuls des formes basses sont soudes."""
    return Famille_(cle, {n: PL.soude(p) if p is not None else None for n, p in bas.items()} if bas else bas, *a, **k)


def tole(*a, **k):
    """La tole de l'atelier, sans les triangles nuls que donnent les points alignes."""
    return PL.sans_filets(tole_(*a, **k))


def dalle(c, trous, e, ch, fin, z, haut=False, double=False):
    """Tole fermee des deux cotes. double : dos chanfreine comme le devant ; sinon dos plat a vif, jamais vu de pres."""
    if double:
        a = tole(c, trous, e / 2, ch, 0, fin, z=z, haut=haut); m = lambda q_: [(-x, y) for x, y in q_]; b = tole(m(c), [m(t) for t in trous], e / 2, ch, 0, fin, z=0, haut=haut).T(rot("Y", 180)).T(tra(0, 0, z - e)); b.uv = [[(u + 20000, v) for u, v in f] for f in b.uv]; return a + b
    p = tole(c, trous, e, ch, 0, fin, z=z, haut=haut); sens = lambda q_, s_: [tuple(x) for x in (q_ if (aire(q_) > 0) == (s_ > 0) else q_[::-1])]; d = PL.sans_filets(tole_([(-x, y) for x, y in c], [[(-x, y) for x, y in t] for t in trous], .01, 0, 0, fin, z=0)); g = [i for i, f in enumerate(d.f) if all(abs(d.v[j][2]) < 1e-6 for j in f)]; r = Piece(); r.v, r.f, r.uv, r.m = d.v, [d.f[i] for i in g], [[(u + 20000, v) for u, v in d.uv[i]] for i in g], [fin] * len(g)
    from formes import propre
    return p + propre(r).T(rot("Y", 180)).T(tra(0, 0, z - e))


def anneau(l, h, r, k, cx=0., cy=0.):
    """Rectangle arrondi, 4 (k + 1) points, sens direct, depart au milieu du coin haut droit."""
    r = max(min(r, l / 2 - 1e-3, h / 2 - 1e-3), 1e-3); a, b = l / 2 - r, h / 2 - r; return [(cx + sx * a + r * math.cos(t), cy + sy * b + r * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(t0 + 90 * np.arange(k + 1) / k)]


def couronne(A_, B_, z, fin, devant=True):
    """Bande plate entre deux contours de meme nombre de points, au niveau z ; devant : tournee vers le pilote."""
    n = len(A_); V = [(x, y, z) for x, y in A_] + [(x, y, z) for x, y in B_]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if not devant: F = [f[::-1] for f in F]
    d = 0 if devant else 20000; return Piece().ajoute(V, F, [[(V[i][0] * (1 if devant else -1) + d, V[i][1]) for i in f] for f in F], fin)


def capuchon(l, h, w, hw, z, zb, t, ep, k, haut, fin):
    """Capot en boite : dessus de ep mm perce d'une fenetre w x hw, jupe de t mm d'epaisseur descendant a zb. Pas de paroi epaisse cote charniere : la jupe doit passer devant la touche en s'ouvrant."""
    A = lambda a, b, r: anneau(a, b, max(r, .05), k); e = .4 if not haut else .45; f = .3 if not haut else .35; b = 0 if not haut else .15
    pr = [(0, zb), (0, z - e), (e, z)] if not haut else [(.15, zb), (.04, zb + .04), (0, zb + .15)] + [(e - a, c) for a, c in arrondi(e, z - e, 0, z, 6)]; o = coussin(l, h, 1.1, pr, k, fin, dessus=False)
    fe = [(w + 2 * f, hw + 2 * f, .7 + f, z), (w, hw, .7, z - f)] if not haut else [(w + 2 * f - 2 * f * math.sin(a), hw + 2 * f - 2 * f * math.sin(a), .7 + f - f * math.sin(a), z - f + f * math.cos(a)) for a in np.linspace(0, PI / 2, 6)]; R0 = A(l - 2 * e, h - 2 * e, 1.1 - e)
    d = [[(x, y, c) for x, y in A(a, b_, r)] for a, b_, r, c in fe] + [[(x, y, z - ep) for x, y in A(w, hw, .7)]]; i0, i1 = A(l - 2 * t, h - 2 * t, .5), A(l - 2 * b, h - 2 * b, 1.1 - b)
    return o + couronne(R0, A(fe[0][0], fe[0][1], fe[0][2]), z, fin) + nappe(d, fin, True) + couronne(i0, A(w, hw, .7), z - ep, fin, False) + nappe([[(x, y, z - ep) for x, y in i0], [(x, y, zb) for x, y in i0]], fin, True) + couronne(i1, i0, zb, fin, False)


def loft(S, k=2, fin="noir_satin", bouts=(False, True)):
    """Volume par sections (cx, cy, l, h, r, z) empilees suivant Z."""
    return nappe([[(x, y, z) for x, y in anneau(l, h, r, k, cx, cy)] for cx, cy, l, h, r, z in S], fin, True, bouts=bouts)


def le_long(S, k=2, fin="noir_satin", bouts=(True, True)):
    """Volume par sections (y, cx, cz, l, h, r) empilees suivant Y : l suivant X, h suivant Z."""
    G = [[(x, y, -z) for x, z in anneau(l, h, r, k, cx, -cz)] for y, cx, cz, l, h, r in S]; return nappe(G, fin, True, bouts=bouts)


def puits(c, z0, z1, fin="fond_joint", fond=True):
    """Creux vu de l'interieur : parois du contour c de z0 (haut) a z1 (fond)."""
    c = [tuple(q) for q in (c if aire(c) > 0 else c[::-1])]; n = len(c); L = np.r_[0, np.cumsum([math.dist(c[i], c[(i + 1) % n]) for i in range(n)])]; V = [(x, y, z0) for x, y in c] + [(x, y, z1) for x, y in c]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; h = abs(z0 - z1); U = [[(-L[i], 0), (-L[i + 1], 0), (-L[i + 1], -h), (-L[i], -h)] for i in range(n)]; p = Piece().ajoute(V, F, U, fin)
    if fond: p = p + plan_(c, z1, fin)
    return p


def plan_(c, z, fin, trous=(), pas=0):
    """Face plane seule (sans tranche), tournee vers le pilote."""
    q = tole(c, trous, .01, 0, pas, fin, z=z); g = [i for i, f in enumerate(q.f) if len(f) == 3 and all(abs(q.v[j][2] - z) < 1e-6 for j in f)]; from formes import propre; r = Piece(); r.v, r.f, r.uv, r.m = q.v, [q.f[i] for i in g], [q.uv[i] for i in g], [fin] * len(g); return propre(r)


def quad(x0, x1, y0, y1, z, fin, uv01=False):
    u = [(0, 0), (1, 0), (1, 1), (0, 1)] if uv01 else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; return Piece().ajoute([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], [u], fin)


def suivant_x(p, x=0., y=0., z=0.):
    """Piece de revolution (axe Z) couchee suivant +X, placee en (x, y, z)."""
    return p.T(cadre_local((x, y, z), (1, 0, 0), (0, 1, 0)))


def six_creux(r, plat, z, prof, n=48, fin="bronze_noirci"):
    """Dessus plat de rayon r perce d'un six pans creux (forme haute)."""
    hx = six(plat); return tour([(r, z), (plat * .62, z), (1, z - .05), (1, z - prof), (.2, z - prof - .1)], n, fin, a0=0, rayon=lambda t, i, q: hx(t) if i in (2, 3) else q)


# ------------------------------------------------------------------ boutons canneles : la forme basse a ses vraies cannelures, une arete par creux et une par crete, en phase avec la forme haute
def cannele(prof, cotes, creux, lignes, fin="noir_satin", dessus=True):
    return tour(prof, cotes * 2, fin, dessus=dessus, a0=0, rayon=lambda t, i, r: r - creux * abs(math.cos(t * cotes / 2)) ** .8 if i in lignes else r)


def bouton_molete(d, h, jupe, cotes):
    f = P.bouton_molete(d, h, jupe, cotes, False); R = d / 2; b = cannele([(R + jupe, 0), (R + jupe, 1.05), (R, 1.75), (R * .97, h - 1.1), (R * .97 - .3, h - .3), (R * .97 - 1.0, h)], cotes, .32, (2, 3)); return Famille(("molete_vrai", d, h, jupe, cotes), {"MOBILE": b}, f.haut, None, f.mouv)


def _petit(r, h, z0, cotes, creux): return cannele([(r, z0), (r, z0 + 1.9), (r * .97, z0 + h - 1.1), (r * .97 - .3, z0 + h - .3), (r * .97 - 1.0, z0 + h)], cotes, creux, (1, 2))


def bouton_double(d1, h1, d2, h2, c1, c2):
    f = P.bouton_double(d1, h1, d2, h2, c1, c2); R, r = d1 / 2, d2 / 2; e = cannele([(R, .1), (R, .5), (R * .97, h1 - .9), (R * .97 - .25, h1 - .25), (R * .97 - .8, h1), (r - .4, h1)], c1, .30, (1, 2), dessus=False); return Famille(("double_vrai", d1, h1, d2, h2, c1, c2), {"EXT": e, "INT": _petit(r, h2, h1 + .25, c2, .28)}, f.haut, None, f.mouv)


def bouton_simple(d, h, cotes):
    f = P.bouton_simple(d, h, cotes); return Famille(("simple_vrai", d, h, cotes), {"MOBILE": _petit(d / 2, h, .1, cotes, .30)}, f.haut, None, f.mouv)


# ------------------------------------------------------------------ poussoirs carres (degivrage) [M] : boitier 18,7 x 18,6 ; touche 16,5, saillie 4,3
def poussoir_carre(couleurs=(), l=18.7, t=16.4, s=4.3):
    f = coussin(l, l, 1.6, [(0, 0), (0, .9), (.3, 1.2), (.95, 1.2), (.95, -.3)], 2, "noir_satin", dessus=False); m = coussin(t, t, 1.5, [(0, -.2), (0, s - .45), (.45, s), (1.25, s), (1.5, s - .4)], 2, "touche_carree", dessus=False) + coussin(t, t, 1.5, [(1.5, s - .4)], 2, "face_legende")
    hf = coussin(l, l, 1.6, [(0, -.2)] + [(.35 - a, b) for a, b in arrondi(.35, .8, 0, 1.2, 5)] + [(.9, 1.2), (.97, 1.1), (.97, -.4)], 8, "noir_satin", dessus=False); hm = coussin(t, t, 1.5, [(0, -.3)] + [(.55 - a, b) for a, b in arrondi(.55, s - .55, 0, s, 6)] + [(1.05, s), (1.25, s - .1), (1.5, s - .38), (1.55, s - .45)], 8, "touche_carree", dessus=False) + coussin(t, t, 1.5, [(1.55, s - .45), (1.7, s - .4)], 8, "face_legende")
    L, mv = {}, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"RELACHE": 0, "APPUYE": -1.6}, True)}
    for c, (x, y) in dict(couleurs).items(): L[c] = lettres.mot(c.split("_")[0], x, y, s - .33); mv["LUM_" + c] = mv["MOBILE"]
    return Famille(("poussoir_carre", tuple(sorted(dict(couleurs).items()))), {"FIXE": f, "MOBILE": m}, {"FIXE": hf, "MOBILE": hm}, L, mv)


# ------------------------------------------------------------------ poussoir sous capot a ressort (ANCILL, MICRO, DUMP) [M] : capot 19,7 x 21,5 x 10 a jupe, fenetre 15,8 ; deux oreilles entre 3,6 et 7,6 mm de l'axe, ressort entre elles
def capot(fin="noir_satin", legendes=(), face="face_grise", l=19.8, h=21.6, z=10.0, nom="", tete=1):
    """tete : cote ou se trouve la tete ronde de l'axe (+1 a droite, -1 a gauche) ; l'autre bout est un petit moignon."""
    w, hw, zb, R, o0, o1 = 15.8, 16.0, 4.2, 2.5, 3.6, 7.6; yh, zh = h / 2 + 2.3, z - 2.7; e = z - zb; jeu = .05
    def bague(r, x0, x1, n, a=False, b=False):           # troncon de l'axe entre x0 et x1 ; a, b : bouts fermes
        return suivant_x(tour([(r, 0), (r, x1 - x0)], n, "acier", dessus=b, dessous=a), x0, yh, zh)
    def cote(p):                                         # le modele a la tete a droite ; en miroir pour tete = -1
        if tete > 0: return p
        q = Piece(); q.v = [(-x, y, c) for x, y, c in p.v]; q.f = [tuple(f[::-1]) for f in p.f]; q.uv = [list(u[::-1]) for u in p.uv]; q.m = list(p.m); return q
    def axe(n, haut):
        r0, r1, a0, a1 = 1.0, 1.55, -1.2, 3.3
        sp = bague(r1, a0, a1, n, True, True)              # manchon lisse, pas de spires visibles sur la photo E
        if haut:
            tt = suivant_x(tour([(2.05, 0)] + arrondi(2.05, 1.15, .9, 1.95, 7) + [(.75, 1.95), (.7, 1.55)], n, "acier", dessous=True), o1 + jeu, yh, zh)
        else: tt = suivant_x(tour([(2.05, 0), (2.05, 1.2), (1.5, 1.85)], n, "acier", dessous=True), o1 + jeu, yh, zh)
        return cote(bague(r0, -o1 - 1.35, -o1 - jeu, n, True, False) + bague(r0, -o0 + jeu, a0, n) + sp + bague(r0, a1, o0 - jeu, n) + tt)
    pr_b = [(0, 0), (0, 3.0), (.4, 3.4), (1.7, 3.4), (1.7, .02)]; hb = [(0, -.2)] + [(.4 - a, b) for a, b in arrondi(.4, 3.0, 0, 3.4, 5)] + [(1.7, 3.4), (1.8, 3.3), (1.8, 1.0)]
    embase = lambda k, q: coussin(l, h - 1.2, 1.0, q, k, "noir_satin", dessus=False, cy=.6); pat = lambda k: coussin(5.0, 1.7, .5, [(0, 0), (0, zh - 2.3), (.5, zh - 1.8)], k, "noir_satin", cy=yh)
    ps = coussin(w - .6, hw - .6, 1.0, [(0, 1.2), (0, 4.4), (.4, 4.8)], 2, "touche_carree", dessus=False) + coussin(w - .6, hw - .6, 1.0, [(.4, 4.8)], 2, face); hps = coussin(w - .6, hw - .6, 1.0, [(0, 1.0)] + [(.4 - a, b) for a, b in arrondi(.4, 4.4, 0, 4.8, 5)], 8, "touche_carree", dessus=False) + coussin(w - .6, hw - .6, 1.0, [(.4, 4.8), (.5, 4.82)], 8, face)
    fx = embase(2, pr_b) + pat(2) + axe(14, False); hf = embase(8, hb) + pat(4) + axe(48, True)
    def mobile(k, haut):
        p = capuchon(l, h, w, hw, z, zb, 1.0, 2.9, k, haut, fin)
        for sx in (-1, 1):                              # oreilles autour de l'axe
            n = 3 if not haut else 14; a = np.linspace(0, -PI / 2, n + 1); pr = [(h / 2 - .36, z - .03), (yh + R - .5, z - .03), (yh + R, z - .53), *[(yh + R * math.cos(t), zh + R * math.sin(t)) for t in a], (h / 2 - .36, zh - R)]; pr = [(-y_, z_) for y_, z_ in pr]; b = dalle(pr, (), o1 - o0, .3, fin, (o1 - o0) / 2, haut, True); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, -1, 0), (0, 0, 1), (-1, 0, 0), (sx * (o0 + o1) / 2, 0, 0); p = p + b.T(M)
        return p
    vit = quad(-w / 2 - .3, w / 2 + .3, -hw / 2 - .3, hw / 2 + .3, z - 1.5, "CKP_VERRE", True); L, mv = {}, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"RELACHE": 0, "APPUYE": -1.4}, True), "CAPOT": ("rotation", (-1, 0, 0), (0, yh, zh), {"FERME": 0, "OUVERT": 100}, True)}
    for c, (x, y) in dict(legendes).items(): L[c] = lettres.mot(c, x, y, 4.88); mv["LUM_" + c] = mv["MOBILE"]
    return Famille(("capot", nom, fin, tuple(sorted(dict(legendes).items())), face, tete), {"FIXE": fx, "MOBILE": ps, "CAPOT": mobile(2, False) + vit}, {"FIXE": hf, "MOBILE": hps, "CAPOT": mobile(8, True)}, L, mv)


# ------------------------------------------------------------------ petit poussoir metallique (CHECK DOWN, LIGHT TEST) [M]
def poussoir_metal():
    n = 24; f = tour([(4.3, 0), (4.3, 1.5), (3.9, 1.9), (3.05, 1.9), (3.05, .4)], n, "noir_brillant", dessus=False); m = tour([(2.8, .2), (2.8, 3.1), (2.42, 3.9), (1.6, 4.45), (.7, 4.68)], 20, "acier"); hf = tour([(4.3, -.2)] + arrondi(4.3, 1.4, 3.8, 1.9, 5) + [(3.2, 1.9), (3.05, 1.75), (3.05, .2)], 72, "noir_brillant", dessus=False); hm = tour([(2.8, 0)] + [(2.8 * math.cos(t), 3.1 + 1.6 * math.sin(t)) for t in np.linspace(0, 1.45, 10)], 72, "acier")
    return Famille(("poussoir_metal",), {"FIXE": f, "MOBILE": m}, {"FIXE": hf, "MOBILE": hm}, None, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"RELACHE": 0, "APPUYE": -1.8}, True)})


# ------------------------------------------------------------------ voyants plats de la platine du train [M] : disques de 11,8, rectangle de 26,6 x 10
def voyant_plat(l, h, couleur, rond=True, eteint="voyant_train"):
    s = .35; q = .35
    if rond: n = segs(l / 2, .10); f = tour([(l / 2, 0), (l / 2, s - .1), (l / 2 - .2, s)], n, eteint); H = tour([(l / 2, -.1)] + arrondi(l / 2, s - .2, l / 2 - .25, s, 4), 96, eteint); L = tour([(l / 2 - .5, s + .16)], n, "CKP_VOYANTS")      # un lisere sombre reste autour du disque allume (photo 03e)
    else: f = coussin(l, h, .8, [(0, 0), (0, s - .1), (.2, s)], 2, eteint); H = coussin(l, h, .8, [(0, -.1), (0, s - .15), (.08, s - .05), (.25, s)], 6, eteint); L = coussin(l - .2, h - .2, .7, [(0, s + .16)], 2, "CKP_VOYANTS")
    return Famille(("voyant_plat", l, h, couleur, rond), {"FIXE": f}, {"FIXE": H}, {couleur: P._disque_uv(L)})


# ------------------------------------------------------------------ DISPLAY BACKUP [M, photo E] : coiffe rouge bombee 12 mm a pastille claire, collerette noire brillante 17,5 mm, saillie 5,6
def secours_affichage():
    n = segs(8.75, .10); f = tour([(8.75, 0), (8.75, 2.5), (8.05, 3.3), (6.35, 3.3), (6.35, 1.0)], n, "noir_brillant", dessus=False); m = tour([(6.0, .8), (6.0, 4.0), (5.0, 4.95), (2.8, 5.5)], segs(6.0, .10), "rouge_poussoir"); hf = tour([(8.75, -.2)] + arrondi(8.75, 2.3, 7.75, 3.3, 7) + [(6.55, 3.3), (6.35, 3.1), (6.35, .8)], 96, "noir_brillant", dessus=False)
    hm = tour([(6.0, .6), (6.0, 3.7)] + [(4.6 + 1.4 * math.cos(t), 3.7 + 1.3 * math.sin(t)) for t in np.linspace(0, PI / 2 - .12, 7)][1:] + [(3.4, 5.33), (2.4, 5.52), (1.65, 5.6), (1.5, 5.48)], 96, "rouge_poussoir", dessus=False) + tour([(1.5, 5.48), (1.1, 5.46)], 48, "blanc_poussoir"); L = {"ROUGE": P._disque_uv(tour([(5.0, 5.02), (2.8, 5.57)], segs(6.0, .10), "CKP_VOYANTS"))}
    return Famille(("secours_affichage",), {"FIXE": f, "MOBILE": m}, {"FIXE": hf, "MOBILE": hm}, L, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"RELACHE": 0, "APPUYE": -2.0}, False), "LUM_ROUGE": ("translation", (0, 0, 1), (0, 0, 0), {"RELACHE": 0, "APPUYE": -2.0}, False)})


# ------------------------------------------------------------------ rotacteurs FAN et TEMP [M] : pied 15,6, tete 13,2, saillie 13,6, trait blanc de 6 mm sur la face
def rotacteur(positions, angle0=0.0, h=13.6):
    n = segs(7.8, .12); cot = 32; b = cannele([(7.8, 0), (7.8, 1.15), (7.22, 1.85), (6.71, h - 1.3), (6.5, h - .4), (6.05, h - .1), (5.6, h - .38)], cot, .30, (2, 3)); s = lambda t: abs(math.cos(t * cot / 2)) ** .8; prof = [(7.8, -.2), (7.8, 1.0), (7.55, 1.4), (7.25, 1.7), (7.2, 2.3), (6.95, h * .55), (6.72, h - 1.6), (6.7, h - .9)] + arrondi(6.7, h - .8, 6.0, h - .1, 5)[1:] + [(5.75, h - .12), (5.6, h - .4)]
    H = tour(prof, cot * 10, "noir_satin", dessus=False, a0=0, rayon=lambda t, i, r: r - .30 * s(t) if 4 <= i <= 6 else r) + tour([(5.6, h - .4), (.4, h - .4)], 64, "noir_satin", dessus=True); tr = lambda z: quad(-.5, .5, .2, 5.3, z, "serigraphie"); H = H + tr(h - .37)
    if angle0: H = H.T(rot("Z", -angle0))
    return Famille(("rotacteur", h, angle0), {"MOBILE": b}, {"MOBILE": H}, None, {"MOBILE": ("rotation", (0, 0, -1), (0, 0, 0), positions, False)})


# ------------------------------------------------------------------ BLEED : levier noir a bout blanc dans une fente [M]
def levier_bleed(L=17.5, ang=21.0):
    n = 20; pz = -1.0; f = puits(anneau(7.2, 15.2, 3.59, 6), -1.9, -8.0, "fond_joint"); prof = [(2.2, -3.0), (2.2, 3.2), (3.0, 4.2), (3.0, L - 4.6), (2.7, L - 3.9), (2.3, L - 3.6), (2.3, L - .7), (1.6, L)]; fi = ["noir_brillant"] * 4 + ["noir_brillant", "blanc_poussoir", "blanc_poussoir"]; m = tour(prof, n, fins=fi); hp = [(2.2, -3.2), (2.2, 3.0), (2.35, 3.5), (2.8, 3.9), (3.0, 4.4), (3.0, L - 4.9), (2.95, L - 4.5), (2.7, L - 4.1), (2.45, L - 3.8), (2.3, L - 3.6), (2.3, L - 1.2)] + arrondi(2.3, L - 1.1, .9, L, 6)[1:]; hf = ["noir_brillant"] * 9 + ["blanc_poussoir"] * (len(hp) - 10); s = tour([(3.3, -2.6), (3.3, -2.0), (2.3, -1.4)], n, "acier_sombre", dessus=False)
    return Famille(("levier_bleed", L, ang), {"FIXE": f, "MOBILE": m}, {"FIXE": puits(anneau(7.2, 15.2, 3.59, 16), -1.9, -8.2, "fond_joint"), "MOBILE": tour(hp, 72, fins=hf)}, None, {"MOBILE": ("rotation", (-1, 0, 0), (0, 0, pz), {"AUTO": ang, "OFF/RST": -ang}, False)})


# ------------------------------------------------------------------ levier du train [M] : roue de 35 mm, bande blanche de 8 mm (lampe ambre), bras coude
def levier_train():
    zc, yc, R, d, B = 28.4, -6.5, 17.1, 7.9, 3.1         # centre de la roue par rapport au bras au ras de la tole ; d : demi-largeur, B : demi-largeur de la bande [M, photos E et 03e croisees]
    def roue(n, m):
        # joue bombee, creuse au milieu, petit moyeu plat a trou central : lu sur la photo E (joue gauche) ; l'autre joue faite pareille [E]
        D = [(9.0 + 7.7 * math.cos(t), B + (d - B) * math.sin(t)) for t in np.linspace(0, PI / 2, m)]; k = 3 if m < 8 else 9; D += [(9.0 - 2.8 * s, d - .525 * (1 - math.cos(PI * s))) for s in np.linspace(0, 1, k)[1:]]
        D += [(3.15, d - 1.05), (3.0, d - .72)] if m < 8 else [(3.2, d - 1.05), (3.04, d - 1.0), (3.0, d - .85), (2.9, d - .74), (2.75, d - .7), (.95, d - .7), (.82, d - .78), (.8, d - 1.5)]
        one = tour(D, n, "noir_brillant", a0=0); g = one.T(cadre_local((0, yc, zc), (1, 0, 0), (0, 1, 0))); h = one.T(cadre_local((0, yc, zc), (-1, 0, 0), (0, 1, 0))); return g + h
    def bande(n, k, e=0.0, fin="bande_levier"):
        x = np.linspace(-B, B, k); pr = [(16.7 + e * 0, -B)] + [(R - .35 * (q / B) ** 2 + e, q) for q in x] + [(16.7, B)]; return tour(pr, n, fin, dessus=False, a0=0).T(cadre_local((0, yc, zc), (1, 0, 0), (0, 1, 0)))
    def lampe(n, k): return tour([(R - .35 * (q / B) ** 2 + .16, q) for q in np.linspace(.2 - B, B - .2, k)], n, "CKP_VOYANTS", dessus=False, a0=0).T(cadre_local((0, yc, zc), (1, 0, 0), (0, 1, 0)))
    def bras(k): return loft([(0, 0, 4.6, 9.6, .8, -7.0), (0, 0, 4.6, 9.6, .8, 4.5), (0, -1.6, 4.8, 9.8, 1.0, 7.5), (0, yc * .8, 5.4, 9.8, 1.2, 13.6)], k, "noir_brillant", (True, False))
    mv = ("translation", (0, 1, 0), (0, 0, 0), {"DN": 0, "UP": 55.0}, False)
    return Famille(("levier_train",), {"MOBILE": roue(48, 6) + bande(48, 3) + bras(3)}, {"MOBILE": roue(96, 14) + bande(96, 13) + bras(8)}, {"AMBRE": lampe(48, 3)}, {"MOBILE": mv, "LUM_AMBRE": mv})


# ------------------------------------------------------------------ mentonnieres en forme de stele (frein de parc, prise statique) : socle en coin, face avant verticale [M]
TG = .4537                                               # la tole monte vers le nez de .4537 par unite de hauteur
def stele(rl, bas, dm, zf, r_trou, tg, haute=False, fin="plastique_noir", e=1.1, tige=0.0):
    """Socle moule des deux commandes rondes (PARK BRAKE, prise statique) [M, photo E, recoupe 03e, 05c et D]. Z : axe du bouton, perpendiculaire a la face avant ; la tole passe en Z = -tg Y.
    rl : demi-largeur du pied, arche en demi-cercle centree sur l'axe ; bas : bord bas du pied, ou la face avant rejoint la tole ; dm : retrait de la paroi, reliee au pied par un conge creux ; zf : face avant ; r_trou : logement du bouton ; tige : rayon laisse ouvert au fond pour la tige d'une tirette."""
    n = 48 if not haute else 144; pied = lambda h: min(.2, .3 * h); sol = lambda y: -tg * y; H = lambda y: max(.06, zf - sol(y))
    coins = lambda R, b: (math.atan2(b, -R) % (2 * PI), math.atan2(b, R) % (2 * PI)); A = [2 * PI * i / n for i in range(n)]; g0, d0 = coins(rl, bas)
    j0, j1 = (min(range(n), key=lambda i: abs(A[i] - c)) for c in (g0, d0)); A[j0], A[j1] = g0, d0
    def rayon(a, d):                                     # contour retreci de d, vu de l'axe ; le bord bas ne recule pas
        R = rl - d; cx, sx = math.cos(a), math.sin(a); q = R if sx >= 0 else min(R / max(abs(cx), 1e-9), bas / sx); return q * cx, q * sx
    def rang(d, h):                                      # d(H), h(H) : retrait et hauteur au-dessus de la tole, selon la hauteur H de la face avant a cet endroit
        L = []
        for i, a in enumerate(A):
            x, y = rayon(a, 0)
            for _ in range(4):                           # le retrait depend de la hauteur, donc du point
                D = d(H(y)); R = rl - D; g, dr = coins(R, bas); t = g + (a - g0) * (dr - g) / (d0 - g0) if g0 <= a <= d0 else dr + ((a - d0) % (2 * PI)) * ((g - dr) % (2 * PI)) / ((g0 - d0) % (2 * PI)); x, y = rayon(t, D)
            L.append((x, y, sol(y) + h(H(y))))
        return L
    # section : pied, conge creux de rayon dm (coupe par la face avant quand la paroi manque de hauteur), paroi, arete arrondie e
    ec = lambda h: e * min(1.0, max(0.0, h - .3) / 2.5); hc = lambda h: min(dm, max(.02, h - pied(h) - ec(h))); dc = lambda h: math.sqrt(max(0.0, dm * dm - (dm - hc(h)) ** 2)) if hc(h) < dm else dm
    G = [rang(lambda h: 0, lambda h: -.5)]
    for f in np.linspace(0, 1, 4 if not haute else 11):
        def pt(h, f=f): a = f * math.acos(max(-1.0, min(1.0, 1 - hc(h) / dm))); return dm * math.sin(a), dm * (1 - math.cos(a))
        G.append(rang(lambda h: pt(h)[0], lambda h: pied(h) + pt(h)[1]))
    for a in np.linspace(0, PI / 2, 3 if not haute else 9): G.append(rang(lambda h: dc(h) + ec(h) * (1 - math.cos(a)), lambda h: h - ec(h) * (1 - math.sin(a))))
    b = G[-1]; T = [math.atan2(y, x) for x, y, z in b]; c = lambda r, z: [(r * math.cos(t), r * math.sin(t), z) for t in T]
    if haute: G += [[(x + (r_trou * math.cos(t) - x) * s, y + (r_trou * math.sin(t) - y) * s, zf) for (x, y, z), t in zip(b, T)] for s in (.25, .5, .75, .93)]
    G += [c(r_trou, zf), c(r_trou, zf - 2.4)] if not haute else [c(r_trou + .14, zf), c(r_trou + .04, zf - .05), c(r_trou, zf - .16), c(r_trou, zf - 2.4)]
    return nappe(G, fin, True) + nappe([G[-1], c(tige or r_trou * .5, zf - 2.4)], "fond_joint", True, bouts=(False, not tige))


INCL = math.radians(5.0); TGI = math.tan(math.atan(TG) - INCL)      # axe des commandes rondes : 5 degres au-dessus de l'horizontale, donc 19,4 degres sur la normale de la tole [M, photo E : generatrices, chant et longueur de la lame]


def frein():
    """PARK BRAKE, axe = Z du repere incline. Cylindre fraise en lame symetrique, profil lu sur la photo E (OFF) et recoupe sur la photo 03e (ON) [M]."""
    b = lambda h: stele(14.6, -20.1, 2.5, 7.15, 10.3, TGI, h)
    # demi-lame : distance a l'axe, arriere et avant (Z), epaisseur, rayon des aretes
    D = [(0.0, 17.0, 30.28, 4.9, 1.1), (4.0, 17.0, 30.15, 4.8, 1.1), (9.2, 17.0, 29.5, 4.45, 1.1), (9.9, 17.7, 29.42, 4.4, 1.1), (10.35, 18.6, 29.35, 4.3, 1.1), (11.2, 19.25, 29.2, 4.15, 1.1), (12.6, 19.35, 28.95, 3.85, 1.1), (14.3, 19.3, 28.3, 3.5, 1.1), (15.15, 19.4, 27.4, 3.3, 1.0), (15.55, 19.8, 26.3, 3.1, .9)]
    S = [(-s, *q) for s, *q in D[::-1]] + [(s, *q) for s, *q in D[1:]]; A_ = np.array(S); va = lambda s, i: float(np.interp(s, A_[:, 0], A_[:, i]))
    def bouton(h):
        dq = [(8.6, 5.2), (8.6, 7.9), (9.8, 8.2), (9.8, 17.05), (9.35, 17.5), (4.0, 17.5)] if not h else [(8.6, 5.0), (8.6, 7.85)] + [(9.8 - .35 * (1 - math.sin(a)), 8.25 - .35 * math.cos(a)) for a in np.linspace(0, PI / 2, 5)] + arrondi(9.8, 17.0, 9.3, 17.5, 7) + [(4.0, 17.5)]
        L = S if not h else [(s, *[va(s, i) for i in range(1, 5)]) for s in sorted(set(np.linspace(-15.55, 15.55, 72).round(3)) | {q[0] for q in S} | {8.2})]
        lame = le_long([(s, 0, (a + f) / 2, w, f - a, r) for s, a, f, w, r in L], 3 if not h else 8, "noir_satin")
        if h:                                            # marque blanche peinte : chant avant et ses arrondis a partir de 8 mm de l'axe, puis bout haut de la lame [M, 03e]
            V = np.array(lame.v, float)
            for i, q in enumerate(lame.f):
                c = V[list(q)]; n = np.cross(c[1] - c[0], c[2] - c[0]); n = n / (np.linalg.norm(n) + 1e-12); m = c.mean(0)
                if (m[1] > 8.2 and n[2] > .3) or (m[1] > 15.5 and n[1] > .5): lame.m[i] = "serigraphie"
        p = tour(dq, 40 if not h else 96, "noir_satin") + lame
        if h:
            for c in (-1, 1):                            # conge creux entre la face du cylindre et la lame, filet du chant avant
                g = []
                for s in np.linspace(-8.9, 8.9, 41): w = va(s, 3) / 2 - .04; rc = max(.05, min(3.0, math.sqrt(max(0, 9.25 ** 2 - s * s)) - w)); g.append([(c * (w + rc - rc * math.sin(a)), s, 17.47 + rc - rc * math.cos(a)) for a in np.linspace(0, PI / 2, 9)])
                p = p + nappe(g if c < 0 else g[::-1], "noir_satin", False) + ruban([(s, va(s, 2) + .02) for s in np.linspace(-13.6, 8.1, 36)], lambda s: (c * (va(s, 3) / 2 - 1.12), c * (va(s, 3) / 2 - .86)), "fond_joint")
        return p
    return Famille(("frein",), {"FIXE": b(False), "MOBILE": bouton(False)}, {"FIXE": b(True), "MOBILE": bouton(True)}, None, {"MOBILE": ("rotation", (0, 0, -1), (0, 0, 0), {"OFF": 0, "ON": 90}, False)})


def ruban(C, bords, fin):
    """Bande mince posee sur le chant de la lame : C = suite (le long, z') ; bords(s) = les deux X'."""
    V = []; F = []; U = []; l = 0
    for i, (s, z) in enumerate(C):
        a, b = sorted(bords(s)); V += [(a, s, z), (b, s, z)]
        if i: k = 2 * i; m = math.dist(C[i - 1], C[i]); F.append((k - 2, k - 1, k + 1, k)); U.append([(a, l), (b, l), (b, l + m), (a, l + m)]); l += m
    return Piece().ajoute(V, F, U, fin)


def statique():
    """Tirette de prise statique de secours [M, photos D et 05c] : le socle du frein en plus grand, meme axe incline ; corps cylindrique, bourrelet, gorge et dome noir brillant. Tige cachee au repos, course de 15 mm [E]."""
    b = lambda h: stele(21.2, -20.16, 3.0, 7.15, 13.0, TGI, h, tige=5.6); R = (9.1 ** 2 + 3.1 ** 2) / 6.2
    q = lambda n, m, fin: [(5.0, -11.5), (5.0, 5.0), (11.7, 5.0), (11.7, 25.0), (11.95, 25.3)] + [(11.0 + 1.8 * math.cos(a), 27.4 + 1.8 * math.sin(a)) for a in np.linspace(-75, 90, n) * PI / 180] + [(9.75, 29.2), (9.35, 28.85)] + [(R * math.sin(a), 32.1 - R + R * math.cos(a)) for a in np.linspace(math.asin(9.1 / R), fin, m)]
    return Famille(("statique",), {"FIXE": b(False), "MOBILE": tour(q(5, 4, .3), 40, "noir_brillant")}, {"FIXE": b(True), "MOBILE": tour(q(17, 14, .1), 96, "noir_brillant")}, None, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"POUSSE": 0, "TIRE": 15.0}, False)})


# ------------------------------------------------------------------ tirette RAM AIR [M] : carre gris clair de 25,3 mm, pastille ronde au centre (verrou)
def ram_air():
    """Tirette RAM AIR [M, photos A, D, 05d] : boitier carre de 23,6 mm a coins coupes, 15 mm devant la tole, pastille ronde de 19 mm (verrou) au ras de la face, tige, et patte fixe qui descend de la tole derriere lui."""
    l, h, e = 23.6, 16.5, 9.5
    def corps(kk, haut): return dalle(anneau(l, l, 2.9, 1), [cercle(0, 0, 9.75, 36 if not haut else 96)], e, .8, "plastique_gris", h, haut)
    fx = lambda haut: tole([(-10.5, 27.0), (-10.5, -7.0), (-8.0, -9.5), (6.0, -9.5), (8.0, -7.5), (8.0, 6.5), (3.0, 9.0), (3.0, 27.0)], [cercle(0, 0, 2.8, 16 if not haut else 48)], 3.0, .5, 0, "plastique_gris", z=-1.7, haut=haut); tg = lambda n: tour([(2.5, -46.0), (2.5, h - e + .3)], n, "acier", dessus=False)
    v = tour([(9.4, h - 2.6), (9.4, h - .5), (8.6, h - .05), (4.7, h + .4)], 36, "plastique_gris"); hv = tour([(9.4, h - 2.8)] + arrondi(9.4, h - .9, 8.4, h - .05, 6) + [(4.7, h + .38), (1.0, h + .5)], 96, "plastique_gris"); fd = tour([(9.8, h - 4.6), (4.0, h - 4.6)], 36, "fond_joint")
    mv = ("translation", (0, 0, 1), (0, 0, 0), {"POUSSE": 0, "TIRE": 40.0}, False)
    return Famille(("ram_air",), {"FIXE": fx(False), "MOBILE": corps(2, False) + fd + tg(16), "VERROU": v}, {"FIXE": fx(True), "MOBILE": corps(8, True) + fd + tg(48), "VERROU": hv}, None, {"MOBILE": mv, "VERROU": ("translation", (0, 0, 1), (0, 0, 0), {"RELACHE": 0, "PRESSE": -1.5, "TIRE": 40.0}, True)})


# ------------------------------------------------------------------ prises USB et prise casque
def usb_a():
    """USB-A : coquille d'acier de 13,2 x 5,8, langue bleue, embase noire."""
    l, h = 13.2, 5.8; e = lambda k, q: tole(anneau(l + 3.0, h + 3.0, .8, k), [anneau(l, h, .4, k)], .8, .25, 0, "noir_satin", z=.8, haut=q); m = lambda k: coussin(l, h, .4, [(0, .42), (.45, .42), (.45, -5.8)], k, "acier", dessus=False); f = puits(anneau(l - .9, h - .9, .4, 2), -5.8, -6.2, "fond_joint"); g = lambda: dep(coussin(11.0, 2.2, .4, [(0, -6.0), (0, -.7), (.15, -.5)], 2, "bleu_usb"), 0, .9)
    return Famille(("usb_a",), {"FIXE": e(2, False) + m(2) + f + g()}, {"FIXE": e(6, True) + coussin(l, h, .4, [(-.02, .5), (.1, .58), (.4, .52), (.45, .4), (.45, -6.0)], 6, "acier", dessus=False) + f + g()})


def usb_c():
    """USB-C : fente a bouts ronds de 9,0 x 3,3, languette noire."""
    l, h = 9.0, 3.3; f = lambda k, q: tole(anneau(l + 7.2, h + 5.5, .8, 2 if not q else 6), [PL.coupe(anneau(l, h, h / 2 - .01, k))], .8, .25, 0, "noir_satin", z=.8, haut=q) + puits(anneau(l, h, h / 2 - .01, k), 0, -5.5, "acier") + coussin(6.8, .8, .2, [(0, -5.4), (0, -.4)], 2, "noir_satin")
    return Famille(("usb_c",), {"FIXE": f(4, False)}, {"FIXE": f(12, True)})


def casque():
    """Prise casque ronde (Lemo) au fond de son creux : bague noire brillante de 17,2 mm, coeur beige de 6,6 mm a cinq broches dorees, en retrait [M, photos D et E]."""
    def f(n, h):
        pr = [(8.6, 0), (8.6, 3.9), (8.1, 4.8), (7.1, 5.1), (6.2, 4.8), (5.8, 4.0), (5.7, .8)] if not h else [(8.6, 0)] + arrondi(8.6, 3.5, 7.0, 5.1, 8) + [(6.6, 5.04), (6.2, 4.82), (5.92, 4.45), (5.8, 4.0), (5.7, 3.2), (5.7, .8)]
        p = tour(pr, n, "noir_brillant", dessus=False) + tour([(5.7, .8), (3.3, .8)], n, "fond_joint", dessus=False) + tour([(3.3, .8), (3.3, 2.1), (3.05, 2.3)], n, "isolant")
        for i in range(5): a = 2 * PI * i / 5 + .2; p = p + dep(tour([(.42, 2.3), (.42, 2.75), (.2, 2.95)], 8 if not h else 16, "laiton"), 1.95 * math.cos(a), 1.95 * math.sin(a))
        return p
    return Famille(("casque",), {"FIXE": f(36, False)}, {"FIXE": f(96, True)})


# ------------------------------------------------------------------ visserie de la bibliotheque, avec une forme basse plus ronde (la planche se regarde de pres)
def vis_six(d, cle, fin):
    """Vis bombee a six pans creux : forme haute de l'atelier, forme basse a 16 cotes."""
    f = P.vis_bombee(d, cle=cle, fin=fin); h, s = 1.65, 1.15; R = d / 2; Rs = (R * R + h * h) / (2 * h); z = lambda r: math.sqrt(Rs * Rs - r * r) - (Rs - s); r0 = math.sqrt(Rs * Rs - (Rs - s) ** 2)
    return Famille(("vis_six", d, cle, fin), {"FIXE": tour([(r0, 0), (r0 * .84, z(r0 * .84)), (r0 * .52, z(r0 * .52))], 16, fin)}, f.haut)


def vis_plate(d, depasse=.12, fin="acier_zingue"):
    """Vis cruciforme fraisee : forme haute de l'atelier, forme basse a 24 cotes."""
    f = P.vis_fraisee(d, depasse, fin); return Famille(("vis_plate", d, depasse, fin), {"FIXE": tour([(d / 2, 0), (d / 2 - .28, depasse)], 24, fin)}, f.haut)
