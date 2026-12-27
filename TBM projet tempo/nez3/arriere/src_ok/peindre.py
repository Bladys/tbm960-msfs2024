# -*- coding: utf-8 -*-
"""Peint les pales, l'autocollant et la plaque du cylindre, puis assemble les textures finales.
python peindre.py <dossier de travail> <dossier texture>      (numpy, pillow, scipy)"""
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ND
import cotes as C

T, SORTIE = sys.argv[1], sys.argv[2]
N, PX, U0, V0 = C.TAILLE_ATLAS, C.PX_PALE, C.U0_PALE, C.V0_PALE
L = 2146                                             # largeur de la zone des pales
POLICES = r"C:\Windows\Fonts"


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


def aa(d):
    """Distance signee en pouces -> couverture du pixel."""
    return np.clip(d * PX + .5, 0, 1).astype(np.float32)


def rampe(d, l):
    t = np.clip(d / l, 0, 1); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ coordonnees de chaque pixel (ligne 0 = bas)
R = np.clip(C.R_DEBUT_COMPOSITE + (np.arange(N) + .5 - V0) / PX, C.R_DEBUT_COMPOSITE, C.R_POINTE)
S = (np.arange(L) + .5 - U0) / PX
FR = np.zeros((N, L), np.float32); LA = np.zeros((N, 2), np.float32)      # fraction de corde ; longueur developpee
for j, r in enumerate(R):
    x, se, si = C.developpe(float(r))
    FR[j] = np.where(S >= 0, np.interp(S, se, x), np.interp(-S, si, x)); LA[j] = se[-1], si[-1]
EXT = S >= 0                                          # extrados (face avant)
ST = ((R - C.D_STATION) / C._K)[:, None].astype(np.float32); K = C._K
long_ = np.where(EXT, LA[:, :1], LA[:, 1:])


def limite_bande(pts):
    f, s = [p[1] for p in pts], [p[0] for p in pts]
    pente = np.gradient(np.interp(FR, f, s), axis=1) * PX * K
    return (ST - np.interp(FR, f, s)) * K / np.sqrt(1 + np.clip(pente, -3, 3) ** 2)


d_arg, d_noir, d_blanc = (limite_bande(b) for b in (C.BANDE_ARGENT, C.BANDE_NOIRE, C.BANDE_BLANCHE))
ondule = bruit(N, L, 34, 34, 3, 5) * .012                                      # bord des bandes legerement use
argent = aa(d_arg + ondule) * EXT
blanc = aa(np.minimum(d_blanc, -d_noir) + ondule) * EXT

# bouclier metallique du bord d'attaque
b_ext = np.interp(ST[:, 0], [p[0] for p in C.BOUCLIER_EXTRADOS], [p[1] for p in C.BOUCLIER_EXTRADOS])
xa, xf = C.bords(R); b_int = np.clip((xa - np.interp(R, C.BOUCLIER_R, C.BOUCLIER_X)) / (xa - xf), .05, .9)
larg = np.where(EXT, b_ext[:, None], b_int[:, None])
d_bouc = np.minimum((larg - FR) * long_, (ST - C.BOUCLIER_FIN) * K)
bouc = aa(d_bouc)

# degivreur en caoutchouc : du bouclier jusqu'au pied, coin exterieur arrondi
dg = np.interp(ST[:, 0], [p[0] for p in C.DEGIVREUR], [p[1] for p in C.DEGIVREUR])[:, None] * np.where(EXT, 1.0, .86)
u = (dg - FR) * long_
v = (np.interp(FR, [0, .098, .27, 1], [C.BOUCLIER_FIN, C.BOUCLIER_FIN, C.DEGIVREUR_FIN, C.DEGIVREUR_FIN]) - ST) * K
rc = .42
d_deg = np.where((u < rc) & (v < rc), rc - np.hypot(np.minimum(u - rc, 0), np.minimum(v - rc, 0)), np.minimum(u, v))
deg = aa(d_deg) * (1 - bouc)
bande_joint = aa(np.minimum(d_deg + .46, .02 - d_deg)) * (1 - bouc)             # cordon d'etancheite autour du degivreur

# ------------------------------------------------------------------ bruits communs
n_gr, n_mo, n_fin = bruit(N, L, 420, 260, 5, 1), bruit(N, L, 60, 60, 4, 2), bruit(N, L, 7, 7, 2, 3)
n_corde = bruit(N, L, 5, 160, 3, 4)                                            # trainees dans le sens de l'ecoulement
grain = bruit(N, L, 9, 9, 3, 6)

# peinture de base noir satine
base = np.array([.0180, .0189, .0208], np.float32)
c = base * (1 + .05 * n_gr + .035 * n_mo + .035 * n_fin)[..., None]
rug = .405 + .009 * n_gr + .009 * n_mo + .009 * n_fin
met = np.zeros((N, L), np.float32)
h = .00022 * bruit(N, L, 11, 11, 2, 7)                                         # peau d'orange
# erosion derriere le bouclier : trainees plus claires
ero = np.exp(-np.maximum((FR - larg) * long_, 0) / 1.1) * (ST > C.BOUCLIER_FIN) * EXT * np.clip(.35 + .5 * n_corde, 0, 1.4)
c += (ero * .016)[..., None]; rug += .05 * ero

# bandes de bout : argent use et mouchete, blanc casse
bord_us = np.clip(1.6 - np.abs(FR - .5) * 1.0 + 0 * FR, 0, 2)
us_arg = np.clip((grain * .75 + n_mo * .55 + n_corde * .35 + np.clip((ST - 43.2) / .8, 0, 1) * .9 + np.clip((.22 - FR) / .12, 0, 1) * .8 - .55) * 1.5, 0, 1)
us_bl = np.clip((grain * .7 + n_mo * .5 + np.clip((.17 - FR) / .08, 0, 1) * .9 - 1.35) * 1.6, 0, 1)
arg = np.array([.47, .475, .465], np.float32) * (1 + .06 * n_mo + .05 * n_corde)[..., None]
arg = arg * (1 - us_arg[..., None] * .80) + np.array([.055, .056, .058], np.float32) * us_arg[..., None] * .80
bla = np.array([.60, .60, .575], np.float32) * (1 + .05 * n_mo)[..., None]
bla = bla * (1 - us_bl[..., None] * .85) + base * 2.2 * us_bl[..., None] * .85
for m, k, r_, hh in ((argent, arg, .50, us_arg), (blanc, bla, .46, us_bl)):
    c = c * (1 - m[..., None]) + k * m[..., None]; rug = rug * (1 - m) + (r_ + .08 * hh) * m; h += m * (.0011 - .0011 * hh)

# degivreur et cordon
cj = np.array([.0145, .0150, .0162], np.float32) * (1 + .06 * n_mo)[..., None]
c = c * (1 - bande_joint[..., None]) + cj * bande_joint[..., None]; rug = rug * (1 - bande_joint) + (.33 + .02 * n_mo) * bande_joint
h += .012 * rampe(d_deg + .46, .05) * (1 - bouc) * (d_deg < 0) + .012 * (d_deg >= 0) * (1 - bouc)
cd = np.array([.0112, .0114, .0120], np.float32) * (1 + .10 * n_gr + .06 * n_mo)[..., None]
frot = np.clip(n_corde * .5 + n_mo * .4 - .75, 0, 1); cd = cd + (frot * .006)[..., None]
c = c * (1 - deg[..., None]) + cd * deg[..., None]; rug = rug * (1 - deg) + (.49 + .012 * n_gr + .012 * n_mo + .03 * frot) * deg
h += (.050 * rampe(d_deg, .10) + .0006 * n_mo) * (1 - bouc)

# bouclier : metal gris mat, stries et petits impacts
imp = np.clip(grain * .8 + n_fin * .5 - 2.1, 0, 1)
cb = np.array([.300, .299, .294], np.float32) * (1 + .055 * n_mo + .05 * n_corde + .03 * n_gr)[..., None] * (1 - .35 * imp)[..., None]
c = c * (1 - bouc[..., None]) + cb * bouc[..., None]; rug = rug * (1 - bouc) + (.49 + .02 * n_mo + .025 * n_corde + .08 * imp) * bouc
met = met * (1 - bouc) + .92 * bouc; h += .016 * rampe(d_bouc, .035) - .0010 * imp * bouc
trait = np.exp(-(d_bouc / .018) ** 2); c *= (1 - .45 * trait)[..., None]      # joint du bord du bouclier
trait = np.exp(-(d_deg / .016) ** 2) * (1 - bouc); c *= (1 - .35 * trait)[..., None]

# impacts de gravillons sur l'extrados, surtout vers le pied et le bord d'attaque
rng = np.random.default_rng(11); eclats = np.zeros((N, L), np.float32)
for _ in range(46):
    r = 12 + 26 * rng.random() ** 1.25; x, se, si = C.developpe(r); f = .10 + .55 * rng.random() ** 1.6
    x0, y0, q = U0 + PX * np.interp(f, x, se), V0 + PX * (r - C.R_DEBUT_COMPOSITE), .6 + 1.5 * rng.random() ** 2
    j, i = int(y0), int(x0); yy, xx = np.mgrid[j - 5:j + 6, i - 5:i + 6]
    eclats[j - 5:j + 6, i - 5:i + 6] = np.maximum(eclats[j - 5:j + 6, i - 5:i + 6], np.clip(q + .5 - np.hypot(xx - x0, (yy - y0) * 1.3), 0, 1))
eclats *= (1 - bouc) * (1 - deg); c = c * (1 - .8 * eclats[..., None]) + .19 * .8 * eclats[..., None]; h -= .002 * eclats; rug += .12 * eclats


# ------------------------------------------------------------------ autocollant, redessine d'apres la video
def police(nom, t):
    return ImageFont.truetype(os.path.join(POLICES, nom), t)


def mot(txt, nom, larg, haut, incl=.0, coul=(243, 242, 238)):
    """Texte mis exactement a la taille voulue (pixels), avec inclinaison."""
    f = police(nom, 300); x0, y0, x1, y1 = f.getbbox(txt); im = Image.new("L", (x1 - x0 + 8, y1 - y0 + 8), 0)
    ImageDraw.Draw(im).text((4 - x0, 4 - y0), txt, font=f, fill=255)
    l_ = max(1, round(larg - incl * haut)); im = im.resize((l_, round(haut)), Image.LANCZOS)
    g = Image.new("L", (round(larg), round(haut)), 0); g.paste(im, (0, 0))
    if incl:
        g = g.transform(g.size, Image.AFFINE, (1, incl, -incl * haut, 0, 1, 0), Image.BICUBIC)
    out = Image.new("RGBA", g.size, coul + (0,)); out.putalpha(g); return out


def autocollant(e=4):
    a, b = C.AUTOCOLLANT["demi_long"], C.AUTOCOLLANT["demi_large"]; q = PX * e; m = .12
    W, H = round((2 * a + 2 * m) * q), round((2 * b + 2 * m) * q); cx, cy = W / 2, H / 2
    yy, xx = np.mgrid[0:H, 0:W]; X, Y = (xx + .5 - cx) / q, (cy - yy - .5) / q

    def ell(a_, b_):
        f = np.hypot(X / a_, Y / b_); g = np.hypot(X / a_**2, Y / b_**2) / np.maximum(f, 1e-6)
        return np.clip((1 - f) / np.maximum(g, 1e-6) * q + .5, 0, 1)
    dehors, dedans = ell(a, b), ell(a - .095, b - .095)
    t = math.radians(14.2); band = np.clip((.29 - np.abs(-X * math.sin(t) + Y * math.cos(t))) * q + .5, 0, 1)
    or_ = np.array([188, 157, 110.]) * (1 + .05 * Y[..., None] / b); rgb = or_ * (1 - band[..., None]) + np.array([211, 36, 58.]) * band[..., None]
    rgb = np.array([243, 242, 238.]) * (1 - dedans[..., None]) + rgb * dedans[..., None]
    ang = np.degrees(np.arctan2(Y / b, X / a)); ouvre = np.clip((41 - np.abs(ang - 90)) / 1.0, 0, 1)      # lisere ouvert pour la devise
    al = np.maximum(dehors * (1 - ouvre), dedans)
    im = Image.fromarray(np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8), "RGBA")

    def colle(m_, x, y):                                                       # x, y : coin bas gauche en pouces
        im.alpha_composite(m_, (round(cx + x * q), round(cy - y * q - m_.height)))
    colle(mot("HARTZELL", "arialbd.ttf", 3.34 * q, .44 * q, .24), -1.67, -.19)
    colle(mot("PROPELLER", "arialbd.ttf", 2.08 * q, .215 * q, .24), -1.17, -.60)
    # devise le long du bord superieur
    txt = "BUILT ON HONOR"; f = police("arialbd.ttf", round(.235 * q)); larg_ = [f.getlength(k) for k in txt]; A, B = a - .035, b - .035
    th = np.radians(np.linspace(132, 48, 2000)); px_, py_ = A * np.cos(th), B * np.sin(th); arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(px_), np.diff(py_)))]) * q
    pas = (arc[-1] - sum(larg_)) / (len(txt) - 1); s = 0.0
    for k, w in zip(txt, larg_):
        i = int(np.searchsorted(arc, s + w / 2)); s += w + pas
        if k == " ":
            continue
        t_ = th[min(i, 1999)]; nx, ny = math.cos(t_) / A, math.sin(t_) / B; inc = math.degrees(math.atan2(nx, ny))
        g = Image.new("RGBA", (round(.5 * q), round(.5 * q)), (243, 242, 238, 0)); ImageDraw.Draw(g).text((.25 * q, .25 * q), k, font=f, fill=(243, 242, 238, 255), anchor="mm")
        g = g.rotate(-inc, Image.BICUBIC); im.alpha_composite(g, (round(cx + A * math.cos(t_) * q - .25 * q), round(cy - B * math.sin(t_) * q - .25 * q)))
    return im.resize((W // e, H // e), Image.LANCZOS)


ac = autocollant(); ac.save(os.path.join(T, "autocollant.png"))
ac = ac.rotate(90, expand=True)                       # lecture du pied vers le bout, haut des lettres vers le bord d'attaque
r = C.r_station(C.AUTOCOLLANT["station"]); x, se, si = C.developpe(r)
x0 = round(U0 + PX * np.interp(C.AUTOCOLLANT["fraction"], x, se) - ac.width / 2); y0 = round(V0 + PX * (r - C.R_DEBUT_COMPOSITE) - ac.height / 2)
A = np.asarray(ac, np.float32)[::-1] / 255; al = A[..., 3:4]; z = (slice(y0, y0 + ac.height), slice(x0, x0 + ac.width))
al = al * np.clip(1.25 - .22 * np.clip(grain[z] + n_mo[z] - 1.1, 0, 2)[..., None], 0, 1)          # legere usure
c[z] = c[z] * (1 - al) + lineaire(A[..., :3]) * al; rug[z] = rug[z] * (1 - al[..., 0]) + .30 * al[..., 0]; h[z] += .004 * ND.gaussian_filter(al[..., 0], .7)


# ------------------------------------------------------------------ normales de la pale, convention DirectX
def normales(h, px):
    gy, gx = np.gradient(h * px); n = np.stack([-gx, gy, np.ones_like(h)], -1)      # vert inverse
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


hh = ND.gaussian_filter(h, .6); nor = normales(hh, PX) * .5 + .5


# ------------------------------------------------------------------ assemblage de l'atlas
def lis(nom, mode="RGB"):
    im = Image.open(os.path.join(T, nom + ".png")).convert(mode)
    if im.width != (N if nom.startswith("meca") else N // 2):
        im = im.resize((N, N) if nom.startswith("meca") else (N // 2, N // 2), Image.BICUBIC); print("  agrandi :", nom)
    return np.asarray(im, np.float32)[::-1] / 255


def ecris(a, nom, dossier=SORTIE):
    os.makedirs(dossier, exist_ok=True); a = np.clip(a[::-1] * 255 + .5, 0, 255).astype(np.uint8); Image.fromarray(a).save(os.path.join(dossier, nom), optimize=False, compress_level=6)
    print("  ", nom, a.shape)


def pastille(M, z, val):
    x, y, w, h_ = z; M[y:y + h_, x:x + w] = val


mc, mo, mn, ma = lis("meca_couleur"), lis("meca_orm"), lis("meca_normale"), lis("meca_ao", "L")
occ = .12 + .88 * ma; occ[:, :L] = np.maximum(occ[:, :L], .35)
coul = mc.copy(); coul[:, :L] = srgb(c)
orm = np.dstack([occ, mo[..., 1], mo[..., 2]]); orm[:, :L, 1] = np.clip(rug, .05, .95); orm[:, :L, 2] = met
norm = mn.copy(); norm[:, :L] = nor

# plaque du cylindre
x, y, w, h_ = C.ETIQUETTE_PX; e = 4; et = Image.new("RGB", (w * e, h_ * e), (226, 226, 220)); d = ImageDraw.Draw(et)
d.rectangle((5 * e, 5 * e, (w - 6) * e, (h_ - 6) * e), outline=(28, 28, 30), width=2 * e)
fg, fm, fp = police("arialbd.ttf", 21 * e), police("arialbd.ttf", 15 * e), police("arial.ttf", 11 * e)
d.text((w * e / 2, 25 * e), "HARTZELL PROPELLER INC.", font=fg, fill=(28, 28, 30), anchor="mm"); d.text((w * e / 2, 45 * e), "PIQUA, OHIO  U.S.A.", font=fp, fill=(28, 28, 30), anchor="mm")
d.line((14 * e, 57 * e, (w - 14) * e, 57 * e), fill=(28, 28, 30), width=e)
for i, (a_, b_) in enumerate((("HUB MODEL", "5D31-NK366B1"), ("HUB SERIAL NO.", ""), ("BLADE MODEL", "86DB01B"), ("BLADE SERIAL NO.", ""))):
    yy = (75 + 26 * i) * e; d.text((18 * e, yy), a_, font=fp, fill=(28, 28, 30), anchor="lm"); d.text((132 * e, yy), b_, font=fm, fill=(28, 28, 30), anchor="lm")
    d.line((128 * e, yy + 9 * e, (w - 18) * e, yy + 9 * e), fill=(110, 110, 110), width=e)
et = np.asarray(et.resize((w, h_), Image.LANCZOS), np.float32)[::-1] / 255; vo = occ[y:y + h_, x:x + w].copy()
pastille(coul, C.ETIQUETTE_PX, et); pastille(norm, C.ETIQUETTE_PX, (.5, .5, 1)); orm[y:y + h_, x:x + w] = np.dstack([np.maximum(vo, .8), np.full_like(vo, .38), np.zeros_like(vo)])
for z, col, ru, me in ((C.TEINTE_CONE_NOIR, (.0135, .0135, .0145), .31, 0), (C.TEINTE_CONE_POLI, (.86, .865, .875), .08, 1)):
    pastille(coul, z, srgb(np.array(col))); pastille(orm, z, (1, ru, me)); pastille(norm, z, (.5, .5, 1))
ecris(coul, "TBM960_HELICE_ALBD.png"); ecris(orm, "TBM960_HELICE_COMP.png"); ecris(norm, "TBM960_HELICE_NORM.png")

# cone : noir satine par defaut, poli miroir en variante de livree (memes noms de fichiers)
POLI = os.path.join(os.path.dirname(SORTIE), os.path.basename(SORTIE) + ".CONE_POLI")
pastille(coul, C.TEINTE_CONE_NOIR, srgb(np.array((.86, .865, .875)))); pastille(orm, C.TEINTE_CONE_NOIR, (1, .08, 1))      # cone de la version haute vitesse
ecris(coul, "TBM960_HELICE_ALBD.png", POLI); ecris(orm, "TBM960_HELICE_COMP.png", POLI)
ca, cn = lis("cone_ao", "L"), lis("cone_normale"); co = .15 + .85 * ca
for nom, dossier in (("noir", SORTIE), ("poli", POLI)):
    o = lis("cone_orm_" + nom); ecris(lis("cone_couleur_" + nom), "TBM960_CONE_ALBD.png", dossier); ecris(np.dstack([co, o[..., 1], o[..., 2]]), "TBM960_CONE_COMP.png", dossier)
ecris(cn, "TBM960_CONE_NORM.png")
print("peinture terminee")
