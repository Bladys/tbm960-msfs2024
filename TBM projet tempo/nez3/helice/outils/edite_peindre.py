import sys
B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/src/"
class Ed:
    def __init__(s,f): s.f=B+f; b=open(s.f,"rb").read(); s.c=b"\r\n" in b; s.t=b.decode("utf-8").replace("\r\n","\n")
    def r(s,a,n):
        assert s.t.count(a)==1,(s.f,s.t.count(a),a[:90]); s.t=s.t.replace(a,n)
    def fin(s): open(s.f,"wb").write((s.t.replace("\n","\r\n") if s.c else s.t).encode("utf-8")); print("ok",s.f)
e=Ed("cotes.py")
e.r('''# epaisseur relative [E], rond au pied
epaisseur = _pchip([7.0, 7.6, 8.5, 9.5, 10.5, 11.5, 12.5, 14.5, 16.5, 19.5, 22.5, 26.5, 30.5, 34.5, 38.5, 42.5, 45.5],
                   [1.0, 1.0, .885, .675, .492, .356, .270, .192, .152, .116, .094, .0745, .062, .054, .048, .044, .041])
''','''# epaisseur relative [E], rond au pied ; pied aminci de 15 % vers R 12 d'apres les largeurs vues sur photo (0 a -18 %)
epaisseur = _pchip([7.0, 7.6, 8.5, 9.5, 10.5, 11.5, 12.5, 14.5, 16.5, 19.5, 22.5, 26.5, 30.5, 34.5, 38.5, 42.5, 45.5],
                   [1.0, 1.0, .820, .564, .391, .278, .215, .165, .140, .113, .094, .0745, .062, .054, .048, .044, .041])
''')
e.fin()
e=Ed("peindre.py")
e.r('''ST = ((R - C.D_STATION) / C._K)[:, None].astype(np.float32); K = C._K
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
''','''RL = R[:, None].astype(np.float32); SA = np.abs(S)[None, :].astype(np.float32)      # rayon ; pouces developpes depuis le bord d'attaque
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

# filet de metal du bord d'attaque : largeur constante, mesuree d'equerre au bord sur la pale vue de profil
rr = np.linspace(C.R_DEBUT_COMPOSITE, C.R_POINTE, 4000); pres = EXT[None, :] & (SA < 3.0) & (RL > C.BOUCLIER_DEBUT - 1); D_BA = np.full((N, L), 9.0, np.float32)
D_BA[pres] = cKDTree(np.c_[C.bords(rr)[0], rr]).query(np.c_[XP[pres], np.broadcast_to(RL, (N, L))[pres]])[0]
d_bouc = np.minimum(np.where(EXT, C.BOUCLIER_LARGE - D_BA, C.BOUCLIER_DOS - SA), RL - C.BOUCLIER_DEBUT)
bouc = aa(d_bouc)

# degivreur en caoutchouc : collerette plate et tapis chauffant en relief, bout d'equerre
u = np.where(EXT, C._pchip(*zip(*C.DEGIVREUR))(R)[:, None], C.DEGIVREUR_DOS) - SA; v = C.DEGIVREUR_FIN - RL; cu, cv = C.DEGIVREUR_COLLERETTE
d_deg = coin(u, v, .14); deg = aa(d_deg); d_tapis = coin(u - cu, v - cv, .22)
plis = sum(np.exp(-((RL - q - .10 * (SA - 1.0)) / .035) ** 2) for q in C.DEGIVREUR_PLIS) * (~EXT) * rampe(d_tapis - .05, .25)
''')
e.r('''# peinture de base noir satine
base = np.array([.0180, .0189, .0208], np.float32)
''','''# peinture de base noir satine
base = np.array([.0181, .0184, .0192], np.float32)
''')
e.r('''# erosion derriere le bouclier : trainees plus claires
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
''','''# usure tres legere derriere le filet de metal
ero = np.exp(-np.maximum(D_BA - C.BOUCLIER_LARGE, 0) / .7) * (RL > C.BOUCLIER_DEBUT) * EXT * np.clip(.35 + .5 * n_corde, 0, 1.4)
c += (ero * .0022)[..., None]; rug += .025 * ero

# bandes de bout : blanc uni, trois petits eclats contre le filet de metal
us_bl = np.zeros((N, L), np.float32)
for r, d, a_, b_ in ((44.05, .60, .075, .034), (42.55, .57, .050, .026), (40.62, .59, .062, .024)):
    y0 = V0 + PX * (r - C.R_DEBUT_COMPOSITE); x0 = int(np.argmin(np.where(EXT & (S < 3), np.abs(D_BA[int(y0)] - d), 9))); z = (slice(int(y0) - 12, int(y0) + 13), slice(x0 - 12, x0 + 13)); yy, xx = np.mgrid[z]
    q = np.hypot((xx - x0) / (a_ * PX), (yy - y0) / (b_ * PX)) + .22 * n_fin[z]; us_bl[z] = np.maximum(us_bl[z], np.clip((1.05 - q) * 3, 0, 1))
bla = np.array([.700, .692, .660], np.float32) * (1 + .010 * n_mo + .006 * n_gr)[..., None]
bla = bla * (1 - us_bl[..., None] * .9) + base * 1.6 * us_bl[..., None] * .9
c = c * (1 - blanc[..., None]) + bla * blanc[..., None]; rug = rug * (1 - blanc) + (.37 + .008 * n_mo + .10 * us_bl) * blanc; h += blanc * (.0011 - .0011 * us_bl)

# degivreur : bord plat, tapis en relief, plis du tapis sur la face arriere
cd = np.array([.0130, .0131, .0135], np.float32) * (1 + .07 * n_gr + .05 * n_mo)[..., None]
c = c * (1 - deg[..., None]) + cd * deg[..., None]; rug = rug * (1 - deg) + (.47 + .012 * n_gr + .012 * n_mo) * deg
h += .020 * rampe(d_deg, .05) + .034 * rampe(d_tapis, .30) + (.0004 * n_mo) * deg + .0045 * plis

# filet de metal gris mat du bord d'attaque
imp = np.clip(grain * .8 + n_fin * .5 - 2.6, 0, 1)
cb = np.array([.405, .402, .394], np.float32) * (1 + .030 * n_mo + .030 * n_corde + .02 * n_gr)[..., None] * (1 - .30 * imp)[..., None]
c = c * (1 - bouc[..., None]) + cb * bouc[..., None]; rug = rug * (1 - bouc) + (.44 + .015 * n_mo + .02 * n_corde + .08 * imp) * bouc
met = met * (1 - bouc) + .92 * bouc; h += .009 * rampe(d_bouc, .035) * EXT - .0008 * imp * bouc
trait = np.exp(-(d_bouc / .012) ** 2) * EXT; c *= (1 - .35 * trait)[..., None]      # joint du bord du filet
trait = np.exp(-(d_deg / .018) ** 2); c *= (1 - .45 * trait)[..., None]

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
ja = aa(d_j) * (~EXT); c = c * (1 - ja[..., None]) + np.array([.775, .392, .019], np.float32) * (1 + .02 * n_mo)[..., None] * ja[..., None]; rug = rug * (1 - ja) + .40 * ja; h += .0011 * ja
''')
e.r('''from scipy import ndimage as ND
''','''from scipy import ndimage as ND
from scipy.spatial import cKDTree
''')
# autocollant
e.r('''# ------------------------------------------------------------------ autocollant, redessine d'apres la video
''','''# ------------------------------------------------------------------ autocollant, redessine d'apres la photo de N330KT : ovale a lisere blanc complet, sans devise
''')
e.r('''    dehors, dedans = ell(a, b), ell(a - .095, b - .095)
    t = math.radians(14.2); band = np.clip((.29 - np.abs(-X * math.sin(t) + Y * math.cos(t))) * q + .5, 0, 1)
    or_ = np.array([188, 157, 110.]) * (1 + .05 * Y[..., None] / b); rgb = or_ * (1 - band[..., None]) + np.array([211, 36, 58.]) * band[..., None]
    rgb = np.array([243, 242, 238.]) * (1 - dedans[..., None]) + rgb * dedans[..., None]
    ang = np.degrees(np.arctan2(Y / b, X / a)); ouvre = np.clip((41 - np.abs(ang - 90)) / 1.0, 0, 1)      # lisere ouvert pour la devise
    al = np.maximum(dehors * (1 - ouvre), dedans)
    im = Image.fromarray(np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8), "RGBA")
''','''    dehors, dedans = ell(a, b), ell(a - .17, b - .17)
    t = math.radians(18.0); band = np.clip((.34 - np.abs(-X * math.sin(t) + Y * math.cos(t))) * q + .5, 0, 1)
    or_ = np.array([184, 152, 88.]) * (1 + .05 * Y[..., None] / b); rgb = or_ * (1 - band[..., None]) + np.array([208, 33, 45.]) * band[..., None]
    rgb = np.array([243, 242, 238.]) * (1 - dedans[..., None]) + rgb * dedans[..., None]
    im = Image.fromarray(np.dstack([rgb, dehors * 255]).clip(0, 255).astype(np.uint8), "RGBA")
''')
i=e.t.index('    colle(mot("HARTZELL"'); j=e.t.index('    return im.resize((W // e, H // e), Image.LANCZOS)\n')
e.t=e.t[:i]+'''    colle(mot("HARTZELL", "arialbd.ttf", 3.56 * q, .47 * q, .24), -1.80, -.285)
    colle(mot("PROPELLER", "arialbd.ttf", 2.32 * q, .225 * q, .24), -1.16, -.80)
'''+e.t[j:]
e.r('''al = al * np.clip(1.25 - .22 * np.clip(grain[z] + n_mo[z] - 1.1, 0, 2)[..., None], 0, 1)          # legere usure
''','')
# cone : poli par defaut
e.r('''# cone : noir satine par defaut, poli miroir en variante de livree (memes noms de fichiers)
POLI = os.path.join(os.path.dirname(SORTIE), os.path.basename(SORTIE) + ".CONE_POLI")
pastille(coul, C.TEINTE_CONE_NOIR, srgb(np.array((.86, .865, .875)))); pastille(orm, C.TEINTE_CONE_NOIR, (1, .08, 1))      # cone de la version haute vitesse
ecris(coul, "TBM960_HELICE_ALBD.png", POLI); ecris(orm, "TBM960_HELICE_COMP.png", POLI)
ca, cn = lis("cone_ao", "L"), lis("cone_normale"); co = .15 + .85 * ca
for nom, dossier in (("noir", SORTIE), ("poli", POLI)):
''','''# cone : poli miroir par defaut, comme sur F-HAHF et OE-EMH dont la peinture est celle du capot ; noir satine en variante de livree (memes noms de fichiers)
NOIR = os.path.join(os.path.dirname(SORTIE), os.path.basename(SORTIE) + ".CONE_NOIR")
pastille(coul, C.TEINTE_CONE, srgb(np.array(C.CONE_NOIR[0]))); pastille(orm, C.TEINTE_CONE, (1, *C.CONE_NOIR[1:]))      # cone de la version haute vitesse
ecris(coul, "TBM960_HELICE_ALBD.png", NOIR); ecris(orm, "TBM960_HELICE_COMP.png", NOIR)
ca, cn = lis("cone_ao", "L"), lis("cone_normale"); co = .15 + .85 * ca
for nom, dossier in (("poli", SORTIE), ("noir", NOIR)):
''')
e.r('''for z, col, ru, me in ((C.TEINTE_CONE_NOIR, (.0135, .0135, .0145), .31, 0), (C.TEINTE_CONE_POLI, (.86, .865, .875), .08, 1)):
    pastille(coul, z, srgb(np.array(col))); pastille(orm, z, (1, ru, me)); pastille(norm, z, (.5, .5, 1))
''','''pastille(coul, C.TEINTE_CONE, srgb(np.array(C.CONE_POLI[0]))); pastille(orm, C.TEINTE_CONE, (1, *C.CONE_POLI[1:])); pastille(norm, C.TEINTE_CONE, (.5, .5, 1))
''')
e.fin()
e=Ed("cotes.py")
e.r('''TEINTE_CONE_NOIR = (2170, 10, 230, 176)              # pastilles pour la version haute vitesse
TEINTE_CONE_POLI = (2740, 10, 230, 176)
''','''TEINTE_CONE = (2170, 10, 230, 176)                   # pastille du cone pour la version haute vitesse : polie, ou noire dans la variante
CONE_POLI, CONE_NOIR = ((.86, .865, .875), .08, 1), ((.0135, .0135, .0145), .31, 0)      # couleur lineaire, rugosite, metal
''')
e.fin()
e=Ed("exporter.py")
e.t=e.t.replace("C.TEINTE_CONE_NOIR","C.TEINTE_CONE")
e.r('''# version haute vitesse : pastille noire de l'atlas des pales''','''# version haute vitesse : pastille du cone dans l'atlas des pales''')
e.r('''# la variante de livree reprend les reglages de compression du SDK et retombe sur le dossier texture pour le reste
TEX = os.path.join(PROJET, "texture"); POLI = TEX + ".CONE_POLI"
if os.path.isdir(POLI):
    for n in os.listdir(POLI):
        if n.endswith(".png") and os.path.exists(os.path.join(TEX, n + ".xml")):
            shutil.copyfile(os.path.join(TEX, n + ".xml"), os.path.join(POLI, n + ".xml"))
    open(os.path.join(POLI, "texture.cfg"), "w", encoding="utf-8").write("[fltsim]\\nfallback.1=..\\\\texture\\n")
''','''# la variante de livree reprend les reglages de compression du SDK et retombe sur le dossier texture pour le reste
TEX = os.path.join(PROJET, "texture"); NOIR = TEX + ".CONE_NOIR"
if os.path.isdir(NOIR):
    for n in os.listdir(NOIR):
        if n.endswith(".png") and os.path.exists(os.path.join(TEX, n + ".xml")):
            shutil.copyfile(os.path.join(TEX, n + ".xml"), os.path.join(NOIR, n + ".xml"))
    open(os.path.join(NOIR, "texture.cfg"), "w", encoding="utf-8").write("[fltsim]\\nfallback.1=..\\\\texture\\n")
''')
e.fin()
