# -*- coding: utf-8 -*-
"""Textures finales MSFS 2024 du moteur, de son entourage et du capot, a partir des cartes cuites par cuire_moteur.py.
python peindre_moteur.py <dossier de travail> <dossier texture> [lettres MNIKGW]     (numpy, pillow, scipy)

Trois images par jeu : ALBD (sRGB), COMP (rouge occlusion, vert rugosite, bleu metal), NORM (DirectX), chacune avec son .png.xml.
Le capot recoit la livree du demonstrateur, tracee en pouces d'apres la photo officielle ; variante texture.BLANC_NEUTRE."""
import sys, os, ast, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ND

Image.MAX_IMAGE_PIXELS = None
if __name__ == "__main__":
    T, SORTIE = sys.argv[1], sys.argv[2]; LETTRES = sys.argv[3] if len(sys.argv) > 3 else "MNIKGW"
    BLANC = os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".BLANC_NEUTRE")
JEUX = dict(M=("moteur", "TBM960_MOTEUR"), N=("entourage", "TBM960_ALENTOUR"), I=("capot_int", "TBM960_CAPOT_INT"), K=("capot", "TBM960_CAPOT"))
XML = dict(ALBD="<BitmapSlot>MTL_BITMAP_DECAL0</BitmapSlot>", COMP="<BitmapSlot>MTL_BITMAP_METAL_ROUGH_AO</BitmapSlot><ForceNoAlpha>true</ForceNoAlpha>", NORM="<BitmapSlot>MTL_BITMAP_NORMAL</BitmapSlot>")


def srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)


def lineaire(x):
    x = np.asarray(x, np.float32); return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)


def bruit(h, w, py, px, octaves=4, graine=0, gain=.55):
    """Bruit lisse centre reduit ; py, px : taille du plus grand motif en pixels."""
    rng = np.random.default_rng(graine); out = np.zeros((h, w), np.float32); a = 1.0
    for _ in range(octaves):
        g = rng.random((int(h / py) + 4, int(w / px) + 4), dtype=np.float32)
        z = np.asarray(Image.fromarray(g).resize((int(g.shape[1] * px) + 1, int(g.shape[0] * py) + 1), Image.BICUBIC), np.float32)
        out += a * z[int(py):int(py) + h, int(px):int(px) + w]; a *= gain; py = max(1.0, py / 2); px = max(1.0, px / 2)
    return (out - out.mean()) / out.std()


# ------------------------------------------------------------------ fichiers : ligne 0 en haut, comme dans les images
def cote(nom, fichier="pieces_capot.py"):
    """Lit une liste de cotes dans un script de geometrie, sans le charger : il demande Blender."""
    for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fichier), encoding="utf-8"):
        if l.startswith(nom + " = "):
            return ast.literal_eval(l[len(nom) + 3:].split("#")[0].strip())
    raise KeyError(nom)


def lis(nom, mode="RGB"):
    return np.asarray(Image.open(os.path.join(T, nom + ".png")).convert(mode), np.float32) / 255


def comble(nom):
    """Pixel cuit le plus proche de chaque pixel vide. Le fond noir entre les ilots prend la teinte de son voisin : les versions reduites
    de l'image (mip-maps), vues de loin, ne noircissent pas les bords des pieces."""
    vide = lis(nom + "_couleur").sum(2) == 0; print("   fond comble : %.0f %% de l'image" % (100 * vide.mean())); return tuple(ND.distance_transform_edt(vide, return_distances=False, return_indices=True))


def ecris(a, nom, sorte, dossier, fond=None):
    a = a if fond is None else a[fond]; os.makedirs(dossier, exist_ok=True); f = os.path.join(dossier, "%s_%s.png" % (nom, sorte))
    Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype(np.uint8)).save(f, optimize=False, compress_level=6)
    open(f + ".xml", "w", encoding="utf-8", newline="\n").write("<BitmapConfiguration>%s</BitmapConfiguration>" % XML[sorte]); print("  ", os.path.basename(f), a.shape, "%.1f Mo" % (os.path.getsize(f) / 1e6), flush=True)


def normale(nom):
    """Normale cuite, remise a la norme 1 et jamais retournee vers l'interieur (faces en contact dans l'arrondi des aretes)."""
    n = lis(nom + "_normale") * 2 - 1; ko = n[..., 2] < .25; n[..., 2] = np.maximum(n[..., 2], .25); n[n[..., 2] <= .25, :2] *= .6
    vrai_ko = ko & (lis(nom + "_normale")[..., 2] < .45); n[vrai_ko] = (0, 0, 1); print("   normales retournees remises a plat : %d pixels" % vrai_ko.sum()); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def comp(ao, orm):
    return np.dstack([.12 + .88 * ao, orm[..., 1], orm[..., 2]])


# ================================================================== livree du demonstrateur, relevee sur la photo officielle : (s, y) en pouces
ROUGE_HAUT = [(-1.0, 1.53), (.53, 1.74), (3.23, 2.10), (6.37, 2.53), (9.74, 3.00), (18.52, 4.11), (22.10, 4.47), (31.67, 5.52), (35.88, 5.92), (39.64, 6.20), (44.33, 6.41), (48.47, 6.47), (51.88, 6.33), (54.57, 6.00), (56.68, 5.61), (58.11, 5.09), (58.90, 4.58), (59.05, 4.44)]
ROUGE_BAS = [(-1.0, -1.38), (.54, -1.20), (3.14, -.83), (6.52, -.40), (34.88, 2.81), (42.02, 3.38), (50.71, 4.00), (58.87, 4.53), (62.0, 4.72)]
BLANC_ARGENT = [(17.6, 4.0), (20.3, 1.2), (22.2, 0), (24.1, -1.4), (26.09, -2.97), (28.92, -5.10), (31.82, -7.16), (35.51, -9.11), (39.32, -10.51), (42.89, -11.68), (46.30, -12.98), (50.23, -14.14), (55.0, -15.4), (74, -20)]
CRETE = [(-2, -11.10), (6.0, -11.10), (7.50, -11.04), (8.93, -10.84), (10.86, -10.88), (13.04, -11.28), (15.46, -11.78), (17.87, -12.32), (20.47, -13.02), (23.35, -13.78), (25.81, -14.47), (27.06, -14.74), (30.41, -15.41), (33.91, -15.65), (37.53, -15.65), (41.23, -15.52), (44.94, -15.18), (48.79, -14.68), (52.82, -13.83), (57.41, -13.07), (63.59, -12.14), (74, -10.55)]
COIN_ROUGE = [(40.0, -12.1), (42.88, -11.65), (47.21, -11.01), (51.42, -10.31), (56.15, -9.56), (62.49, -8.59), (74, -6.83)]
FILET = .25                                          # filet argent sous la bande rouge, filet gris le long du ventre noir
PEINTURE = dict(blanc=((.800, .800, .790), .150, 0), argent=((.500, .515, .530), .300, .75), rouge=((.420, .012, .018), .170, 0), noir=((.0080, .0080, .0090), .130, 0), gris=((.330, .340, .350), .220, .3), jaune=((.760, .540, .020), .260, 0))


def ligne(P, s):
    """Courbe lisse (cubique monotone) passant par les points releves, et sa pente."""
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator([p[0] for p in P], [p[1] for p in P], extrapolate=False); q = np.clip(s, P[0][0], P[-1][0]); return f(q).astype(np.float32), np.nan_to_num(f.derivative()(q)).astype(np.float32)


def au_dessus(P, s, y, d=0.0):
    """Distance signee en pouces, positive au dessus de la ligne."""
    f, p = ligne(P, s); return (y - f - d) / np.sqrt(1 + p * p)


def chiffres():
    """Marquage 960, dessine en trait epais d'apres la photo : masque et echelle (pixels par pouce)."""
    q = 120; e = .42; W, H = 2.25, 2.40; r = .55; pas = 3.42; M = Image.new("L", (int(11 * q), int(3.2 * q)), 0); d = ImageDraw.Draw(M); a, b, h = e / 2, W - e / 2, H - e / 2; m = 1.36

    def coin(cx, cy, t0, t1):
        return [(cx + (r - e / 2) * np.cos(t), cy + (r - e / 2) * np.sin(t)) for t in np.radians(np.linspace(t0, t1, 9))]
    r_ = r - e / 2
    six = [(b + e / 2, h)] + coin(a + r_, h - r_, 90, 180) + coin(a + r_, a + r_, 180, 270) + coin(b - r_, a + r_, 270, 360) + coin(b - r_, m - r_, 0, 90) + [(a, m)]
    zero = coin(a + r_, h - r_, 90, 180) + coin(a + r_, a + r_, 180, 270) + coin(b - r_, a + r_, 270, 360) + coin(b - r_, h - r_, 0, 90); zero = zero + zero[:2]
    for k, L in enumerate(([(W - x, H - y) for x, y in six], six, zero)):
        P = [((.3 + k * pas + x) * q, (3.2 - .3 - y) * q) for x, y in L]; d.line(P, fill=255, width=round(e * q), joint="curve")
    return np.asarray(M, np.float32) / 255, q


def marquage(x, s, y):
    """Couverture du 960 : meme place des deux cotes, toujours lisible, incline comme le bas de la bande rouge."""
    M, q = chiffres(); out = np.zeros_like(s); L = 9.6; ds = np.where(x > 0, s - 49.25, 58.85 - s); pente = np.where(x > 0, .085, -.085); v = y - np.where(x > 0, .95, .95 + .085 * L) - pente * ds; u = ds - .40 * v; k = (u > -.3) & (u < L + 1) & (v > -.3) & (v < 2.8)
    out[k] = ND.map_coordinates(ND.gaussian_filter(M, q / 25.5 * .35), [(3.2 - .3 - v[k]) * q, (.3 + u[k]) * q], order=1); return out


def peint_capot():
    nom, sortie = JEUX["K"]; c, orm, ao = lineaire(lis(nom + "_couleur")), lis(nom + "_orm"), lis(nom + "_ao", "L"); n = c.shape[0]
    pos = np.load(os.path.join(T, "capot_position.npy"))[::-1]; vide = pos.min(2) < -99; pos = pos[tuple(ND.distance_transform_edt(vide, return_distances=False, return_indices=True))]      # fentes entre panneaux : position du pixel cuit le plus proche
    x, s, y = pos[..., 0].copy(), pos[..., 1] - 3.85, pos[..., 2].copy(); del pos
    ordre = open(os.path.join(T, "finitions_ordre.txt"), encoding="utf-8").read().split("\n"); num = np.round((np.asarray(Image.open(os.path.join(T, nom + "_finition.png")).convert("RGB"))[..., 0].astype(np.float32) - .5) / 2).astype(int) - 1
    est = lambda f: num == ordre.index(f); g_n, g_f = bruit(n, n, 300, 300, 4, 1), bruit(n, n, 5, 5, 2, 2)

    # largeur d'un pixel en pouces, mesuree dans la carte des positions
    pp = 1 / 25.5; gx = [np.abs(np.diff(a, axis=1, append=a[:, -1:])) for a in (x, s, y)]; px = np.clip(np.sqrt(sum(a * a for a in gx)), .35 * pp, 1.15 * pp); del gx
    cov = lambda d: np.clip(d / px + .5, 0, 1)
    peau = est("capot_ext")

    # echappements : teinte de chaleur pres de la bride, qui s'efface vers la sortie
    e = est("echappement"); ax = np.abs(x); vague = bruit(n, n, 160, 160, 4, 5); t = ax + .55 * vague
    br = np.exp(-(np.maximum(t - 8.6, 0) / 3.1) ** 2) * .62; bl = np.exp(-((t - 13.6) / 1.5) ** 2) * .30; pa = np.exp(-((t - 17.0) / 2.6) ** 2) * .22
    for f_, k in (((.47, .300, .150), br), ((.360, .370, .520), bl), ((.640, .520, .330), pa)):
        k = (k * e)[..., None]; c = c * (1 - k) + np.array(f_, np.float32) * k * (1 + .06 * vague[..., None])
    orm[..., 1] = np.where(e, orm[..., 1] + .10 * br + .02 * bl, orm[..., 1])
    # paroi interieure du tube : un peu moins noire pres de la sortie, et eclairee par le ciel seulement a travers elle (facteur de forme d'un cylindre ouvert)
    i_ = est("echappement_int"); k = (i_ * np.clip((s - 19.5) / 6.0, 0, 1) * (.62 + .10 * vague))[..., None]; c = c * (1 - k) + np.array((.050, .048, .045), np.float32) * k
    ca, sa = math.cos(math.radians(26)), math.sin(math.radians(26)); q = np.array(cote("COUPE_ECH")); w_ = q[:, 0] * ca - q[:, 1] * sa; o_ = np.argsort(w_); z_ = q[:, 0] * sa + q[:, 1] * ca
    X = np.maximum(np.interp(ax * ca - s * sa, w_[o_], z_[o_]) - ax * sa - s * ca, 0) / 7.0; ao = np.where(i_, ao * np.clip(2 * ((X * X + .5) / np.sqrt(X * X + 1) - X), 0, 1), ao)      # X : profondeur sur diametre
    # retour interieur de la levre : s'assombrit vers le fond, comme le reflet de la bouche
    l = est("levre_interieure"); c = np.where(l[..., None], c * (1 - .45 * np.clip((s - 2.3) / 1.7, 0, 1))[..., None], c)
    nor = normale(nom); fond = comble(nom)
    nor[peau | e | est("echappement_int")] = (.5, .5, 1); ao = np.where(peau, np.minimum(ao / .9, 1), ao)      # peau : les arrondis d'arete, plus fins qu'un pixel, feraient des crans le long des joints ; la geometrie montre deja ces joints

    def sort(couches, dossier, avec_normale):
        cc, oo = c.copy(), orm.copy(); pc = np.zeros((n, n, 3), np.float32); pr = np.zeros((n, n), np.float32); pm = np.zeros((n, n), np.float32)
        for k, (nom_p, m) in enumerate(couches):
            col, r, me = PEINTURE[nom_p]; m = np.ones((n, n), np.float32) if m is None else m; var = 1 + (.006 * g_f + .004 * g_n if nom_p == "argent" else .004 * g_n)
            pc = pc * (1 - m[..., None]) + np.array(col, np.float32) * (m * var)[..., None]; pr = pr * (1 - m) + r * m; pm = pm * (1 - m) + me * m
        cc[peau] = pc[peau]; oo[..., 1] = np.where(peau, np.clip(pr + .004 * g_n + .003 * g_f, .05, .9), oo[..., 1]); oo[..., 2] = np.where(peau, pm, oo[..., 2])
        ecris(srgb(cc), sortie, "ALBD", dossier, fond); ecris(comp(ao, oo), sortie, "COMP", dossier, fond)
        if avec_normale:
            ecris(nor, sortie, "NORM", dossier)

    crete = au_dessus(CRETE, s, y); ba = au_dessus(BLANC_ARGENT, s, y); rb, rh = au_dessus(ROUGE_BAS, s, y), au_dessus(ROUGE_HAUT, s, y); coin = au_dessus(COIN_ROUGE, s, y)
    bande = np.where((s < 59.2), cov(np.minimum(rb, -rh)), 0); blanc = cov(np.minimum(-rb - FILET, -ba)); rouge_ar = cov(np.minimum(-coin, ba - .30)) * (s > 40); bord = cov(np.minimum(np.minimum(ba, .30 - ba), -coin + .1)) * (s > 42.5)
    u, w = np.abs(s - 69.87), y - 2.51; fleche = cov(np.maximum(np.minimum(np.minimum(.125 - u, w), .27 - w), np.minimum(w - .23, (.51 - w) * .77 - u)))      # fleche jaune (video, 15:46)
    sort([("argent", None), ("blanc", blanc), ("rouge", bande), ("rouge", rouge_ar), ("gris", bord), ("gris", cov(FILET * .5 - np.abs(crete + FILET * .5))), ("noir", cov(-crete - FILET)), ("rouge", marquage(x, s, y)), ("jaune", fleche)], SORTIE, True)
    sort([("blanc", None)], BLANC, False)
    open(os.path.join(BLANC, "texture.cfg"), "w", encoding="utf-8", newline="\n").write("[fltsim]\nfallback.1=..\\%s\n" % os.path.basename(os.path.normpath(SORTIE)))


def peint_simple(L):
    nom, sortie = JEUX[L]; fond = comble(nom); ecris(lis(nom + "_couleur"), sortie, "ALBD", SORTIE, fond); ecris(comp(lis(nom + "_ao", "L"), lis(nom + "_orm")), sortie, "COMP", SORTIE, fond); ecris(normale(nom), sortie, "NORM", SORTIE, fond if L == "I" else None)


def tamis(n=512, mailles=16):
    """Tamis de l'entree d'air : fils tisses, image repetable, transparence dans l'albedo (decoupe MASK)."""
    p = n / mailles; r = .105 * p; X, Y = np.meshgrid(np.arange(n) + .5, np.arange(n) + .5); dx, dy = (X % p) - p / 2, (Y % p) - p / 2; i, j = np.floor(X / p).astype(int), np.floor(Y / p).astype(int); s = np.where((i + j) % 2 == 0, 1.0, -1.0)
    zv = np.where(np.abs(dx) < r, np.sqrt(np.maximum(0, 1 - (dx / r) ** 2)) + .55 * s * np.cos(np.pi * dy / p), -9); zh = np.where(np.abs(dy) < r, np.sqrt(np.maximum(0, 1 - (dy / r) ** 2)) - .55 * s * np.cos(np.pi * dx / p), -9)
    v = zv >= zh; nx = np.where(v, np.clip(dx / r, -1, 1), 0); ny_ = np.where(v, 0, np.clip(dy / r, -1, 1)); vide = np.maximum(zv, zh) < -5; al = np.clip(np.maximum(r - np.abs(dx), r - np.abs(dy)) + .5, 0, 1); z = np.maximum(zv, zh); z = np.where(vide, 0, z); f = .62 + .38 * np.clip((z + .2) / 1.7, 0, 1)
    a = srgb(np.stack([.45 * f, .45 * f, .44 * f], -1).astype(np.float32)); N = np.stack([nx * .85, ny_ * .85, np.sqrt(np.maximum(.05, 1 - .72 * (nx ** 2 + ny_ ** 2)))], -1); N = np.where(vide[..., None], (0, 0, 1), N); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    ecris(np.dstack([a, al]), "TBM960_TAMIS", "ALBD", SORTIE); ecris(np.dstack([f, np.full((n, n), .30), np.ones((n, n))]), "TBM960_TAMIS", "COMP", SORTIE); ecris(N * .5 + .5, "TBM960_TAMIS", "NORM", SORTIE)


def gaufre(n=512, rangs=16):
    """Feuille d'inox gaufree du caisson : bossages ronds en quinconce, un tous les .125 x .130 in, image repetable (2,0 x 2,08 in)."""
    p = n / rangs; X, Y = np.meshgrid(np.arange(n) + .5, np.arange(n) + .5); H = np.zeros((n, n))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            j = np.floor(Y / p) + dy; i = np.floor(X / p - .5 * (j % 2)) + dx; r = np.hypot(X - (i + .5 + .5 * (j % 2)) * p, Y - (j + .5) * p) / p; H = np.maximum(H, np.clip(1 - (r / .47) ** 2, 0, 1) ** .8)
    f = lambda k, g: sum(np.sin(2 * np.pi * (a * X + b * Y) / n + c) * d for a, b, c, d in zip(*np.random.RandomState(g).randint(-k, k + 1, (2, 14)), np.random.RandomState(g + 1).uniform(0, 6.28, 14), np.random.RandomState(g + 2).uniform(.3, 1, 14))) / 5
    plis = f(3, 7); h = H * p * .26 + plis * p * .55; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; N = np.stack([-gx, gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    t = 1 + .05 * f(5, 21) + .05 * (H - .5); a = srgb(np.clip(np.stack([.560 * t, .550 * t, .530 * t], -1), 0, 1).astype(np.float32)); ao = np.clip(.80 + .20 * H, 0, 1)
    ecris(a, "TBM960_GAUFRE", "ALBD", SORTIE); ecris(np.dstack([ao, np.clip(.25 + .05 * f(6, 33) - .03 * H, .12, .5), np.ones((n, n))]), "TBM960_GAUFRE", "COMP", SORTIE); ecris(N * .5 + .5, "TBM960_GAUFRE", "NORM", SORTIE)


if __name__ == "__main__":
    for L in LETTRES:
        print("jeu", L, flush=True)
        tamis() if L == "G" else gaufre() if L == "W" else peint_capot() if L == "K" else peint_simple(L)
    print("peinture terminee")
