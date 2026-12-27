# -*- coding: utf-8 -*-
"""pieces.py : familles repetees du poste, en forme haute et basse, avec leurs coordonnees de texture (1 unite = 1 mm).

Repere local en mm : X a droite, Y en haut, Z vers celui qui regarde ; Z = 0 sur la tole. Chaque fonction rend une Famille ;
famille.pose("SUP_004", plan.M(u, v)) cree les objets BAS et HAUT, partage les mailles entre exemplaires et note le mouvement.
Cotes : faits_photos ch. 5, faits_cotes ch. 3 a 5, photos 02c, 02d, 03e, 07a [M] ; le reste est estime [E]."""
import math
import numpy as np
from atelier import *
from geo import Piece, somme, extrusion, cercle, rot, tra, aire
from formes import rect, rentre, adouci

MOUVEMENTS, VOYANTS = [], []; _CACHE = {}


def segs(r, ecart=.12, mini=8, pas=4):
    """Nombre de cotes d'un rond de rayon r (mm) pour rester a moins de ecart mm du vrai cercle."""
    return max(mini, int(math.ceil(math.pi / math.acos(max(0.0, 1 - ecart / max(r, ecart * 1.01))) / pas - 1e-9) * pas))


# ------------------------------------------------------------------ surfaces
def bouche(n, dep=0, sens=1):
    """Disque ferme par des quadrangles (n pair) : liste de faces sur l'anneau de sommets dep .. dep + n - 1."""
    F = [(dep + n - 1 - i, dep + i, dep + i + 1, dep + n - 2 - i) for i in range(n // 2 - 1)]; return F if sens > 0 else [tuple(reversed(f)) for f in F]


def tour(prof, n, fin="noir_satin", fins=None, dessus=True, dessous=False, a0=None, rayon=None):
    """Revolution autour de Z. prof : [(r, z)] de la base (dehors) vers le sommet (axe). dessus : ferme le dernier anneau. fins : une finition par bande.
    rayon : fonction (angle en radians, bande i, r) -> r, pour les moletages et les pans. Un ilot par suite de bandes de meme genre, deplie a longueur vraie."""
    P = [(float(r), float(z)) for r, z in prof]; k = len(P); a0 = (180 / n if a0 is None else a0) * RAD; T = a0 + 2 * math.pi * np.arange(n + 1) / n; p = Piece(); V = []
    for i, (r, z) in enumerate(P):
        for t in T[:-1]: q = rayon(t, i, r) if rayon else r; V.append((q * math.cos(t), q * math.sin(t), z))
    d = [(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(k - 1)]; L = [math.hypot(*x) for x in d]; g = ["d" if abs(a) >= .95 * abs(b) else "c" for a, b in d]; F, U, M = [], [], []; i = 0; dec = 0.0
    R_ = lambda i, j: math.hypot(V[i * n + j % n][0], V[i * n + j % n][1])
    while i < k - 1:
        j = i
        while j + 1 < k - 1 and g[j + 1] == g[i] and (g[i] == "c" or (d[j + 1][0] < 0) == (d[i][0] < 0)): j += 1
        lot = range(i, j + 1)
        if g[i] == "c":
            Rm = max(max(P[q][0], P[q + 1][0]) for q in lot); y = 0.0
            for q in lot:
                for s in range(n): F.append((q * n + s, q * n + (s + 1) % n, (q + 1) * n + (s + 1) % n, (q + 1) * n + s)); x0, x1 = (T[s] - a0) * Rm + dec, (T[s + 1] - a0) * Rm + dec; U.append([(x0, y), (x1, y), (x1, y + L[q]), (x0, y + L[q])]); M.append(fins[q] if fins else fin)
                y += L[q]
            dec += 2 * math.pi * Rm + 5
        else:
            entre = d[i][0] < 0; ro = {}                 # vers l'axe : la face regarde vers le haut
            if entre:
                ro[j + 1] = P[j + 1][0]
                for q in reversed(lot): ro[q] = ro[q + 1] + L[q]
            else:
                ro[i] = P[i][0]
                for q in lot: ro[q + 1] = ro[q] + L[q]
            Rm = max(ro.values()); sg = 1 if entre else -1; dec += Rm; c = lambda q, s: (dec + sg * ro[q] * math.cos(T[s]), ro[q] * math.sin(T[s]))
            for q in lot:
                for s in range(n): F.append((q * n + s, q * n + (s + 1) % n, (q + 1) * n + (s + 1) % n, (q + 1) * n + s)); U.append([c(q, s), c(q, s + 1), c(q + 1, s + 1), c(q + 1, s)]); M.append(fins[q] if fins else fin)
            if j == k - 2 and dessus and entre:
                for f in bouche(n, (k - 1) * n): F.append(f); U.append([c(k - 1, s - (k - 1) * n) for s in f]); M.append(fins[-1] if fins else fin)
                dessus = False
            dec += Rm + 5
        i = j + 1
    for ok, b, sg in ((dessus, k - 1, 1), (dessous, 0, -1)):
        if ok:
            r = P[b][0]; dec += r
            for f in bouche(n, b * n, sg): F.append(f); U.append([(dec + sg * V[s][0], V[s][1]) for s in f]); M.append((fins[-1] if sg > 0 else fins[0]) if fins else fin)
            dec += r + 5
    return p.ajoute(V, F, U, M)


def champ(r, f, n=96, m=28, fin="noir_satin", fins=None, z=0.0):
    """Disque de rayon r dont la hauteur suit f(x, y) (tableaux) : empreintes de vis, dessus creux. Forme haute seulement. fins : fonction (x, y) -> finition."""
    T = 2 * np.pi * np.arange(n) / n; X = np.concatenate([[0]] + [r * k / m * np.cos(T) for k in range(1, m + 1)]); Y = np.concatenate([[0]] + [r * k / m * np.sin(T) for k in range(1, m + 1)]); Z = z + f(X, Y); F = [(0, 1 + s, 1 + (s + 1) % n) for s in range(n)]; I = lambda k, s: 1 + (k - 1) * n + s % n
    for k in range(1, m): F += [(I(k, s), I(k + 1, s), I(k + 1, s + 1), I(k, s + 1)) for s in range(n)]
    V = np.stack([X, Y, Z], 1); return Piece().ajoute(V, F, [[(X[i], Y[i]) for i in g] for g in F], fin if fins is None else [fins(*V[list(g)].mean(0)[:2]) for g in F])


def coussin(l, h, r, prof, k=4, fin="noir_satin", fin_cote=None, dessus=True, cx=0.0, cy=0.0, bombe=None):
    """Volume a base rectangulaire arrondie. prof : [(retrait, z)] du pied vers le dessus. k : pans par coin (pair). bombe : f(x, y) ajoutee a la hauteur du dessus, avec un maillage fin (forme haute)."""
    def anneau(d):
        q = max(r - d, 1e-3); a, b = l / 2 - d - q, h / 2 - d - q; return [(cx + sx * a + q * math.cos(t), cy + sy * b + q * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(t0 + 90 * np.arange(k + 1) / k)]
    A = [anneau(d) for d, _ in prof]; n = len(A[0]); V = [(x, y, z) for q, (_, z) in zip(A, prof) for x, y in q]; F, U, M = [], [], []; fc = fin_cote or fin; Lz = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(prof, prof[1:])])]; C = A[0]; S = np.r_[0, np.cumsum([math.dist(C[i], C[(i + 1) % n]) for i in range(n)])]
    plat = [abs(prof[i + 1][0] - prof[i][0]) >= .95 * abs(prof[i + 1][1] - prof[i][1]) for i in range(len(prof) - 1)]; m = len(prof) - 1; haut_ = m
    while haut_ > 0 and plat[haut_ - 1]: haut_ -= 1      # les bandes couchees du haut restent avec le dessus
    long_ = S[-1] > 130; mi = n // 2; dv = Lz[haut_] + 3
    for i in range(haut_):
        for s in range(n):
            t = (s + 1) % n; b = long_ and s >= mi; o = S[mi] if b else 0; y = dv if b else 0; x0, x1 = 400 + S[s] - o, 400 + S[s + 1] - o; F.append((i * n + s, i * n + t, (i + 1) * n + t, (i + 1) * n + s)); U.append([(x0, y + Lz[i]), (x1, y + Lz[i]), (x1, y + Lz[i + 1]), (x0, y + Lz[i + 1])]); M.append(fc)
    ec = [sum(Lz[j + 1] - Lz[j] - abs(prof[j + 1][0] - prof[j][0]) for j in range(i, m)) for i in range(m + 1)]; O = [anneau(prof[i][0] - ec[i]) if i >= haut_ else None for i in range(m + 1)]
    for i in range(haut_, m):
        for s in range(n): t = (s + 1) % n; F.append((i * n + s, i * n + t, (i + 1) * n + t, (i + 1) * n + s)); U.append([O[i][s], O[i][t], O[i + 1][t], O[i + 1][s]]); M.append(fin)
    p = Piece()
    if dessus and bombe is None:
        q = max(r - prof[-1][0], 1e-3); a, b = l / 2 - prof[-1][0] - q, h / 2 - prof[-1][0] - q; o = m * n; c = len(V); z = prof[-1][1]; V += [(cx + a, cy + b, z), (cx - a, cy + b, z), (cx - a, cy - b, z), (cx + a, cy - b, z)]; e = k + 1; G = []
        for j in range(4):
            for s in range(0, k, 2): G.append((o + j * e + s, o + j * e + s + 1, o + j * e + s + 2, c + j))
            G.append((o + j * e + k, o + ((j + 1) % 4) * e, c + (j + 1) % 4, c + j))
        G.append((c, c + 1, c + 2, c + 3)); F += G; U += [[V[i][:2] for i in g] for g in G]; M += [fin] * len(G)
    elif dessus:
        w = 16; o = m * n; z = prof[-1][1]; B = np.array(A[-1]); ce = np.array([cx, cy]); prec = [o + s for s in range(n)]
        for j in range(1, w + 1):
            if j == w: X = ce[None]; ids = [len(V)] * n
            else: X = ce + (B - ce) * (1 - j / w); ids = [len(V) + s for s in range(n)]
            V += [(x, y, z + float(bombe(x, y))) for x, y in X]
            for s in range(n):
                t = (s + 1) % n; f = (prec[s], prec[t], ids[t], ids[s]) if j < w else (prec[s], prec[t], ids[s]); F.append(f); U.append([V[i][:2] for i in f]); M.append(fin)
            prec = ids
    return p.ajoute(V, F, U, M)


def nappe(G, fin="noir_satin", boucle=False, dec=0.0, bouts=(False, False)):
    """Surface en quadrangles par une grille de points G[m][n] (mm). La normale est (sens n) x (sens m). boucle : la section n se referme. bouts : ferme le premier et le dernier rang (n pair)."""
    G = np.asarray(G, float); m, n = G.shape[:2]; c = n if boucle else n - 1; H = np.concatenate([G, G[:, :1]], 1) if boucle else G; du = np.linalg.norm(np.diff(H, axis=1), axis=2); u = np.concatenate([np.zeros((m, 1)), np.cumsum(du, 1)], 1); u = u - u[:, -1:] / 2; dv = np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1); v = np.r_[0, np.cumsum(dv)]; F, U = [], []
    for i in range(m - 1):
        for j in range(c): t = (j + 1) % n; F.append((i * n + j, i * n + t, (i + 1) * n + t, (i + 1) * n + j)); U.append([(dec + u[i, j], v[i]), (dec + u[i, j + 1], v[i]), (dec + u[i + 1, j + 1], v[i + 1]), (dec + u[i + 1, j], v[i + 1])])
    for b, i, s in ((bouts[0], 0, -1), (bouts[1], m - 1, 1)):
        if b:
            Q = G[i]; o = Q.mean(0); e1 = Q[1] - Q[0]; e1 /= np.linalg.norm(e1) + 1e-12; nn = np.zeros(3)
            for j in range(n): nn += np.cross(Q[j] - o, Q[(j + 1) % n] - o)
            nn = nn / (np.linalg.norm(nn) + 1e-12); e2 = np.cross(nn, e1); W = [((q - o) @ e1 * s + dec + 300 + 100 * s, (q - o) @ e2) for q in Q]
            for f in bouche(n, 0, s): F.append(tuple(i * n + a for a in f)); U.append([W[a] for a in f])
    return Piece().ajoute(G.reshape(-1, 3), F, U, fin)


def arrondi(r0, z0, r1, z1, n=5):
    """Quart de rond du pied (r0, z0) au sommet (r1, z1), r1 < r0 : liste de (r, z)."""
    return [(r1 + (r0 - r1) * math.cos(t), z0 + (z1 - z0) * math.sin(t)) for t in np.linspace(0, math.pi / 2, n + 1)]


def six(plat):
    """rayon(angle) d'un six pans de cote plat, angles vifs aux multiples de 60 degres."""
    return lambda t: plat / 2 / math.cos(((t + math.pi / 6) % (math.pi / 3)) - math.pi / 6)


# ------------------------------------------------------------------ une famille et sa pose
class Famille:
    """bas, haut : dict partie -> Piece, parties "FIXE" et "MOBILE" (ou plusieurs mobiles) ; lum : dict couleur -> Piece (forme basse seulement).
    mouv : dict partie -> (genre, axe local, pivot local mm, positions, rappel)."""

    def __init__(self, cle, bas, haut, lum=None, mouv=None):
        self.cle, self.bas, self.haut, self.lum, self.mouv = cle, bas, haut, lum or {}, mouv or {}

    def tris(self):
        return {k: sum(len(f) - 2 for f in p.f) for k, p in list(self.bas.items()) + [("LUM_" + c, q) for c, q in self.lum.items()]}

    def pose(self, code, M, positions=None, noms=None, densite=1.0, cellule=None, haute=True):
        """Cree les objets. code : nom du noeud mobile (ou de la piece entiere si rien ne bouge). positions : remplace les positions par defaut, {"OFF": -15.5, ...}.
        noms : renomme des parties, {"MOBILE2": "CEN_025_INT"}. cellule : dict couleur -> cellule de l'atlas CKP_VOYANTS. Rend le dict partie -> objet bas."""
        M = np.asarray(M, float); out = {}
        for part, p in list(self.bas.items()) + [("LUM_" + c, q) for c, q in self.lum.items()]:
            seul = len(self.bas) == 1 and part == "FIXE"; nom = (noms or {}).get(part) or (code if part == "MOBILE" or seul else code + "_" + part); mv = self.mouv.get(part); pv = np.array(mv[2] if mv else (0, 0, 0), float); Mp = M @ tra(*pv); cb = (self.cle, part)
            if cb in _CACHE and _CACHE[cb][0].name in bpy.data.objects:
                b, h = _CACHE[cb]; o = instance(b, nom, Mp, "BAS"); hh = instance(h, nom + "__H", Mp, "HAUT") if h and haute else None
                if hh: hh["copie"] = 1
                o["copie"] = 1
            else:
                o = objet(p.T(tra(*-pv)), nom, Mp, "BAS"); ponderees(o); hp = self.haut.get(part); hh = objet(hp.T(tra(*-pv)), nom + "__H", Mp, "HAUT") if hp is not None else None; _CACHE[cb] = (o, hh); o["famille"] = str(self.cle)[:60]
                if densite != 1.0: o["densite"] = densite
            out[part] = o
            if part.startswith("LUM_"): c = part[4:]; o["cellule"] = (cellule or {}).get(c, c); VOYANTS.append(dict(noeud=nom, couleur=c, cellule=o["cellule"]))
            if mv:
                g, axe, _, pos, rap = mv; a = M[:3, :3] @ np.array(axe, float); a /= np.linalg.norm(a); pH = (M @ np.r_[pv, 1])[:3]; MOUVEMENTS.append(dict(noeud=nom, genre=g, axe=[round(float(x), 6) for x in a], pivot=[round(float(x), 5) for x in pH], positions=dict(positions or pos), rappel=bool(rap)))
        return out


def note_mouvement(noeud, genre, axe, pivot, positions, rappel=False):
    """Pour une piece propre a la zone : axe et pivot dans H (pouces)."""
    a = np.asarray(axe, float); a = a / np.linalg.norm(a); MOUVEMENTS.append(dict(noeud=noeud, genre=genre, axe=[round(float(x), 6) for x in a], pivot=[round(float(x), 5) for x in pivot], positions=positions, rappel=bool(rappel)))


def attache(enfant, parent):
    """enfant (objet ou nom) est porte par le noeud parent et bouge avec lui : bouton de volant, capot, gachette sur sa manette."""
    o = enfant if hasattr(enfant, "data") else bpy.data.objects[enfant]; o["attache"] = parent if isinstance(parent, str) else parent.name; return o


def ecrit_mouvements(zone):
    """Un meme noeud peut avoir plusieurs mouvements (volant : translation et rotation)."""
    import atelier as _A; f = os.path.join(_A.dossier(zone, "sortie"), "mouvements.json"); u = {(m["noeud"], m["genre"], tuple(m["axe"])): m for m in MOUVEMENTS}
    for m in u.values():
        o = bpy.data.objects.get(m["noeud"]); a = o and (o.get("attache") or (o.parent and o.parent.name))
        if a: m["attache"] = a
    ecrit_json(f, list(u.values())); print(len(u), "mouvements ->", f); return f


# ------------------------------------------------------------------ visserie
def vis_bombee(d=5.7, h=1.65, cle=2.0, depasse=1.15, fin="bronze_noirci"):
    """Vis a tete bombee, six pans creux (petites plaques). depasse : ce qui sort de la tole ; le reste est dans le lamage (voir lamage)."""
    R = d / 2; Rs = (R * R + h * h) / (2 * h); z = lambda r: math.sqrt(Rs * Rs - r * r) - (Rs - h) - (h - depasse); r0 = math.sqrt(max(0, Rs * Rs - (Rs - depasse) ** 2)); n = 10
    bas = tour([(r0, 0), (r0 * .80, z(r0 * .80)), (r0 * .46, z(r0 * .46))], n, fin); hx = six(cle); prof = [(r, z(r)) for r in np.linspace(R, cle * .66, 14)]; m = 72
    haut = tour(prof, m, fin, dessus=False, a0=0) + tour([(cle * .66, z(cle * .66)), (1, z(cle * .66) - .06), (1, z(cle * .66) - 1.05), (.30, z(cle * .66) - 1.15)], m, fin, a0=0, rayon=lambda t, i, r: r if i in (0, 3) else hx(t)); return Famille(("vis_bombee", d, h, cle, depasse, fin), {"FIXE": bas}, {"FIXE": haut})


def lamage(d=7.0, prof=.9, n=48):
    """Outil a retrancher de la forme HAUTE d'une tole (atelier.decoupe) la ou se loge une vis bombee."""
    return tour([(d / 2 - .01, -prof), (d / 2, .4)], n, "planche", dessus=True, dessous=True)


def _croix(x, y, l, e, p):
    a = np.maximum(np.abs(x), np.abs(y)); b = np.minimum(np.abs(x), np.abs(y)); bras = np.clip((e / 2 + .10 - b) / .20, 0, 1); fond = np.clip((l / 2 - a) / (l / 2 * .62), 0, 1); coeur = np.clip((e * .95 - a - b * .4) / .35, 0, 1); return -p * np.maximum(bras * fond, coeur * .98)


def vis_fraisee(d=7.5, depasse=.12, fin="acier_zingue"):
    """Vis cruciforme fraisee (grandes plaques). Affleure la tole."""
    R = d / 2; n = 14; bas = tour([(R, 0), (R - .28, depasse)], n, fin); f = lambda x, y: depasse + _croix(x, y, d * .56, d * .155, d * .21); return Famille(("vis_fraisee", d, depasse, fin), {"FIXE": bas}, {"FIXE": champ(R - .22, f, 120, 40, fin) + tour([(R + .08, -.10), (R, 0), (R - .22, depasse)], 72, fin, dessus=False)})


# ------------------------------------------------------------------ poussoirs, voyants
def poussoir_rond(d=10.5, pastille=7.3, saillie=1.5, course=.9, couleurs=("BLANC", "BLEU", "VERT"), fin_pastille="blanc_poussoir"):
    """Poussoir lumineux rond : bague noire, anneau lumineux de 0,75 mm, pastille blanche. LUM_<couleur> : l'anneau allume, a montrer ou cacher."""
    R, r = d / 2, pastille / 2; n = segs(R, .070); m = segs(r, .078); a = R - .78; z = 1.0; jeu = r + .16
    fixe = tour([(R, 0), (R, z - .22), (R - .24, z), (jeu, z), (jeu, .02)], n, "noir_satin", dessus=False); mob = tour([(r, .02), (r, saillie - .24), (r - .30, saillie)], m, fin_pastille)
    hf = tour([(R, -.3)] + arrondi(R, z - .25, R - .25, z, 5), 96, "anneau_blanc", dessus=False) + tour([(R - .25, z), (a, z)], 96, "anneau_blanc", dessus=False) + tour([(a, z), (a - .06, z - .10), (jeu + .12, z - .10), (jeu, z - .22), (jeu, z - 1.8)], 96, "noir_satin", dessus=False)
    hm = tour([(r, -.6)] + arrondi(r, saillie - .34, r - .36, saillie, 6), 72, fin_pastille, dessus=False) + champ(r - .36, lambda x, y: saillie - .05 * (1 - (x * x + y * y) / (r - .36) ** 2), 72, 10, fin_pastille); lum = {}
    for i, c in enumerate(couleurs): lum[c] = tour([(R - .06, z + .03 + .015 * i), (a, z + .03 + .015 * i)], n, "CKP_VOYANTS", dessus=False)
    return Famille(("poussoir_rond", d, pastille, saillie, course, tuple(couleurs), fin_pastille), {"FIXE": fixe, "MOBILE": mob}, {"FIXE": hf, "MOBILE": hm}, lum, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"RELACHE": 0, "APPUYE": -course}, True)})


def _disque_uv(p):
    """Coordonnees 0..1 d'une face lumineuse vue de face : la cellule entiere de l'atlas CKP_VOYANTS."""
    X = p.v[:, :2]; a, b = X.min(0), X.max(0); p.uv = [[tuple((p.v[i, :2] - a) / (b - a)) for i in f] for f in p.f]; return p


def voyant_rond(d=10.0, saillie=1.6, couleur="VERT", eteint="verre_vert", lettre=None):
    """Voyant rond : bague noire et lentille un peu bombee. LUM_<couleur> : la lentille allumee (cellule de l'atlas, avec sa lettre s'il y en a une)."""
    R = d / 2; n = segs(R, .070); z = .9; r = R - .75; b = lambda q, x=0.0: z + x + (saillie - z) * (1 - (q / r) ** 2); fixe = tour([(R, 0), (R, z - .2), (R - .25, z), (r, z)], n, "noir_satin", dessus=False) + tour([(r, b(r)), (r * .62, b(r * .62)), (r * .3, b(r * .3))], n, eteint)
    haut = tour([(R, -.3)] + arrondi(R, z - .3, R - .3, z, 5) + [(r + .06, z), (r, z - .12)], 96, "noir_satin", dessus=False) + champ(r, lambda x, y: b(np.hypot(x, y)), 96, 14, eteint); l = tour([(r, b(r, .05)), (r * .62, b(r * .62, .05)), (r * .3, b(r * .3, .05))], n, "CKP_VOYANTS")
    return Famille(("voyant_rond", d, saillie, couleur, eteint), {"FIXE": fixe}, {"FIXE": haut}, {couleur: _disque_uv(l)})


def voyant_rect(l=22.4, h=16.8, saillie=11.0, r=1.0, couleur="ROUGE", eteint="verre_rouge", course=0.0, cadre=1.2):
    """Voyant ou poussoir lumineux rectangulaire (MASTER, GEAR UNSAFE, LVL). course > 0 : la face s'enfonce."""
    z = min(1.2, saillie * .5); fixe = coussin(l, h, r, [(0, 0), (0, z - .25), (.25, z), (cadre, z), (cadre, z - .9)], 2, "noir_satin", dessus=False); L, H = l - 2 * cadre - .3, h - 2 * cadre - .3; rr = max(.4, r - cadre * .5); mob = coussin(L, H, rr, [(0, z - .9), (0, saillie - .35), (.35, saillie)], 2, eteint)
    hf = coussin(l, h, r, [(0, -.3)] + [(.3 - a, b) for a, b in [(q[0], q[1]) for q in arrondi(.3, z - .3, 0, z, 5)]] + [(cadre - .08, z), (cadre, z - .1), (cadre, z - 1)], 8, "noir_satin", dessus=False); hm = coussin(L, H, rr, [(0, z - 1)] + [(.4 - a, b) for a, b in arrondi(.4, saillie - .4, 0, saillie, 5)], 8, eteint, bombe=lambda x, y: .0); s = saillie + .05
    lum = coussin(L - .7, H - .7, max(.2, rr - .3), [(0, s)], 2, "CKP_VOYANTS"); mv = {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"RELACHE": 0, "APPUYE": -course}, True)} if course else {}; b, H_ = ({"FIXE": fixe, "MOBILE": mob}, {"FIXE": hf, "MOBILE": hm}) if course else ({"FIXE": fixe + mob}, {"FIXE": hf + hm})
    if course: mv["LUM_" + couleur] = mv["MOBILE"]
    return Famille(("voyant_rect", l, h, saillie, r, couleur, eteint, course, cadre), b, H_, {couleur: _disque_uv(lum)}, mv)


# ------------------------------------------------------------------ inverseurs
def inverseur_plat(l=15.3, h=21.4, saillie=6.0, angle=8.0, cadre=1.7, fin="noir_mat"):
    """Basculeur plat noir mat (PULSE, NAV, STROBE, CABIN, ACCESS, ELT) : touche creusee en V dans son cadre. Bascule autour de X ; positif = haut enfonce."""
    z = 1.5; ol, oh = l - 2 * cadre, h - 2 * cadre; fixe = coussin(l, h, 1.0, [(0, 0), (0, z - .3), (.3, z), (cadre, z), (cadre, z - 2.2)], 2, "noir_satin", dessus=False); hf = coussin(l, h, 1.0, [(0, -.3)] + [(.35 - a, b) for a, b in arrondi(.35, z - .35, 0, z, 5)] + [(cadre - .15, z), (cadre, z - .15), (cadre, z - 2.4)], 8, "noir_satin", dessus=False)
    w, y1 = ol / 2 - .22, oh / 2 - .42; zt = saillie - .7; zm = zt - 1.9; zb = z - 1.9; pz = z - .5

    def touche(c, col, seg):
        S = []
        for y, zz in col:
            e = [(-w, zb), (-w, zz - c)] + [(-w + c * (1 - math.cos(t)), zz - c * (1 - math.sin(t))) for t in np.linspace(0, math.pi / 2, seg + 1)[1:]]; S.append([(x, y, q) for x, q in e] + [(-x, y, q) for x, q in reversed(e)])
        return S
    c = .45; col = [(-y1, zt - c), (-y1 + c, zt), (-.9, zm), (.9, zm), (y1 - c, zt), (y1, zt - c)]; S = touche(c, col, 1); S = np.array(S)[:, ::-1]; mob = nappe(S, fin, bouts=(False, False)); B = Piece(); m = len(S[0])
    for i, sg in ((0, 1), (len(S) - 1, -1)):             # faces du bout, en quadrangles
        Q = S[i]; f = [(j, j + 1, m - 2 - j, m - 1 - j) for j in range(m // 2 - 1)]; f = [g if sg > 0 else tuple(reversed(g)) for g in f]; B.ajoute(Q, f, [[(Q[a][0] * sg + 60 * (2 + sg), Q[a][2]) for a in g] for g in f], fin)
    mob = mob + B; y = np.linspace(-1, 1, 61); prof = [(-y1, zb + .2)] + [(-y1 + .5 - .5 * math.cos(t), zt - .5 + .5 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)] + [(k * (y1 - .5), zm + (zt - zm) * (math.sqrt(k * k + .012) - math.sqrt(.012)) / (math.sqrt(1.012) - math.sqrt(.012))) for k in y[1:-1]] + [(y1 - .5 + .5 * math.sin(t), zt - .5 + .5 * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)] + [(y1, zb + .2)]
    H = np.array(touche(.5, prof, 6))[:, ::-1]; hm = nappe(H, fin)
    for i, sg in ((0, 1), (len(H) - 1, -1)):
        Q = H[i]; m = len(Q); f = [(j, j + 1, m - 2 - j, m - 1 - j) for j in range(m // 2 - 1)]; f = [g if sg > 0 else tuple(reversed(g)) for g in f]; hm = hm + Piece().ajoute(Q, f, [[(Q[a][0], Q[a][2]) for a in g] for g in f], fin)
    return Famille(("inverseur_plat", l, h, saillie, angle, cadre, fin), {"FIXE": fixe, "MOBILE": mob}, {"FIXE": hf, "MOBILE": hm}, None, {"MOBILE": ("rotation", (-1, 0, 0), (0, 0, pz), {"ON": angle, "OFF": -angle}, False)})


def ecrou(plat=14.0, h=2.6, canon=5.4, h_canon=4.2, trou=3.9, fin="noir_brillant"):
    """Ecrou six pans et canon filete d'un inverseur : (bas, haut)."""
    n = 12; Rc = plat / math.sqrt(3); hx = six(plat); ch = plat / 2 * .975; z = h_canon; bas = tour([(1, 0), (1, h * .78), (ch, h), (canon, h), (canon, z - .3), (canon - .3, z), (trou, z), (trou, z - 2.6)], n, fin, dessus=False, a0=0, rayon=lambda t, i, r: hx(t) if i < 2 else r)
    m = 144; t0 = lambda t, i, r: hx(t) if i < 2 else r; cone = lambda t: h - max(0.0, hx(t) - ch) * math.tan(math.radians(30)); p = Piece(); T = 2 * np.pi * np.arange(m) / m; V = []; prof = [lambda t: (hx(t), -.2), lambda t: (hx(t), cone(t)), lambda t: (min(hx(t), ch), h), lambda t: (canon + .25, h), lambda t: (canon + .02, h - .2)]
    for q in prof: V += [(q(t)[0] * math.cos(t), q(t)[0] * math.sin(t), q(t)[1]) for t in T]
    F = [(i * m + s, i * m + (s + 1) % m, (i + 1) * m + (s + 1) % m, (i + 1) * m + s) for i in range(len(prof) - 1) for s in range(m)]; p.ajoute(V, F, [[(V[a][0], V[a][1]) for a in f] for f in F], fin); fil = []; zz = h - .1
    while zz < z - .45: fil += [(canon, zz), (canon - .28, zz + .22)]; zz += .44      # filets du canon
    haut = p + tour(fil + [(canon, z - .35), (canon - .3, z), (trou + .15, z), (trou, z - .15), (trou, z - 2.8)], 96, fin, dessus=False); return bas, haut


LEVIERS = {                                              # profils (r, z) du pied au bout, forme basse ; finitions par bande
    "noir": ([(2.3, .30), (2.3, .42), (2.95, .52), (3.05, .84), (2.35, .97)], "noir_brillant", None), "bout_blanc": ([(2.2, .30), (2.2, .50), (2.65, .60), (2.65, .82), (2.0, .97)], "noir_brillant", "blanc_poussoir"),
    "ogive": ([(3.0, .22), (3.0, .40), (4.9, .44), (5.2, .50), (5.2, .78), (4.3, .92), (2.2, 1.0)], "alu_satine", None), "chrome": ([(2.3, .30), (2.3, .55), (3.3, .72), (3.35, .90), (2.4, .99)], "chrome", None)}


def inverseur_levier(longueur=18.0, style="noir", positions=None, angle=15.5, plat=14.0, fin_ecrou=None, manchon=False, trois=True):
    """Inverseur a levier rond avec son ecrou six pans. style : noir, bout_blanc, ogive (SOURCE, GENERATOR), chrome (AP / TRIMS). manchon : pied rouge orange.
    Tourne autour de X : positif = levier vers le haut. longueur : du plan de la tole au bout."""
    prof, fin, bout = LEVIERS[style]; fe = fin_ecrou or ("noir_brillant" if style in ("noir", "bout_blanc") else "acier_zingue"); b, h = ecrou(plat, fin=fe); L = longueur; pz = 1.0; n = 12 if style != "ogive" else 16; col = "noir_satin" if style == "ogive" else fin; P = [(r, L * z) for r, z in prof]; P = [(P[0][0], pz + .8)] + P; k = len(P) - 1; fins = [col if (style == "ogive" and i < 3) else fin for i in range(k)]
    if bout: fins[-1] = bout; fins[-2] = bout
    mob = tour(P, n, fins=fins); H = []                 # forme haute : memes points, lisses
    for i in range(len(P)):
        a, c = np.array(P[max(i - 1, 0)]), np.array(P[min(i + 1, k)]); q = np.array(P[i])
        if i in (0, k): H.append((tuple(q), i)); continue
        for t in (.0, .25, .5, .75, 1.0): u = q + (a - q) * .25, q + (c - q) * .25; H.append((tuple((1 - t) ** 2 * u[0] + 2 * t * (1 - t) * q + t * t * u[1]), i))
    r1, z1 = P[-1]; H += [((r1 * math.cos(t), z1 + r1 * .22 * math.sin(t)), k) for t in np.linspace(0, 1.45, 8)[1:]]; hp = [q for q, _ in H]; ff = [fins[min(max(H[i][1], H[i + 1][1]) - 1, k - 1)] for i in range(len(H) - 1)]; hm = tour(hp, 72, fins=ff)
    if manchon: s = [(4.0, pz + 1.0), (4.0, 4.9), (3.6, 5.4), (P[1][0] + .05, 5.4)]; mob = mob + tour(s, n, "orange_rouge", dessus=False); hm = hm + tour([(4.0, pz + 1.0)] + arrondi(4.0, 4.7, 3.3, 5.45, 5) + [(P[1][0], 5.45)], 72, "orange_rouge", dessus=False)
    pos = positions or ({"HAUT": angle, "MILIEU": 0, "BAS": -angle} if trois else {"HAUT": angle, "BAS": -angle}); return Famille(("inverseur_levier", longueur, style, plat, fe, manchon), {"FIXE": b, "MOBILE": mob}, {"FIXE": h, "MOBILE": hm}, None, {"MOBILE": ("rotation", (-1, 0, 0), (0, 0, pz), pos, False)})


def garde(l=13.8, h=32.4, saillie=10.0, ouvre=100.0, fin="rouge_garde", fenetre=(5.6, 3.0), platine=True):
    """Garde a charniere : capot en U qui bascule vers le haut (positif = ouvre), oreilles et platine. La charniere est en haut."""
    e = 1.0; yh, zh = h / 2 - 2.2, 4.2; y0 = -h / 2; w = l / 2; fw, fh = fenetre or (0, 0); Y = [y0, y0 + 2.4, y0 + 6.5, y0 + 6.5 + max(fh, 2.5), yh - 3.0, yh + 1.6]; Zt = [2.2, saillie * .80, saillie, saillie, saillie, saillie * .72]; Zb = [.9, .7, .7, .7, .7, 2.2]; X = [-w, -max(fw, 4) / 2, max(fw, 4) / 2, w]; ob = {}
    for q in ("bas", "haut"):
        V, F = [], []
        for y, zt, zb in zip(Y, Zt, Zb): V += [(-w, y, zb), (X[0], y, zt), (X[1], y, zt), (X[2], y, zt), (X[3], y, zt), (w, y, zb)]
        for i in range(len(Y) - 1):
            for j in range(5):
                if fenetre and i == 2 and j == 2: continue
                F.append((i * 6 + j + 1, i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + j + 1))
        F.append((0, 1, 2, 3)); F.append((0, 3, 4, 5))      # bout libre ferme
        me = bpy.data.meshes.new("g"); me.from_pydata([(a * .001, b * .001, c * .001) for a, b, c in V], [], F); o = bpy.data.objects.new("g", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = e * .001; m.offset = -1.0; m.use_even_offset = True; applique(o)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); biseaute(o, .35 if q == "bas" else .42, 1 if q == "bas" else 4, 28)
        for p in o.data.polygons: p.use_smooth = True
        o.data.uv_layers.new(name="UVMap"); deplie(o, 40); ob[q] = o
    P = {}
    for q, o in ob.items():
        me = o.data; C = _coins_piece(me); P[q] = Piece().ajoute(C[0], C[1], C[2], fin); geo.jette(o)
    ax = 1.1; oreille = lambda n, s: tour([(2.0, 0), (2.0, 1.2), (1.6, 1.5)], n, "noir_satin").T(cadre_local((s * (w + .25), yh, zh), (s, 0, 0))); fx, hf = Piece(), Piece()
    for s in (1, -1): fx = fx + oreille(12, s) + coussin(1.5, 4.0, .5, [(0, 0), (0, zh)], 2, "noir_satin", dessus=False, cx=s * (w + 1.0), cy=yh); hf = hf + oreille(48, s) + coussin(1.5, 4.0, .5, [(0, -.2), (0, zh)], 6, "noir_satin", dessus=False, cx=s * (w + 1.0), cy=yh)
    if platine:
        c = adouci([(-w - 1.2, -h * .30), (-w * .55, -h * .47), (w * .55, -h * .47), (w + 1.2, -h * .30), (w + 1.2, h * .47), (-w - 1.2, h * .47)], .8, 45); fx = fx + tole(c, [cercle(0, -2.0, 6.0, 16)], .8, .2, 0, "noir_satin", z=.8); hf = hf + tole(adouci([(-w - 1.2, -h * .30), (-w * .55, -h * .47), (w * .55, -h * .47), (w + 1.2, -h * .30), (w + 1.2, h * .47), (-w - 1.2, h * .47)], .8, 10), [cercle(0, -2.0, 6.0, 72)], 1.0, .25, 3, "noir_satin", z=.8, haut=True)
    return Famille(("garde", l, h, saillie, ouvre, fin, fenetre, platine), {"FIXE": fx, "MOBILE": P["bas"]}, {"FIXE": hf, "MOBILE": P["haut"]}, None, {"MOBILE": ("rotation", (-1, 0, 0), (0, yh, zh), {"FERMEE": 0, "OUVERTE": -ouvre}, False)})


def _coins_piece(me):
    """Maille Blender (m) -> sommets mm, faces, coordonnees de texture."""
    V = np.array([v.co[:] for v in me.vertices]) * 1000; u = me.uv_layers[0].data; return V, [tuple(p.vertices) for p in me.polygons], [[tuple(u[i].uv) for i in p.loop_indices] for p in me.polygons]


def cadre_local(o, z, x=(0, 1, 0)):
    """Matrice locale (mm -> mm) d'origine o et d'axe Z donne."""
    z = np.asarray(z, float) / np.linalg.norm(z); x = np.asarray(x, float) - np.dot(x, z) * z; x = x / np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, o; return M


# ------------------------------------------------------------------ boutons tournants
def _molete(R, h, jupe, n_cotes, prof_cote, fin, z0=0.0, dish=.3):
    """Forme haute d'un bouton cannele."""
    m = n_cotes * 10; s = lambda t: abs(math.cos(t * n_cotes / 2)) ** .8; P = ([(R + jupe, z0 - .2), (R + jupe, z0 + 1.0), (R + jupe - .25, z0 + 1.25), (R + .10, z0 + 1.45)] if jupe else [(R, z0 - .2)]) + [(R, z0 + 1.9), (R * .985, z0 + h * .5), (R * .97, z0 + h - 1.2)]; k = len(P); P += [(R * .97 - 1.0 + 1.0 * math.cos(t), z0 + h - 1.0 + 1.0 * math.sin(t)) for t in np.linspace(.0, math.pi / 2, 7)]; can = (4 if jupe else 1, k + 1)
    return tour(P, m, fin, dessus=False, a0=0, rayon=lambda t, i, r: r - prof_cote * s(t) if can[0] <= i <= can[1] else r) + champ(R * .97 - 1.0, lambda x, y: z0 + h - dish * np.clip(1 - (x * x + y * y) / (R * .97 - 1.6) ** 2, 0, 1), 72, 10, fin)


def bouton_molete(d=16.0, h=14.0, jupe=.8, cotes=30, trait=True, fin="noir_satin", positions=None, angle0=0.0, appui=0.0):
    """Bouton cannele a trait blanc (rotacteurs EXT LIGHTS, PANEL, FAN, TEMP, BARO). Le trait est vers le haut (Y) quand l'angle vaut 0 ; positif = sens horaire vu du pilote. angle0 : orientation du trait dans la maille."""
    R = d / 2; n = segs(R, .13); P = ([(R + jupe, .15), (R + jupe, 1.0), (R, 1.5)] if jupe else [(R, .15)]) + [(R * .97, h - .7), (R * .97 - .75, h)]; bas = tour(P, n, fin); haut = _molete(R, h, jupe, cotes, .32, fin)
    if trait:
        T = lambda z, y0, y1, w, dz: Piece().ajoute([(-w, y0, z), (w, y0, z), (w, y1, z), (-w, y1, z)], [(0, 1, 2, 3)], [[(-w, y0), (w, y0), (w, y1), (-w, y1)]], "serigraphie"); haut = haut + T(h + .02, R * .30, R * .97 - .55, .45, 0); y = R * .985 + .03; haut = haut + Piece().ajoute([(.45, y, 2.2), (-.45, y, 2.2), (-.45, y - .02, h - 1.0), (.45, y - .02, h - 1.0)], [(0, 1, 2, 3)], [[(0, 0), (.9, 0), (.9, h), (0, h)]], "serigraphie")
        haut = haut + Piece().ajoute([(.45, y - .02, h - 1.0), (-.45, y - .02, h - 1.0), (-.45, R * .97 - .55, h + .02), (.45, R * .97 - .55, h + .02)], [(0, 1, 2, 3)], [[(0, 0), (.9, 0), (.9, 1.4), (0, 1.4)]], "serigraphie")
    if angle0: Z = rot("Z", -angle0); haut = haut.T(Z)
    return Famille(("bouton_molete", d, h, jupe, cotes, trait, fin, angle0), {"MOBILE": bas}, {"MOBILE": haut}, None, {"MOBILE": ("rotation", (0, 0, -1), (0, 0, 0), positions or {"0": 0}, False)})


def bouton_double(d1=19.5, h1=9.0, d2=12.0, h2=10.0, cotes1=40, cotes2=28, fin="noir_satin"):
    """Bouton concentrique Garmin : EXT (couronne basse) et INT (bouton du dessus). Deux noeuds, qui tournent seuls."""
    R, r = d1 / 2, d2 / 2; n, m = segs(R, .13), segs(r, .13); ext = tour([(R, .15), (R * .97, h1 - .6), (R * .97 - .65, h1), (r - .4, h1)], n, fin, dessus=False); hx = [(R, -.2), (R, .5), (R * .985, h1 * .5), (R * .97, h1 - .9)]; hx += [(R * .97 - .8 + .8 * math.cos(t), h1 - .8 + .8 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 6)][1:] + [(r - .5, h1)]; s = lambda t: abs(math.cos(t * cotes1 / 2)) ** .8
    he = tour(hx, cotes1 * 10, fin, dessus=False, a0=0, rayon=lambda t, i, q: q - .30 * s(t) if 1 <= i <= 3 else q); int_ = tour([(r, h1 + .25), (r * .97, h1 + h2 - .55), (r * .97 - .6, h1 + h2)], m, fin); hi = _molete(r, h2, 0, cotes2, .28, fin, h1 + .3, .25)
    return Famille(("bouton_double", d1, h1, d2, h2, cotes1, cotes2, fin), {"EXT": ext, "INT": int_}, {"EXT": he, "INT": hi}, None, {"EXT": ("rotation", (0, 0, -1), (0, 0, 0), {"0": 0}, False), "INT": ("rotation", (0, 0, -1), (0, 0, 0), {"0": 0}, False)})


def bouton_simple(d=19.5, h=15.0, cotes=40, fin="noir_satin"):
    """Molette Garmin d'un seul tenant (HDG, CRS, ALT SEL du GMC 711 ; molette du MD302 avec d=15)."""
    R = d / 2; return Famille(("bouton_simple", d, h, cotes, fin), {"MOBILE": tour([(R, .15), (R * .96, h - .8), (R * .96 - .85, h)], segs(R, .13), fin)}, {"MOBILE": _molete(R, h, 0, cotes, .30, fin, 0, .45)}, None, {"MOBILE": ("rotation", (0, 0, -1), (0, 0, 0), {"0": 0}, False)})


# ------------------------------------------------------------------ touches, disjoncteurs, plaques
def touche(l=17.5, h=6.2, saillie=2.0, r=1.3, course=.8, creux=.22, fin="touche_garmin"):
    """Touche Garmin (12 touches d'ecran, touches du GMC 711 et des GTC) : coins arrondis, dessus un peu creux. Le symbole vient des gravures (noeud = la touche)."""
    bas = coussin(l, h, r, [(0, -.4), (0, saillie - .35), (.40, saillie)], 2, fin); H = h / 2; haut = coussin(l, h, r, [(0, -.5)] + [(.5 - a, b) for a, b in arrondi(.5, saillie - .5, 0, saillie, 6)], 10, fin, bombe=lambda x, y: -creux * max(0.0, 1 - (y / (H - .5)) ** 2))
    return Famille(("touche", l, h, saillie, r, course, creux, fin), {"MOBILE": bas}, {"MOBILE": haut}, None, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"RELACHE": 0, "APPUYE": -course}, True)})


def disjoncteur(collerette=None, d=7.6, saillie=9.0, tire=6.0):
    """Disjoncteur a tirer : ecrou, tete ronde plate (l'amperage vient des gravures, noeud = la tete). collerette : None ou une finition (rouge_collerette, bleu_collerette, blanc_collerette, vert_collerette)."""
    plat = 11.6; hx = six(plat); n = 12; r = d / 2; z1 = 2.6; fixe = tour([(1, 0), (1, z1 - .5), (plat / 2 * .96, z1), (r + .35, z1), (r + .35, z1 - 1.5)], n, "noir_satin", dessus=False, a0=0, rayon=lambda t, i, q: hx(t) if i < 2 else q)
    ch = plat / 2 * .96; T = lambda t, i, q: hx(t) if i < 2 else q; hf = tour([(1, -.2), (1, z1 - .45), (ch, z1 - .02), (r + .5, z1), (r + .35, z1 - .15), (r + .35, z1 - 1.8)], 120, "noir_satin", dessus=False, a0=0, rayon=T); s = saillie; col = collerette
    if col: rc = 6.0; mp = [(rc, z1 + .15), (rc, s - 2.6), (rc - .8, s - 1.7), (r - .2, s - 1.7), (r - .2, s - .3), (r - .5, s)]; mf = [col, col, col, "noir_satin", "noir_satin"]; hp = [(rc, z1 + .1)] + arrondi(rc, s - 2.6, rc - .9, s - 1.7, 5) + [(r + .1, s - 1.7), (r - .2, s - 1.9)] + arrondi(r - .2, s - .4, r - .6, s, 4); hf2 = [col] * (len(hp) - 7) + [col, "noir_satin"] + ["noir_satin"] * 4; hf2 = (hf2 + ["noir_satin"] * 20)[:len(hp) - 1]
    else: mp = [(r, z1 - 1.4), (r, s - .45), (r - .45, s)]; mf = ["tete_disj"] * 2; hp = [(r, z1 - 1.6), (r, s - 2.6), (r - .22, s - 2.4), (r - .22, s - 2.1), (r, s - 1.9)] + arrondi(r, s - .5, r - .5, s, 5); hf2 = ["tete_disj"] * (len(hp) - 1)
    return Famille(("disjoncteur", collerette, d, saillie, tire), {"FIXE": fixe, "MOBILE": tour(mp, n, fins=mf)}, {"FIXE": hf, "MOBILE": tour(hp, 72, fins=hf2)}, None, {"MOBILE": ("translation", (0, 0, 1), (0, 0, 0), {"ENFONCE": 0, "TIRE": tire}, False)})


def plaque(l, h, r=5.0, e=1.6, ch=.4, fin="planche", trous=(), z=0.0, vis=None, marge_vis=6.0, pas=22.0):
    """Plaque rapportee aux coins arrondis, face avant a z + e. trous : contours en mm. Rend (Famille, liste des places de vis (x, y)). Les gravures se posent avec gravures.Lot."""
    c = lambda pa: rect(l, h, r, pas=pa); bas = tole(c(22.5), trous, e, ch, pas, fin, z=z + e); haut = tole(c(6), trous, e + .3, ch * 1.2, pas / 2, fin, z=z + e, haut=True); m = marge_vis; pv = [(sx * (l / 2 - m), sy * (h / 2 - m)) for sx in (-1, 1) for sy in (-1, 1)] if vis else []; return Famille(("plaque", l, h, r, e, ch, fin, len(trous), z), {"FIXE": bas}, {"FIXE": haut}), pv


FAMILLES = dict(vis_bombee=vis_bombee, vis_fraisee=vis_fraisee, poussoir_rond=poussoir_rond, voyant_rond=voyant_rond, voyant_rect=voyant_rect, inverseur_plat=inverseur_plat, inverseur_levier=inverseur_levier, garde=garde, bouton_molete=bouton_molete, bouton_double=bouton_double, bouton_simple=bouton_simple, touche=touche, disjoncteur=disjoncteur)
