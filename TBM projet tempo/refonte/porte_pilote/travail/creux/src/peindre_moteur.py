# -*- coding: utf-8 -*-
"""Textures finales MSFS 2024 du moteur, de son entourage et du capot, a partir des cartes cuites par cuire_moteur.py.
python peindre_moteur.py <dossier de travail> <dossier texture> [lettres MNIKGW]     (numpy, pillow, scipy)

Trois images par jeu : ALBD (sRGB), COMP (rouge occlusion, vert rugosite, bleu metal), NORM (DirectX), chacune avec son .png.xml. En fabrication finale : couleur en 4096, COMP en 2048, relief en 4096 pour le moteur et son entourage, en 2048 pour le capot.
Ombre : part de la lumiere du ciel qui arrive sur la surface, portes ouvertes, rebonds compris ; un pixel enfoui dans une autre piece prend la valeur de son voisin visible. Patine par pixel : crasse au pied des colliers et des raccords, teinte de chaleur de part et d'autre des soudures.
Le capot recoit la livree du demonstrateur, tracee en pouces d'apres la photo officielle ; variantes texture.BLANC_NEUTRE et texture.NOIR_INTEGRAL (noir satine, echappements compris)."""
import sys, os, ast, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ND

Image.MAX_IMAGE_PIXELS = None
if __name__ == "__main__":
    T, SORTIE = sys.argv[1], sys.argv[2]; LETTRES = sys.argv[3] if len(sys.argv) > 3 else "MNIKGW"
    BLANC = os.path.join(os.path.dirname(os.path.abspath(SORTIE)), os.path.basename(os.path.normpath(SORTIE)) + ".BLANC_NEUTRE"); NOIR = BLANC.replace(".BLANC_NEUTRE", ".NOIR_INTEGRAL")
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


def proche(vide):
    """Indices du pixel plein le plus proche de chaque pixel."""
    return tuple(ND.distance_transform_edt(vide, return_distances=False, return_indices=True))


def comble(nom):
    """Pixel cuit le plus proche de chaque pixel vide. Le fond noir entre les ilots prend la teinte de son voisin : les versions reduites
    de l'image (mip-maps), vues de loin, ne noircissent pas les bords des pieces."""
    vide = lis(nom + "_couleur").sum(2) == 0; print("   fond comble : %.0f %% de l'image" % (100 * vide.mean())); return proche(vide)


def reduit(a, k=2):
    """Moyenne par carres de k pixels."""
    return a if k < 2 else a.reshape(a.shape[0] // k, k, a.shape[1] // k, k, *a.shape[2:]).mean((1, 3), dtype=np.float32)


def agrandi(a, n):
    """Image agrandie a n pixels de cote, lissee."""
    return a if a.shape[0] == n else np.asarray(Image.fromarray(a.astype(np.float32)).resize((n, n), Image.BILINEAR), np.float32)


_ENFOUI = {}


def enfouis(nom, vide):
    """(pixels enfouis dans une autre piece, pixel visible le plus proche de chacun) : plus de la moitie de son ciel est bouchee par le dos d'une surface, ou aucun rayon ne va a un centimetre et il ne recoit rien."""
    if nom not in _ENFOUI:
        if not os.path.exists(os.path.join(T, nom + "_ciel.png")): raise SystemExit("il manque la carte %s_ciel.png : cette planche a ete cuite avec l'ancien cuire_moteur.py, relancer la cuisson puis la peinture" % nom)
        n = vide.shape[0]; ci = lis(nom + "_ciel", "L"); k = n // ci.shape[0]; e = (lis(nom + "_dedans", "L") > .5) | ((lis(nom + "_contact", "L") < .03) & (np.kron(ci, np.ones((k, k), np.float32)) < .03)); _ENFOUI.clear(); _ENFOUI[nom] = e, proche(vide | e)
    return _ENFOUI[nom]


def flou(a, bon, s):
    """moyenne ponderee des pixels bons, sur s pixels"""
    from scipy import ndimage as ND
    return ND.gaussian_filter(np.where(bon, a, 0), s) / np.maximum(ND.gaussian_filter(bon.astype(np.float32), s), 1e-4)


def ombre(nom, vide):
    """Ombre cuite, portes ouvertes : part de la lumiere du ciel qui arrive, rebonds compris. Un pixel enfoui dans une autre piece prend la valeur du pixel visible le plus proche :
    sans cela, le pied d'une nervure posee en biais sur une tole devient une bande noire en dents de scie."""
    enfoui, i = enfouis(nom, vide); n = vide.shape[0]; ci = lis(nom + "_ciel", "L"); k = n // ci.shape[0]; ko = (reduit(vide.astype(np.float32), k) > .5) | (reduit((enfoui & ~vide).astype(np.float32), k) > .5) | (ci < 1.5 / 255);      # aucun rayon, aucun rebond : personne ne voit ce pixel, il prend la clarte de son voisin
    ci = np.where(ko, 0, flou(ci, ~ko, .8))[proche(ko)]; o = agrandi(ci, n)[i]
    o = PLANCHER + (1 - PLANCHER) * o ** PUISSANCE; q = o[~vide]; print("   ombre : %.1f %% de pixels enfouis ; sur les pixels cuits, mediane %.2f, %.1f %% sous .05, %.1f %% sous .15, minimum %.3f" % (100 * (enfoui & ~vide).sum() / max(1, (~vide).sum()), np.median(q), 100 * (q < .05).mean(), 100 * (q < .15).mean(), q.min())); return o


PUISSANCE, PLANCHER = .55, .04                            # l'interieur du compartiment ne recoit que 2 a 20 % du ciel ; sur les photos l'appareil s'y adapte, pas le jeu, ou l'on voit en meme temps la peau du capot : l'ecart est resserre (10 % du ciel donnent 31 %). Essaye de .38 a .80 contre la video (outils/jeu_moteur.py gamma=) : le meilleur est entre .50 et .65
SALE = {"decor": 0, "capot_ext": 0, "levre_polie": .2, "echappement": .3, "peinture_blanche": .75, "silicone_rouge": .5, "cable_blanc": .6}      # part de crasse au pied des pieces, selon la matiere (1 sinon)


def numeros(nom):
    """Carte des numeros de matiere (rang dans finitions_ordre.txt, -1 : vide) et liste des noms."""
    a = np.asarray(Image.open(os.path.join(T, nom + "_finition.png")).convert("RGB"), np.float32); num = np.round((a[..., 0] - .5) / 2).astype(int) - 1 + 126 * np.round((a[..., 1] - 25.5) / 50).astype(int).clip(0); return np.where(a[..., 0] < 1, -1, num), open(os.path.join(T, "finitions_ordre.txt"), encoding="utf-8").read().split("\n")


def patine(nom, c, rug, vide, sauf=None):
    """Crasse au contact des pieces, et teinte de chaleur des tubes d'inox pres des soudures. c : couleur lineaire ; rug : rugosite, a la taille de la carte orm. Rend (c, rug)."""
    n = c.shape[0]; num, ordre = numeros(nom); m = num.shape[0]; k = n // m; plein = num >= 0; force = np.array([SALE.get(f.split("_")[0] if f.startswith("decor_") else f, 1.0) for f in ordre] + [0.0], np.float32); num2 = num[proche(~plein)] if plein.any() else num
    g = bruit(n, n, 60, 60, 4, 31); ct = lis(nom + "_contact", "L")[enfouis(nom, vide)[1]]; s = np.clip((.70 - ct) / .50, 0, 1) * np.clip(.62 + .30 * g, 0, 1); s *= np.kron(force[num2], np.ones((k, k), np.float32)) if k > 1 else force[num2]; s = np.where(vide, 0, s) * .62
    if sauf is not None: s[sauf] = 0
    c = c * (1 - s[..., None]) + (c * .30 + np.array((.0085, .0070, .0055), np.float32)) * s[..., None]; r2 = reduit(s, n // rug.shape[0]); rug = np.clip(rug + .16 * r2, .05, .95); print("   crasse de contact : %.1f %% des pixels cuits" % (100 * (s > .08).sum() / max(1, (~vide).sum())))
    soude, tube = [np.isin(num, [ordre.index(f) for f in L if f in ordre]) for L in (("inox_soudure",), ("inox_tube", "inox", "inox_poli"))]
    if soude.sum() > 30 and tube.any():
        from scipy.spatial import cKDTree
        pos = np.load(os.path.join(T, nom + "_position.npy"))[::-1]; A = pos[soude]; A = A[np.random.default_rng(3).choice(len(A), min(len(A), 60000), replace=False)]; d = np.full(num.shape, 9.0, np.float32); d[tube] = cKDTree(A).query(pos[tube], distance_upper_bound=1.6, workers=4)[0].clip(0, 9); t = d + .07 * bruit(m, m, 26, 26, 3, 8)
        for (co, a, b, f) in (((.420, .300, .150), 0, .26, .55), ((.250, .160, .190), .34, .11, .34), ((.200, .235, .330), .52, .13, .30), ((.400, .330, .225), .85, .30, .22)):      # paille, violet, bleu, puis paille clair
            q = np.where(tube, np.exp(-((t - a) / b) ** 2) * f, 0).astype(np.float32); q = np.kron(q, np.ones((k, k), np.float32))[..., None] if k > 1 else q[..., None]; lum = c.mean(2, keepdims=True) / .30; c = c * (1 - q) + np.array(co, np.float32) * np.clip(lum, .4, 1.6) * q
        print("   teinte de chaleur : %d pixels de soudure, %.1f %% des pixels de tube a moins d'un pouce" % (soude.sum(), 100 * (d[tube] < 1).mean()))
    return c, rug


def ecris(a, nom, sorte, dossier, fond=None, cote=None):
    a = a if fond is None else a[fond]; os.makedirs(dossier, exist_ok=True); f = os.path.join(dossier, "%s_%s.png" % (nom, sorte))
    if cote and a.shape[0] > cote:
        a = reduit(a, a.shape[0] // cote)
        if sorte == "NORM":
            v = a * 2 - 1; a = v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6) * .5 + .5
    Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype(np.uint8)).save(f, optimize=False, compress_level=6)
    open(f + ".xml", "w", encoding="utf-8", newline="\n").write("<BitmapConfiguration>%s</BitmapConfiguration>" % XML[sorte]); print("  ", os.path.basename(f), a.shape, "%.1f Mo" % (os.path.getsize(f) / 1e6), flush=True)


def normale(nom):
    """Normale cuite, remise a la norme 1 et jamais retournee vers l'interieur (faces en contact dans l'arrondi des aretes)."""
    n = lis(nom + "_normale") * 2 - 1; ko = n[..., 2] < .25; n[..., 2] = np.maximum(n[..., 2], .25); n[n[..., 2] <= .25, :2] *= .6
    vrai_ko = ko & (lis(nom + "_normale")[..., 2] < .45); n[vrai_ko] = (0, 0, 1); print("   normales retournees remises a plat : %d pixels" % vrai_ko.sum()); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def comp(ao, orm):
    return np.dstack([.12 + .88 * ao, orm[..., 1], orm[..., 2]])


# ================================================================== livree du demonstrateur, relevee sur la photo officielle : (s, y) en pouces
ROUGE_HAUT = [(-1.0, 1.78), (4.3, 2.58), (6.0, 2.87), (8.0, 3.14), (18.5, 4.38), (30.0, 5.72), (32.5, 6.02), (34.0, 6.20), (36.0, 6.41), (38.0, 6.58), (40.0, 6.73), (42.0, 6.86), (44.0, 6.96), (46.0, 7.05), (48.0, 7.13), (50.0, 7.17), (52.0, 7.16), (54.0, 7.07), (55.0, 6.97), (56.0, 6.85), (57.0, 6.70), (58.0, 6.51), (59.0, 6.27), (60.0, 5.99), (61.2, 5.62)]
ROUGE_BAS = [(-1.0, -1.03), (4.3, -.33), (6.0, -.10), (8.0, .16), (18.0, 1.48), (25.0, 2.40), (32.5, 3.34), (34.0, 3.52), (36.0, 3.74), (38.0, 3.95), (40.0, 4.14), (42.0, 4.33), (44.0, 4.51), (46.0, 4.69), (48.0, 4.86), (51.0, 5.08), (55.0, 5.31), (58.0, 5.47), (61.2, 5.61), (64.0, 5.72)]
BLANC_ARGENT = [(17.6, 4.0), (20.3, 1.35), (22.2, .15), (24.1, -1.25), (26.1, -2.72), (27.0, -3.40), (29.0, -4.98), (31.0, -6.32), (33.0, -7.42), (35.0, -8.35), (37.0, -9.16), (39.0, -9.92), (41.0, -10.61), (43.0, -11.24), (44.5, -11.68), (46.0, -12.09), (48.0, -12.63), (50.0, -13.12), (52.0, -13.56), (55.0, -14.15), (74.0, -18.0)]
CRETE = [(-2.0, -11.05), (6.0, -10.97), (7.5, -10.83), (8.9, -10.66), (10.5, -10.72), (12.0, -10.99), (14.0, -11.46), (16.0, -11.95), (18.0, -12.42), (20.0, -12.87), (24.0, -13.74), (26.0, -14.16), (28.0, -14.54), (30.0, -14.87), (32.0, -15.12), (34.0, -15.25), (37.0, -15.29), (40.0, -15.21), (42.0, -15.08), (44.0, -14.91), (46.0, -14.70), (48.0, -14.45), (50.0, -14.15), (52.0, -13.84), (54.0, -13.54), (56.0, -13.23), (58.0, -12.91), (60.0, -12.59), (62.0, -12.26), (64.0, -11.92), (66.0, -11.57), (69.3, -11.02), (74.0, -10.46)]
COIN_ROUGE = [(40.0, -11.90), (44.0, -11.27), (46.0, -10.94), (48.0, -10.62), (50.0, -10.31), (52.0, -9.99), (54.0, -9.67), (56.0, -9.36), (58.0, -9.07), (60.0, -8.79), (62.0, -8.53), (64.0, -8.28), (66.0, -8.03), (69.3, -7.59), (74.0, -6.67)]
DIAG_HAUT = [(63, 5.43), (65.27, 5.19), (66.96, 4.95), (68.32, 4.68), (69.3, 4.44), (70.5, 4.09), (71.9, 3.60), (73.78, 2.83), (75.83, 1.87), (78.22, 0.65)]      # (s, y) : bord du haut de la trainee claire qui part de l'arriere de la porte et passe sur le fuselage ; courbe lissee de decoration.py, pour se raccorder au joint (s 69,3)
DIAG_BAS = [(5.2, 62.75), (1.14, 69.30), (.0, 71.15), (-1.4, 73.47), (-3.0, 76.18), (-5.4, 80.33)]      # (y, s) : bord du bas, tout droit de la pointe au joint [P], puis la courbe lissee de decoration.py
FILET = .25                                          # filet argent sous la bande rouge, filet gris le long du ventre noir
PEINTURE = dict(blanc=((.800, .800, .790), .075, 0), argent=((.500, .515, .530), .190, .75), rouge=((.420, .012, .018), .075, 0), noir=((.0080, .0080, .0090), .050, 0), gris=((.330, .340, .350), .150, .3), satin=((.0125, .0125, .0132), .31, 0), jaune=((.760, .540, .020), .160, 0))


def ligne(P, s):
    """Courbe lisse (cubique monotone) passant par les points releves, et sa pente."""
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator([p[0] for p in P], [p[1] for p in P], extrapolate=False); q = np.clip(s, P[0][0], P[-1][0]); return f(q).astype(np.float32), np.nan_to_num(f.derivative()(q)).astype(np.float32)


def au_dessus(P, s, y, d=0.0):
    """Distance signee en pouces, positive au dessus de la ligne."""
    f, p = ligne(P, s); return (y - f - d) / np.sqrt(1 + p * p)


def chiffres():
    """Marquage 960, dessine en trait epais d'apres la photo : masque et echelle (pixels par pouce)."""
    q = 120; e = .41; W, H = 2.67, 2.33; r = .65; pas = 3.22; M = Image.new("L", (int(11 * q), int(3.2 * q)), 0); d = ImageDraw.Draw(M); a, b, h = e / 2, W - e / 2, H - e / 2; m = 1.15

    def coin(cx, cy, t0, t1):
        return [(cx + (r - e / 2) * np.cos(t), cy + (r - e / 2) * np.sin(t)) for t in np.radians(np.linspace(t0, t1, 9))]
    r_ = r - e / 2
    six = [(b + e / 2, h)] + coin(a + r_, h - r_, 90, 180) + coin(a + r_, a + r_, 180, 270) + coin(b - r_, a + r_, 270, 360) + coin(b - r_, m - r_, 0, 90) + [(a, m)]
    zero = coin(a + r_, h - r_, 90, 180) + coin(a + r_, a + r_, 180, 270) + coin(b - r_, a + r_, 270, 360) + coin(b - r_, h - r_, 0, 90); zero = zero + zero[:2]
    for k, L in enumerate(([(W - x, H - y) for x, y in six], six, zero)):
        P = [((.3 + k * pas + x) * q, (3.2 - .3 - y) * q) for x, y in L]; d.line(P, fill=255, width=round(e * q), joint="curve")
    return np.asarray(M, np.float32) / 255, q


def marquage(x, s, y):
    """Couverture du 960, cale sur les photos de chaque cote [P] : a droite, il est 2 in plus en arriere que par symetrie et presque horizontal, a 0,3 in de la bande rouge."""
    M, q = chiffres(); out = np.zeros_like(s); L = 9.5; ds = np.where(x > 0, s - 51.72, 62.90 - s); pente = np.where(x > 0, .080, -.040); v = y - np.where(x > 0, 2.286, 2.98) - pente * ds; u = ds - .287 * v; k = (u > -.3) & (u < L + 1) & (v > -.3) & (v < 2.8)
    out[k] = ND.map_coordinates(ND.gaussian_filter(M, q / 25.5 * .35), [(3.2 - .3 - v[k]) * q, (.3 + u[k]) * q], order=1); return out


ENCRES = {"placard_externe": (.871, .871, .840), "symbole_parc": (.434, .262, .034)}                              # etiquettes sans fond posees sur le capot : couleur de l'encre (lineaire) ; decors.py les dessine sur du gris 16, car le noir pur est pris pour un vide


def peint_capot():
    nom, sortie = JEUX["K"]; c, orm = lineaire(lis(nom + "_couleur")), lis(nom + "_orm"); n = c.shape[0]; vide_ = c.sum(2) == 0; ao = ombre(nom, vide_)
    pos = np.load(os.path.join(T, "capot_position.npy"))[::-1]; vide = pos.min(2) < -99; pos = pos[tuple(ND.distance_transform_edt(vide, return_distances=False, return_indices=True))]      # fentes entre panneaux : position du pixel cuit le plus proche
    x, s, y = pos[..., 0].copy(), pos[..., 1] - 3.85, pos[..., 2].copy(); del pos
    num, ordre = numeros(nom); c, orm[..., 1] = patine(nom, c, orm[..., 1], vide_, num == ordre.index("capot_ext"))
    est = lambda f: num == ordre.index(f); g_n, g_f = bruit(n, n, 300, 300, 4, 1), bruit(n, n, 5, 5, 2, 2)

    # largeur d'un pixel en pouces, mesuree dans la carte des positions
    pp = 1 / 25.5; gx = [np.abs(np.diff(a, axis=1, append=a[:, -1:])) for a in (x, s, y)]; px = np.clip(np.sqrt(sum(a * a for a in gx)), .35 * pp, 1.15 * pp); del gx
    cov = lambda d: np.clip(d / px + .5, 0, 1)
    peau = est("capot_ext"); encres = [(est("decor_" + k), np.array(v, np.float32)) for k, v in ENCRES.items() if "decor_" + k in ordre]; encres = [(m, v, np.clip((srgb(c[m]).max(1) - .063) / (srgb(np.array(v)).max() - .063), 0, 1)[:, None]) for m, v in encres]; sans_fond = np.any([m for m, _, _ in encres], axis=0) if encres else np.zeros_like(peau)

    # echappements : teinte de chaleur pres de la bride, qui s'efface vers la sortie
    e = est("echappement"); ax = np.abs(x); vague = bruit(n, n, 160, 160, 4, 5); t = ax + .55 * vague
    br = np.exp(-(np.maximum(t - 8.6, 0) / 3.1) ** 2) * .62; bl = np.exp(-((t - 13.6) / 1.5) ** 2) * .30; pa = np.exp(-((t - 17.0) / 2.6) ** 2) * .22
    for f_, k in (((.47, .300, .150), br), ((.360, .370, .520), bl), ((.640, .520, .330), pa)):
        k = (k * e)[..., None]; c = c * (1 - k) + np.array(f_, np.float32) * k * (1 + .06 * vague[..., None])
    orm[..., 1] = np.where(e, orm[..., 1] + .10 * br + .02 * bl, orm[..., 1])
    # paroi interieure du tube : un peu moins noire pres de la sortie, et eclairee par le ciel seulement a travers elle (facteur de forme d'un cylindre ouvert)
    i_ = est("echappement_int"); k = (i_ * np.clip((s - 19.5) / 6.0, 0, 1) * (.62 + .10 * vague))[..., None]; c = c * (1 - k) + np.array((.050, .048, .045), np.float32) * k
    X = np.zeros_like(ax)
    for c_, g_ in ((1, 26.0), (-1, 20.0)):
        ca, sa = math.cos(math.radians(g_)), math.sin(math.radians(g_)); q = np.array(cote("COUPE_ECH")[c_]); w_ = q[:, 0] * ca - q[:, 1] * sa; o_ = np.argsort(w_); z_ = q[:, 0] * sa + q[:, 1] * ca
        X = np.where(x * c_ > 0, np.maximum(np.interp(ax * ca - s * sa, w_[o_], z_[o_]) - ax * sa - s * ca, 0) / 7.0, X)
    ao = np.where(i_, ao * np.clip(2 * ((X * X + .5) / np.sqrt(X * X + 1) - X), 0, 1), ao)      # X : profondeur sur diametre
    # retour interieur de la levre : s'assombrit vers le fond, comme le reflet de la bouche
    l = est("levre_interieure"); c = np.where(l[..., None], c * (1 - .45 * np.clip((s - 2.3) / 1.7, 0, 1))[..., None], c)
    nor = normale(nom); fond = comble(nom)
    nor[peau | sans_fond | e | est("echappement_int")] = (.5, .5, 1); ao = np.where(peau | sans_fond, np.minimum(ao / .9, 1), ao); f_ = ND.grey_closing(ao, size=(13, 13)); ao = np.where(peau & (ao > .5) & (f_ > .95), np.maximum(ao, f_), ao); del f_      # trait fin et sombre laisse par le pli du ventre, absent des photos : ferme
    ao = ao      # peau : les arrondis d'arete, plus fins qu'un pixel, feraient des crans le long des joints ; la geometrie montre deja ces joints

    def sort(couches, dossier, avec_normale, clair=False, tuyaux=None):
        cc, oo = c.copy(), orm.copy(); cc[e], oo[e, 1], oo[e, 2] = (cc[e], oo[e, 1], oo[e, 2]) if tuyaux is None else tuyaux; pc = np.zeros((n, n, 3), np.float32); pr = np.zeros((n, n), np.float32); pm = np.zeros((n, n), np.float32)
        for k, (nom_p, m) in enumerate(couches):
            col, r, me = PEINTURE[nom_p]; m = np.ones((n, n), np.float32) if m is None else m; var = 1 + (.006 * g_f + .004 * g_n if nom_p == "argent" else .004 * g_n)
            pc = pc * (1 - m[..., None]) + np.array(col, np.float32) * (m * var)[..., None]; pr = pr * (1 - m) + r * m; pm = pm * (1 - m) + me * m
        cc[peau] = pc[peau]; oo[..., 1] = np.where(peau, np.clip(pr + .004 * g_n + .003 * g_f, .05, .9), oo[..., 1]); oo[..., 2] = np.where(peau, pm, oo[..., 2])
        for m, v, a in encres:                                                                            # encre seule, la livree continue autour ; sur le capot tout blanc, l'encre blanche devient noire
            cc[m] = pc[m] * (1 - a) + (np.float32(.02) if clair and v.min() > .5 else v) * a; oo[m, 1] = np.clip(pr[m] * (1 - a[:, 0]) + .32 * a[:, 0], .05, .9); oo[m, 2] = pm[m] * (1 - a[:, 0])
        ecris(srgb(cc), sortie, "ALBD", dossier, fond); ecris(comp(ao, oo), sortie, "COMP", dossier, fond, n // 2)
        if avec_normale:
            ecris(nor, sortie, "NORM", dossier, None, n // 2)

    crete = au_dessus(CRETE, s, y); ba = au_dessus(BLANC_ARGENT, s, y); rb, rh = au_dessus(ROUGE_BAS, s, y), au_dessus(ROUGE_HAUT, s, y); coin = au_dessus(COIN_ROUGE, s, y)
    bande = np.where((s < 61.2), cov(np.minimum(rb, -rh)), 0); blanc = cov(np.minimum(-rb - FILET, -ba)); rouge_ar = cov(np.minimum(-coin, ba - .30)) * (s > 40); bord = cov(np.minimum(np.minimum(ba, .30 - ba), (s - 44.1) * .95))      # filet gris du bas : il commence a la pointe du rouge (s 44,1), rien devant [P]
    def cote_diag(L_):                                                                                   # distance signee, positive vers l'arriere, a une ligne s = f(y)
        q = sorted(L_); f_ = lambda t: np.interp(t, [a for a, _ in q], [b for _, b in q]); p_ = (f_(y + .4) - f_(y - .4)) / .8; return (s - f_(y)) / np.sqrt(1 + p_ * p_)
    diag = cov(np.minimum(cote_diag(DIAG_BAS), -au_dessus(DIAG_HAUT, s, y))) * ((y < 5.3) & (s > 62.7) & (y > -5.4)); arriere = np.clip((s - 53.0) / 1.0, 0, 1)      # le filet du ventre, gris le long du blanc, devient blanc entre le rouge et le noir
    u, w = np.abs(s - 70.28), y - 3.92; fleche = cov(np.maximum(np.minimum(np.minimum(.125 - u, w), .27 - w), np.minimum(w - .23, (.51 - w) * .77 - u)))      # fleche jaune (video, 15:46)
    sort([("argent", None), ("blanc", blanc), ("rouge", bande), ("rouge", rouge_ar), ("gris", bord), ("gris", cov(FILET * .5 - np.abs(crete + FILET * .5))), ("blanc", cov(FILET * .5 - np.abs(crete + FILET * .5)) * arriere), ("blanc", diag), ("noir", cov(-crete - FILET)), ("rouge", marquage(x, s, y)), ("jaune", fleche)], SORTIE, True)
    sort([("blanc", None)], BLANC, False, True)
    sort([("satin", None)], NOIR, False, tuyaux=((.0140, .0138, .0136), .40, 0))      # avion noir : echappements peints en noir [M photo]
    open(os.path.join(BLANC, "texture.cfg"), "w", encoding="utf-8", newline="\n").write("[fltsim]\nfallback.1=..\\%s\n" % os.path.basename(os.path.normpath(SORTIE))); open(os.path.join(NOIR, "texture.cfg"), "w", encoding="utf-8", newline="\n").write("[fltsim]\nfallback.1=..\\%s\n" % os.path.basename(os.path.normpath(SORTIE)))


def peint_simple(L):
    nom, sortie = JEUX[L]; c = lineaire(lis(nom + "_couleur")); n = c.shape[0]; vide = c.sum(2) == 0; fond = comble(nom); orm = lis(nom + "_orm"); f2 = proche(orm[..., 0] < .5); c, r = patine(nom, c, orm[..., 1], vide); orm[..., 1] = r
    ecris(np.clip(srgb(c), 18 / 255, 243 / 255), sortie, "ALBD", SORTIE, fond); o = reduit(ombre(nom, vide), n // orm.shape[0]); ecris(comp(o, orm[f2]), sortie, "COMP", SORTIE, None, n // 2); ecris(normale(nom), sortie, "NORM", SORTIE, fond, None if L in "MN" else n // 2)


def tamis(n=512, mailles=16):
    """Tamis de l'entree d'air : fils tisses, image repetable, transparence dans l'albedo (decoupe MASK)."""
    p = n / mailles; r = .105 * p; X, Y = np.meshgrid(np.arange(n) + .5, np.arange(n) + .5); dx, dy = (X % p) - p / 2, (Y % p) - p / 2; i, j = np.floor(X / p).astype(int), np.floor(Y / p).astype(int); s = np.where((i + j) % 2 == 0, 1.0, -1.0)
    zv = np.where(np.abs(dx) < r, np.sqrt(np.maximum(0, 1 - (dx / r) ** 2)) + .55 * s * np.cos(np.pi * dy / p), -9); zh = np.where(np.abs(dy) < r, np.sqrt(np.maximum(0, 1 - (dy / r) ** 2)) - .55 * s * np.cos(np.pi * dx / p), -9)
    v = zv >= zh; nx = np.where(v, np.clip(dx / r, -1, 1), 0); ny_ = np.where(v, 0, np.clip(dy / r, -1, 1)); vide = np.maximum(zv, zh) < -5; al = np.clip(np.maximum(r - np.abs(dx), r - np.abs(dy)) + .5, 0, 1); z = np.maximum(zv, zh); z = np.where(vide, 0, z); f = .62 + .38 * np.clip((z + .2) / 1.7, 0, 1)
    a = srgb(np.stack([.45 * f, .45 * f, .44 * f], -1).astype(np.float32)); N = np.stack([nx * .85, ny_ * .85, np.sqrt(np.maximum(.05, 1 - .72 * (nx ** 2 + ny_ ** 2)))], -1); N = np.where(vide[..., None], (0, 0, 1), N); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    ecris(np.dstack([a, al]), "TBM960_TAMIS", "ALBD", SORTIE); ecris(np.dstack([f, np.full((n, n), .30), np.ones((n, n))]), "TBM960_TAMIS", "COMP", SORTIE); ecris(N * .5 + .5, "TBM960_TAMIS", "NORM", SORTIE)


def gaufre(n=512, rangs=12):
    """Feuille d'aluminium gaufree du caisson [V] : domes brillants de .175 x .134 in en QUINCONCE (un rang sur deux decale d'une demi-case), qui se touchent dans le rang (sur 874 et 877 les reflets s'y rejoignent en lignes), creux brun sombre entre les rangs. Pas mesure par transformee de Fourier sur les vues 877, 874, 906
    et 854 : .165 a .166 in dans l'axe, .168 a .171 in en hauteur. Image repetable de 12 x 12 domes (2,0 x 2,016 in) ; ligne 0 en haut."""
    p = n / rangs; X, Y = np.meshgrid(np.arange(n) + .5, np.arange(n) + .5); g = np.random.RandomState(5); w = 2 * np.pi / n; tire = lambda: g.rand(rangs, rangs)[j, i] - .5
    x = X / p + .030 * np.sin(w * (2 * Y + X) + 1.1) + .022 * np.sin(w * (5 * Y - 2 * X) + 4.0); y = Y / p + .035 * np.sin(w * (2 * X + Y) + .4) + .025 * np.sin(w * (5 * X - 3 * Y) + 2.0); j = np.floor(y).astype(int); x = x + .5 * (j % 2); j = j % rangs; i = np.floor(x).astype(int) % rangs
    u, v = x - np.floor(x) - .5 + .05 * tire(), y - np.floor(y) - .5 + .05 * tire(); r = np.hypot(u * .76, v) / (.395 * (1 + .08 * tire())); H = (np.sqrt(1.7041 - np.minimum(r, 1) ** 2) - .8391) / .4663 * (1 + .25 * tire())      # calotte de sphere, pente de 50 degres au pied
    f = lambda k, g: sum(np.sin(2 * np.pi * (a * X + b * Y) / n + c) * d for a, b, c, d in zip(*np.random.RandomState(g).randint(-k, k + 1, (2, 14)), np.random.RandomState(g + 1).uniform(0, 6.28, 14), np.random.RandomState(g + 2).uniform(.3, 1, 14))) / 5
    h = ND.gaussian_filter(H * .4663 * .40 * p, 1.1, mode="wrap") + f(2, 7) * p * .10 + f(40, 11) * p * .0035; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; N = np.stack([-gx, -gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)      # DirectX, ligne 0 en haut : le dessous d'un bossage a le vert haut, comme au tamis
    d = np.clip((1.10 - r) / .30, 0, 1); d = d * d * (3 - 2 * d); t = 1 + .035 * f(5, 21); c = (np.float32((.250, .222, .188)) * (1 - d[..., None]) + np.float32((.640, .628, .600)) * d[..., None]) * t[..., None]; a = srgb(np.clip(c, 0, 1).astype(np.float32)); ao = .38 + .62 * np.clip(d * (.55 + .45 * np.clip(H, 0, 1)), 0, 1)
    ecris(a, "TBM960_GAUFRE", "ALBD", SORTIE); ecris(np.dstack([ao, np.clip(.36 - .18 * d + .03 * f(6, 33), .13, .5), .85 + .15 * d]), "TBM960_GAUFRE", "COMP", SORTIE); ecris(N * .5 + .5, "TBM960_GAUFRE", "NORM", SORTIE)


if __name__ == "__main__":
    for L in LETTRES:
        print("jeu", L, flush=True)
        tamis() if L == "G" else gaufre() if L == "W" else peint_capot() if L == "K" else peint_simple(L)
    print("peinture terminee")
