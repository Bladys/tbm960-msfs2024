# -*- coding: utf-8 -*-
"""Peint les pales, l'autocollant et la plaque du cylindre, puis assemble les textures finales.
python peindre.py <dossier de travail> <dossier texture>      (numpy, pillow, scipy)
Couleur 4096 ; occlusion, rugosite, metal et relief 2048 (PLEIN=1 dans l'environnement : tout en 4096). Chaque image est ecrite a cote puis mise en place d'un coup : les anciennes sont des liens partages avec les copies stables."""
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ND
from scipy.spatial import cKDTree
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
RL = R[:, None].astype(np.float32); SA = np.abs(S)[None, :].astype(np.float32)      # rayon ; pouces developpes depuis le bord d'attaque
xa, xf = (q[:, None].astype(np.float32) for q in C.bords(R)); XP = xa - FR * (xa - xf)      # abscisse sur la pale vue de profil


def bord_droit(b):
    """Distance signee, positive vers le bout, a la droite qui joint le bord d'attaque au rayon b[0] et le bord de fuite au rayon b[1], pale vue de profil."""
    x0, x1 = float(C.bords(b[0])[0]), float(C.bords(b[1])[1]); m = (b[1] - b[0]) / (x1 - x0)
    return (RL - b[0] - m * (XP - x0)) / math.sqrt(1 + m * m)


def coin(u, v, rc):
    """Distance signee a un rectangle au coin arrondi, u et v etant les distances aux deux bords."""
    return np.where((u < rc) & (v < rc), rc - np.hypot(np.minimum(u - rc, 0), np.minimum(v - rc, 0)), np.minimum(u, v))


# deux bandes blanches a bords droits et nets ; petits eclats au bord d'attaque
d_arg, d_noir, d_blanc = (bord_droit(b) for b in (C.BANDE_ARGENT, C.BANDE_NOIRE, C.BANDE_BLANCHE))
blanc = aa(np.maximum(d_arg, np.minimum(d_blanc, -d_noir))) * EXT

# filet de metal du bord d'attaque : largeur constante, mesuree d'equerre au bord sur la pale vue de profil ; au coin arrondi du bout, son bord file droit
rr = np.linspace(C.R_DEBUT_COMPOSITE, C.R_POINTE + 1, 4000); pres = EXT[None, :] & (SA < 3.0) & (RL > C.BOUCLIER_DEBUT - 1); D_BA = np.full((N, L), 9.0, np.float32)
xb = np.where(rr < 43.0, C.bords(rr)[0], C.bords(43.0)[0] + (rr - 43.0) * (C.bords(43.0)[0] - C.bords(40.0)[0]) / 3)
D_BA[pres] = cKDTree(np.c_[xb, rr]).query(np.c_[XP[pres], np.broadcast_to(RL, (N, L))[pres]])[0]
d_bouc = np.minimum(np.where(EXT, C.BOUCLIER_LARGE - D_BA, C.BOUCLIER_DOS - SA), RL - C.BOUCLIER_DEBUT)
bouc = aa(d_bouc)

# degivreur : film mat, caoutchouc au bout presque d'equerre, tapis chauffant plus epais et ses fines nervures en travers
av_ar = lambda q: np.where(EXT, q[0], q[1])[None, :] - SA
d_film = coin(av_ar(C.DEGIVREUR_FILM), C.DEGIVREUR_FIN_FILM - RL, .30); film = aa(d_film)
d_bout = C.DEGIVREUR_FIN[0] + (C.DEGIVREUR_FIN[1] - C.DEGIVREUR_FIN[0]) * np.minimum(SA / np.where(EXT, *C.DEGIVREUR)[None, :], 1) - RL
d_deg = coin(av_ar(C.DEGIVREUR), d_bout, .25); deg = aa(d_deg)
d_tapis = coin(av_ar(C.DEGIVREUR_TAPIS), C.DEGIVREUR_FIN_TAPIS - RL, .55)
rng = np.random.default_rng(23); plis = np.zeros((N, L), np.float32); q = 12.6
while q < 21.9:                                       # nervures fines, serrees et irregulieres ; les plus marquees a leur place
    fort = [z for z in C.DEGIVREUR_PLIS if q <= z < q + .36]; r_ = fort[0] if fort else q + .08 * rng.random()
    a_, e_, i_, d0 = (1.0, .034, .06, .10) if fort else (.28 + .40 * rng.random(), .024 + .012 * rng.random(), .10 * rng.standard_normal(), .15 + .75 * rng.random())
    plis = np.maximum(plis, a_ * np.exp(-((RL - r_ - i_ * (SA - .8) - .012 * np.sin(5 * SA + 9 * r_)) / e_) ** 2) * rampe(SA - d0, .30)); q = r_ + (.22 if fort else .20 + .16 * rng.random())
plis = plis * rampe(d_tapis - .04, .16) * np.where(EXT, .55, 1.0)[None, :]

# ------------------------------------------------------------------ bruits communs
n_gr, n_mo, n_fin = bruit(N, L, 420, 260, 5, 1), bruit(N, L, 60, 60, 4, 2), bruit(N, L, 7, 7, 2, 3)
grain = bruit(N, L, 9, 9, 3, 6)

# peinture de base : noir satine devant ; derriere, face que voit le pilote, noir mat contre l'eblouissement. Teinte et brillant unis : ni nuage, ni difference quand la livree recopie un carreau de peinture
RUG_AV, RUG_AR = .40, .78
base = np.array([.0181, .0184, .0192], np.float32); mat_ar = np.clip(.5 - S * PX / 2.5, 0, 1).astype(np.float32)[None, :]      # 1 derriere, 0 devant ; limite sur le bord d'attaque
c = (base * (1 - mat_ar[..., None]) + np.array([.0200, .0202, .0208], np.float32) * mat_ar[..., None]) * (1 + .006 * n_fin)[..., None]
rug = RUG_AV + (RUG_AR - RUG_AV) * mat_ar + .003 * n_fin
met = np.zeros((N, L), np.float32)
h = .00022 * bruit(N, L, 11, 11, 2, 7)                                         # peau d'orange

# bandes de bout : blanc uni, deux petits eclats contre le filet de metal
us_bl = np.zeros((N, L), np.float32)
for r, d, a_, b_ in ((44.05, .62, .070, .030), (40.62, .61, .055, .022)):
    y0 = V0 + PX * (r - C.R_DEBUT_COMPOSITE); x0 = int(np.argmin(np.where(EXT & (S < 3), np.abs(D_BA[int(y0)] - d), 9))); z = (slice(int(y0) - 12, int(y0) + 13), slice(x0 - 12, x0 + 13)); yy, xx = np.mgrid[z]
    q = np.hypot((xx - x0) / (a_ * PX), (yy - y0) / (b_ * PX)) + .22 * n_fin[z]; us_bl[z] = np.maximum(us_bl[z], np.clip((1.05 - q) * 3, 0, 1))
bla = np.array([.600, .600, .575], np.float32) * (1 + .004 * n_mo)[..., None]
bla = bla * (1 - us_bl[..., None] * .9) + base * 1.6 * us_bl[..., None] * .9
c = c * (1 - blanc[..., None]) + bla * blanc[..., None]; rug = rug * (1 - blanc) + (.37 + .008 * n_mo + .10 * us_bl) * blanc; h += blanc * (.0011 - .0011 * us_bl)

# degivreur : film mat, caoutchouc un peu plus clair que la peinture a l'ombre (N330KT), bout en biseau, tapis chauffant et nervures (epaisseurs estimees)
c *= (1 + .14 * film)[..., None]; rug = rug * (1 - film) + (np.maximum(rug, .50)) * film; h += .0018 * rampe(d_film, .02)
cd = np.array([.0165, .0166, .0168], np.float32) * (1 + .012 * n_mo + .010 * n_fin)[..., None]
c = c * (1 - deg[..., None]) + cd * deg[..., None]; rug = rug * (1 - deg) + (.48 + .24 * mat_ar + .008 * n_mo + .03 * rampe(d_tapis, .1)) * deg      # caoutchouc : plus noir que la laque de devant, avec un reflet doux le long du bord (photo 4ycod7) ; repeint en mat derriere
h += .040 * np.minimum(rampe(d_deg, .11), rampe(d_bout, .28)) + .030 * rampe(d_tapis, .16) + (.0004 * n_mo) * deg + .0075 * plis

# filet de metal du bord d'attaque : gris satine uni
imp = np.clip(grain * .8 + n_fin * .5 - 2.6, 0, 1)
cb = np.array([.300, .299, .294], np.float32) * (1 + .010 * n_mo)[..., None] * (1 - .25 * imp)[..., None]
c = c * (1 - bouc[..., None]) + cb * bouc[..., None]; rug = rug * (1 - bouc) + (.42 + .015 * n_mo + .06 * imp) * bouc
met = met * (1 - bouc) + .92 * bouc; h += .009 * rampe(d_bouc, .035) * EXT - .0008 * imp * bouc
trait = np.exp(-(d_bouc / .012) ** 2) * EXT; c *= (1 - .35 * trait)[..., None]      # joint du bord du filet
trait = np.exp(-(d_deg / .018) ** 2) + .35 * np.exp(-(d_film / .012) ** 2); c *= (1 - .45 * trait)[..., None]

# quelques impacts de gravillons a peine visibles sur l'extrados, vers le pied et le bord d'attaque
rng = np.random.default_rng(11); eclats = np.zeros((N, L), np.float32)
for _ in range(16):
    r = 13 + 25 * rng.random() ** 1.25; x, se, si = C.developpe(r); f = .10 + .55 * rng.random() ** 1.6
    x0, y0, q = U0 + PX * np.interp(f, x, se), V0 + PX * (r - C.R_DEBUT_COMPOSITE), .5 + .9 * rng.random() ** 2
    j, i = int(y0), int(x0); yy, xx = np.mgrid[j - 5:j + 6, i - 5:i + 6]
    eclats[j - 5:j + 6, i - 5:i + 6] = np.maximum(eclats[j - 5:j + 6, i - 5:i + 6], np.clip(q + .5 - np.hypot(xx - x0, (yy - y0) * 1.3), 0, 1))
eclats *= (1 - bouc) * (1 - deg) * (1 - blanc); c = c * (1 - .45 * eclats[..., None]) + .10 * .45 * eclats[..., None]; h -= .002 * eclats; rug += .10 * eclats

# repere jaune de la face arriere, a la station de mesure du calage : trait parallele a la corde
g = C.REPERE_JAUNE; x, se, si = C.developpe(g["r"]); d_j = coin(g["long"] / 2 - np.abs(SA - float(np.interp(g["fraction"], x, si))), g["large"] / 2 - np.abs(RL - g["r"]), .05)
ja = aa(d_j) * (~EXT); c = c * (1 - ja[..., None]) + np.array([.831, .515, .021], np.float32) * (1 + .02 * n_mo)[..., None] * ja[..., None]; rug = rug * (1 - ja) + .40 * ja; h += .0011 * ja


# ------------------------------------------------------------------ autocollant, redessine d'apres la photo de N330KT : ovale a lisere blanc complet, sans devise ; avec la devise pour la livree a cone noir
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


def autocollant(e=4, devise=False):                                            # devise : version de l'avion de la video, gardee avec le cone noir
    a, b = C.AUTOCOLLANT["demi_long"], C.AUTOCOLLANT["demi_large"]; q = PX * e; m = .12
    W, H = round((2 * a + 2 * m) * q), round((2 * b + 2 * m) * q); cx, cy = W / 2, H / 2
    yy, xx = np.mgrid[0:H, 0:W]; X, Y = (xx + .5 - cx) / q, (cy - yy - .5) / q

    def ell(a_, b_):
        f = np.hypot(X / a_, Y / b_); g = np.hypot(X / a_**2, Y / b_**2) / np.maximum(f, 1e-6)
        return np.clip((1 - f) / np.maximum(g, 1e-6) * q + .5, 0, 1)
    dehors, dedans = ell(a, b), ell(a - .17, b - .17)
    t = math.radians(18.0); band = np.clip((.34 - np.abs(-X * math.sin(t) + Y * math.cos(t))) * q + .5, 0, 1)
    or_ = np.array([172, 139, 76.]) * (1 + .05 * Y[..., None] / b); rgb = or_ * (1 - band[..., None]) + np.array([208, 33, 45.]) * band[..., None]
    rgb = np.array([243, 242, 238.]) * (1 - dedans[..., None]) + rgb * dedans[..., None]
    ang = np.degrees(np.arctan2(Y / b, X / a)); ouvre = np.clip((45.5 - np.abs(ang - 90)) / 1.0, 0, 1) * devise      # lisere ouvert pour la devise
    im = Image.fromarray(np.dstack([rgb, np.maximum(dehors * (1 - ouvre), dedans) * 255]).clip(0, 255).astype(np.uint8), "RGBA")

    def colle(m_, x, y):                                                       # x, y : coin bas gauche en pouces
        im.alpha_composite(m_, (round(cx + x * q), round(cy - y * q - m_.height)))
    colle(mot("HARTZELL", "arialbd.ttf", 3.56 * q, .47 * q, .24), -1.80, -.285)
    colle(mot("PROPELLER", "arialbd.ttf", 2.32 * q, .225 * q, .24), -1.16, -.80)
    txt = "BUILT ON HONOR" * devise; f = police("arialbd.ttf", round(.235 * q)); larg_ = [f.getlength(k) for k in txt]; A, B = a - .035, b - .035      # devise le long du bord superieur
    th = np.radians(np.linspace(132, 48, 2000)); px_, py_ = A * np.cos(th), B * np.sin(th); arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(px_), np.diff(py_)))]) * q
    pas = (arc[-1] - sum(larg_)) / max(len(txt) - 1, 1); s = 0.0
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
av = np.asarray(autocollant(devise=True).rotate(90, expand=True), np.float32)[::-1] / 255
r = C.r_station(C.AUTOCOLLANT["station"]); x, se, si = C.developpe(r)
x0 = round(U0 + PX * np.interp(C.AUTOCOLLANT["fraction"], x, se) - ac.width / 2); y0 = round(V0 + PX * (r - C.R_DEBUT_COMPOSITE) - ac.height / 2)
A = np.asarray(ac, np.float32)[::-1] / 255; al = A[..., 3:4]; z = (slice(y0, y0 + ac.height), slice(x0, x0 + ac.width))
cv = c[z] * (1 - av[..., 3:4]) + lineaire(av[..., :3]) * av[..., 3:4]; rv = rug[z] * (1 - av[..., 3]) + .30 * av[..., 3]
c[z] = c[z] * (1 - al) + lineaire(A[..., :3]) * al; rug[z] = rug[z] * (1 - al[..., 0]) + .30 * al[..., 0]; h[z] += .004 * ND.gaussian_filter(al[..., 0], .7)


# ------------------------------------------------------------------ normales de la pale, convention DirectX
def normales(h, px):
    gy, gx = np.gradient(h * px); n = np.stack([-gx, gy, np.ones_like(h)], -1)      # vert inverse
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


hh = ND.gaussian_filter(h, .6); nor = normales(hh, PX) * .5 + .5


# ------------------------------------------------------------------ assemblage de l'atlas
def lis(nom, mode="RGB"):
    im = Image.open(os.path.join(T, nom + ".png")).convert(mode)                   # une cuisson d'essai (ATLAS=1024 ou 2048) est agrandie
    if im.width != (N if nom.startswith("meca") else N // 2):
        im = im.resize((N, N) if nom.startswith("meca") else (N // 2, N // 2), Image.BICUBIC); print("  agrandi :", nom)
    return np.asarray(im, np.float32)[::-1] / 255


def reduit(a, relief=False):
    """Moitie de la taille, moyenne de quatre pixels ; un relief est remis a la longueur 1."""
    a = .25 * (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2])
    if relief:
        n = a * 2 - 1; a = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6) * .5 + .5
    return a


def ecris(a, nom, dossier=SORTIE):
    if a.shape[0] == 4096 and not nom.endswith("_ALBD.png") and not os.environ.get("PLEIN"):
        a = reduit(a, nom.endswith("_NORM.png"))
    os.makedirs(dossier, exist_ok=True); a = np.clip(a[::-1] * 255 + .5, 0, 255).astype(np.uint8); f = os.path.join(dossier, nom); Image.fromarray(a).save(f + ".neuf", "PNG", optimize=False, compress_level=6); os.replace(f + ".neuf", f)
    print("  ", nom, a.shape)


def pastille(M, z, val):
    x, y, w, h_ = z; M[y:y + h_, x:x + w] = val


mc, mo, mn, ma = lis("meca_couleur"), lis("meca_orm"), lis("meca_normale"), lis("meca_ao", "L")
occ = .04 + .96 * ma; occ[:, :L] = np.maximum(occ[:, :L], .35)
ombre = np.clip(ma / .42, 0, 1); ombre = .22 + .78 * ombre * ombre * (3 - 2 * ombre)      # fond des decoupes : noir en photo ; l'occlusion seule laisse passer trop de ciel dans le jeu
coul = srgb(lineaire(mc) * ombre[..., None]); coul[:, :L] = srgb(c)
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
pastille(coul, C.TEINTE_CONE, srgb(np.array(C.CONE_POLI[0]))); pastille(orm, C.TEINTE_CONE, (1, *C.CONE_POLI[1:])); pastille(norm, C.TEINTE_CONE, (.5, .5, 1))
ecris(coul, "TBM960_HELICE_ALBD.png"); ecris(orm, "TBM960_HELICE_COMP.png"); ecris(norm, "TBM960_HELICE_NORM.png")

# cone : poli miroir par defaut, comme sur F-HAHF et OE-EMH dont la peinture est celle du capot ; noir satine en variante de livree (memes noms de fichiers)
NOIR = os.path.join(os.path.dirname(SORTIE), os.path.basename(SORTIE) + ".CONE_NOIR")
pastille(coul, C.TEINTE_CONE, srgb(np.array(C.CONE_NOIR[0]))); pastille(orm, C.TEINTE_CONE, (1, *C.CONE_NOIR[1:]))      # cone de la version haute vitesse
coul[z] = srgb(cv); orm[z + (1,)] = np.clip(rv, .05, .95)                       # logo a devise : l'avion de la video a le cone noir et cette version
ecris(coul, "TBM960_HELICE_ALBD.png", NOIR); ecris(orm, "TBM960_HELICE_COMP.png", NOIR)
ca, cn = lis("cone_ao", "L"), lis("cone_normale"); co = .15 + .85 * ca
for nom, dossier in (("poli", SORTIE), ("noir", NOIR)):
    o = lis("cone_orm_" + nom); ecris(lis("cone_couleur_" + nom), "TBM960_CONE_ALBD.png", dossier); ecris(np.dstack([co, o[..., 1], o[..., 2]]), "TBM960_CONE_COMP.png", dossier)
ecris(cn, "TBM960_CONE_NORM.png")
import bords                                                                   # le fond noir du cone faisait des traits sombres sur ses coutures, de loin
for dossier in (SORTIE, NOIR): print("bords du cone :", bords.cone(dossier))
print("peinture terminee")
