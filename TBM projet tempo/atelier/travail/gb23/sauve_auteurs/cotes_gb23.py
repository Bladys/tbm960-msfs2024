# -*- coding: utf-8 -*-
"""Cotes communes du groupe de parc Guinault GB2/3 (modele de la personne, refait tres detaille). Sources : plan cote du constructeur (refs/plan_gb23.png, 1,426 mm par pixel, sol a la ligne 655),
photo du constructeur (refs/photo_gb23.png), modele et rendus de la personne (refs/fourni_*.png, refs/pieces_du_modele.txt), plan du moteur diesel Lombardini 15 LD (refs/15LD350_cotes.png).

Repere du chariot, en POUCES, memes axes que les autres familles : x = GAUCHE du chariot (+), y = hauteur au-dessus du SOL (0), a = vers l'AVANT du chariot (+, cote timon) ; origine au sol, plan milieu, milieu de la longueur.
Toutes les cotes ci-dessous sont en MILLIMETRES : pt(x, h, a) et mm(v) les convertissent. Le pupitre est a DROITE (x < 0) : l'operateur regarde vers la gauche du chariot, sa droite est l'avant (+a).
Le chariot est gare perpendiculaire a l'avion, l'arriere (sortie du cable) vers le fuselage, le timon vers l'exterieur."""
import math
import numpy as np

IN = 25.4


def mm(v): return np.asarray(v, float) / IN
def pt(x, h, a): return np.stack(np.broadcast_arrays(*(np.asarray(q, float) / IN for q in (x, h, a))), -1)


LONGUEUR, LARGEUR, HAUTEUR = 1262.0, 596.0, 822.0                                 # hors tout, plaque du constructeur
A_AR, A_AV = -631.0, 631.0

# ================================================================== grand bac a cable (arriere), tole pliee de 2 mm, ouvert au-dessus
BAC = dict(a=(-631.0, -284.0), demi=296.0, demi_fond=213.0, h_fond=475.0, h_pli=554.0, h_haut=822.0, h_haut_ar=768.0, a_pente=-453.0, ep=2.0, bord=14.0)      # flancs verticaux de h_pli au bord, puis pans inclines jusqu'au fond ; faces avant et arriere planes ; bord : retour plie du bord superieur
PROFIL_BAC = [(-631.0, 554.0), (-631.0, 768.0), (-453.0, 822.0), (-284.0, 822.0), (-284.0, 554.0)]      # flanc du bac vu de cote : (a, h)
SORTIE = dict(x=-135.0, h=553.0, a=-631.0, d=70.0)                                # trou du cable 28 V dans la face arriere, avec passe-cable
LOGE = dict(x=150.0, h=(478.0, 720.0), saillie=62.0)                              # logement boulonne de la fiche rangee sur la face arriere, nez vers le haut [E] : largeur 96, saillie hors de la face
SUPPORT_BAC = dict(x=193.0, h=455.0, d=28.0)                                      # deux tubes cintres sous le bac : horizontaux de a -631 a -345, puis coudes vers le bas jusqu'au chassis

# ================================================================== bac gauche (cable alternatif), entre le grand bac et le capot
BAC_G = dict(x=(182.0, 297.0), a=(-280.0, 92.0), h_int=649.0, h_ext=596.0, h_fond_ar=317.0, h_fond_av=278.0, a_cassure=(-108.0, -58.0), ep=1.5)      # bord interieur plus haut que le bord exterieur ; fond releve au-dessus de la roue, plus bas devant elle
PERSIENNES = dict(a=(-212.0, 42.0), h=(469.0, 582.0), colonnes=2, fentes=6)       # persiennes du modele de la personne, estampees dans la face exterieure du bac gauche

# ================================================================== pupitre : caisson et face inclinee
PUPITRE = dict(x=(-286.0, 100.0), a=(-240.0, 70.0), h_bas=436.0, h_haut=664.0)     # caisson ; bandeau noir en bas de face (h 436 a 512)
FACE_BAS, FACE_HAUT, FACE_A = (-286.0, 512.0), (-89.0, 663.0), (-231.0, 60.0)     # face des commandes : (x, h) des bords bas et haut ; etendue en a
L_FACE = FACE_A[1] - FACE_A[0]; H_FACE = math.hypot(FACE_HAUT[0] - FACE_BAS[0], FACE_HAUT[1] - FACE_BAS[1])      # 291 x 248,2 mm
U_FACE = np.array([0.0, 0.0, 1.0]); V_FACE = np.array([FACE_HAUT[0] - FACE_BAS[0], FACE_HAUT[1] - FACE_BAS[1], 0.0]) / H_FACE; N_FACE = np.cross(U_FACE, V_FACE)      # droite de l'operateur, haut de la face, vers l'operateur


def face(u, v, d=0.0):
    """point de la face des commandes : u mm depuis le bord gauche (vers la droite de l'operateur), v mm depuis le bord bas en montant la pente, d mm hors de la face ; rendu en pouces"""
    return (np.array([FACE_BAS[0], FACE_BAS[1], FACE_A[0]]) + u * U_FACE + v * V_FACE + d * N_FACE) / IN


BOUTON_DC, BOUTON_AC, BOUTON_RESET = dict(u=52.0, v=47.0, d=34.0), dict(u=233.0, v=47.0, d=34.0), dict(u=113.0, v=133.0, d=20.0)      # contacteurs 28 VDC (vert) et 400 Hz (bleu canard) ; RESET rouge ; places du modele de la personne
COUVERCLE = dict(v=(112.0, 250.0), d=42.0)                                        # couvercle transparent de la moitie haute, a 42 mm devant la face ; ses deux barres (celles du modele de la personne) sont a v 115 et v 248, de a -233 a 62
ARRET = dict(x=-9.0, a=5.0, h=664.0, d=62.0, d_socle=78.0)                        # arret d'urgence coup de poing, sur le dessus du caisson
PLAQUE_DESSUS = dict(x=(-30.0, 26.0), a=(-208.0, -94.0))                          # plaque signaletique sur le dessus du caisson
CLE, HORAMETRE = dict(a=-150.0, h=474.0), dict(a=-20.0, h=474.0)                  # contacteur a cle du demarreur et compteur d'heures, sur le bandeau noir vertical (x = -286) [E pour la place]

# ================================================================== capot avant (tole pliee, s'ouvre)
CAPOT = dict(a_ar=96.0, h_haut=597.0, demi_haut=128.0, a_haut_av=386.0, demi=218.0, h_pan=508.0, a_pan_av=343.0, h_bas=171.0, a_bas_av=385.0, coin=(275.0, 410.0), nez=(275.0, 538.0), demi_nez=60.0, ep=1.5)
# sommets du demi-capot gauche (x, h, a) ; le droit est symetrique
C_CAPOT = dict(A=(128.0, 597.0, 96.0), B=(128.0, 597.0, 386.0), C=(218.0, 508.0, 96.0), D=(218.0, 508.0, 343.0), E=(218.0, 171.0, 96.0), F=(218.0, 171.0, 385.0), G=(218.0, 235.0, 410.0), H=(218.0, 275.0, 410.0), I=(60.0, 275.0, 538.0))
FACES_CAPOT = dict(dessus="AB", pan="ABDC", flanc="CDHGFE", coin="BIHD", nez="BI")      # dessus et nez sont a cheval sur le plan milieu
OUVERTURE_CAPOT = dict(a=(256.0, 378.0), x=(-62.0, 78.0))                         # decoupe du dessus : anneau de levage et bouchon du reservoir du moteur (photo) ; bord garni d'un profil de caoutchouc
CHARNIERE_CAPOT = (np.array([-110.0, 603.0, 92.0]) / IN, np.array([110.0, 603.0, 92.0]) / IN); CAPOT_OUVERT = 62.0      # axe horizontal en haut de l'arceau avant [E] ; degres, l'avant se leve
VERROU_CAPOT = dict(a=294.0, h=(135.0, 214.0), x=226.0)                           # une grenouillere de chaque cote, en bas, qui accroche le capot au longeron

# ================================================================== moteur diesel (Lombardini 15 LD, monocylindre) et alternateur
MOTEUR = dict(a=212.0, h_pieds=136.0, h_axe=269.5, x=(-197.5, 189.0), a_prise=115.0, a_lanceur=409.8, h_bouchon=581.5, h_anneau=605.3, x_anneau=55.0)      # a : axe du cylindre ; vilebrequin le long de a, lanceur vers l'avant, prise de force vers l'arriere ; vu de l'avant, le reservoir est a droite du chariot (x < 0), le pot et le filtre a gauche (x > 0)
PIEDS = dict(x=120.0, a=(169.0, 259.0), d=11.0)                                   # trous de fixation : 240 mm d'entraxe
ALTERNATEUR = dict(a=(-165.0, 63.0), h_axe=269.5, demi=96.0, boitier=dict(a=(-207.0, -165.0), h=(164.0, 385.0), x=(-112.0, 98.0)))      # corps d'aluminium a ailettes ; boitier gris a l'arriere ; cloche d'accouplement de a 63 a 115
PLATINE = dict(a=(75.0, 422.0), x=168.0, h=(124.0, 130.0)); PLOTS = 6.0           # platine d'acier sous le moteur ; pieds du moteur a h 136 sur plots ou cales de 6 mm

# ================================================================== batterie, plateau
BATTERIE = dict(x=(-179.0, 179.0), a=(-555.0, -384.0), h=(133.0, 413.0), h_couvercle=368.0)      # caisse bleue a couvercle ; deux grenouilleres et une sangle sur la face droite (photo)
PLATEAU = dict(a=(-617.0, -288.0), x=215.0, h=(127.0, 133.0))

# ================================================================== chassis en tube soude
TUBE = 28.0                                                                       # diametre des tubes principaux
LONGERON = dict(x=213.0, h=126.0, a_ar=-617.0, r_ar=60.0, a_av=376.0)             # axe des longerons ; pare-chocs arriere en U aux coins de rayon 60 ; a l'avant les tubes remontent vers (410, 235) puis convergent vers la platine de la fourche
PLATINE_AV = dict(a=(410.0, 540.0), h=(228.0, 275.0))                             # caisson avant qui porte la fourche
ARCEAU_AV = dict(a=81.0, d=30.0); ARCEAU_AR = dict(a=-262.0, d=28.0, h=590.0)     # arceau avant : suit le bord arriere du capot ; arceau arriere : montants qui portent le pupitre et l'avant du grand bac
SILENTBLOCS = dict(h=597.0, a=((-253.0, -236.0), (68.0, 86.0)))                   # quatre fixations du pupitre aux arceaux

# ================================================================== roues, fourche, timon
ECRASE = 2.0
ROUE_AR = dict(a=-263.0, x=263.0, r=150.0, l=62.0, r_jante=81.0, r_moyeu=28.0); ROUE_AV = dict(a=531.0, x=0.0, r=100.0, l=66.0, r_jante=66.0, r_moyeu=22.0)      # Ø 300 et Ø 200 ; bras noirs rayonnants ; goupille a anneau au bout de la fusee
H_AR, H_AV = ROUE_AR["r"] - ECRASE, ROUE_AV["r"] - ECRASE                         # hauteur des axes : le pneu est dessine rond, a ce rayon : il touche le sol sans s'y enfoncer
FOURCHE = dict(demi=(48.0, 60.0), h_haut=318.0, h_ame=202.0, trou=(261.0, 35.0), chape=dict(a=(446.0, 531.0), h=(114.0, 235.0)), boulon=(500.0, 170.0))      # joues de part et d'autre de la roue, ame avant percee d'un trou de 70 ; chape fixe derriere
# timon : caisson de tole pliee, plus etroit et plus mince en haut ; (a arriere, a avant) et demi-largeur en bas (h 318) et en haut (h 817)
TIMON = dict(bas=(538.0, 598.0, 53.5), haut=(349.0, 381.5, 24.0), h=(318.0, 817.0), trous=((334.0, 36.0), (412.0, 31.0), (483.0, 28.0), (545.0, 23.0), (600.0, 18.0), (648.0, 13.0)))      # trous de la face avant : (hauteur, rayon), de plus en plus petits
POIGNEE = dict(x=9.0, h=(687.0, 819.0), a=(379.0, 464.0))                         # poignee en D, caoutchouc noir, devant le haut du timon
AXE_TIMON = (np.array([-60.0, 306.0, 590.0]) / IN, np.array([60.0, 306.0, 590.0]) / IN); TIMON_BAISSE = 85.0      # pivot au raccord fourche / timon [E] ; degres, le haut part vers l'avant

# ================================================================== raccordement a l'avion
# repere avion H (pouces) : x gauche, y haut (0 = axe d'helice), a vers le nez (0 = plan de l'helice). Le chariot est perpendiculaire a l'avion : son avant regarde vers la gauche de l'avion, sa gauche vers la queue.
_t = -.005345; _u = np.array([0.0, _t, 1.0]) / math.hypot(1, _t); _v = np.array([0.0, 1.0, -_t]) / math.hypot(1, _t)      # le sol monte un peu vers l'arriere dans le repere de l'avion
X_AVION, A_AVION = 151.6, -62.7


def Y_SOL(a): return -54.0 + (a + 46.3) * _t


VERS_AVION = np.eye(4); VERS_AVION[:3, 0], VERS_AVION[:3, 1], VERS_AVION[:3, 2], VERS_AVION[:3, 3] = -_u, _v, (1.0, 0.0, 0.0), (X_AVION, Y_SOL(A_AVION), A_AVION)      # chariot -> avion
DEPUIS_AVION = np.linalg.inv(VERS_AVION)
Z_PRISE_H = np.array([.60, -.78, .10]) / np.linalg.norm([.60, -.78, .10]); PRISE_H = np.array([18.35, -20.68, -70.13])      # embouchure de la prise de l'avion et axe sortant
PRISE = (DEPUIS_AVION @ np.r_[PRISE_H, 1])[:3]; Z_PRISE = DEPUIS_AVION[:3, :3] @ Z_PRISE_H      # les memes dans le repere du chariot
COURSE_FICHE = 54.0 / IN                                                          # enfoncement droit de la fiche sur les broches
L_CABLE = 8000.0 / IN; D_CABLE = 30.0 / IN                                        # 8 m d'un seul cable rond (constructeur) ; diametre de la gaine
BOUCHE = pt(SORTIE["x"], SORTIE["h"], SORTIE["a"]); DIR_BOUCHE = np.array([0.0, 0.0, -1.0])      # centre du trou de sortie et direction de sortie
RECUL = 118.0                                                                     # le chariot arrive a reculons vers l'avion, sur 3 m : approche = 1, il est 118 pouces plus loin (+a)

# ================================================================== mouvements communs
VOYANTS = ("VOYANT_DC", "VOYANT_AC", "VOYANT_TENSION", "VOYANT_FREQUENCE", "VOYANT_SURCHARGE")      # pieces lumineuses montrees seulement quand elles sont allumees : posees sur les memes pieces eteintes, .006 in plus grandes
GROUPES = {"CHARIOT": dict(anim="approche", parent="SOL", origine=(0, 0, 0)), "CAPOT": dict(anim="capot", parent="CHARIOT", origine=tuple(CHARNIERE_CAPOT[0])), "TIMON": dict(anim="timon", parent="CHARIOT", origine=tuple(AXE_TIMON[0]))}
GROUPES.update({g: dict(anim=None, parent="CHARIOT", origine=(0, 0, 0)) for g in VOYANTS})


def rot(axe, deg):
    x, y, z = np.asarray(axe, float) / np.linalg.norm(axe); t = math.radians(deg); c, s = math.cos(t), math.sin(t); k = 1 - c; M = np.eye(4)
    M[:3, :3] = [[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s], [z * x * k - y * s, z * y * k + x * s, c + z * z * k]]; return M


def tra(v): M = np.eye(4); M[:3, 3] = v; return M


def matrice(P, Q, deg):
    """rotation de deg degres autour de l'axe P -> Q (regle de la main droite)"""
    P, Q = np.asarray(P, float), np.asarray(Q, float); return tra(P) @ rot(Q - P, deg) @ tra(-P)


def applique(M, P): P = np.asarray(P, float); return P @ np.asarray(M)[:3, :3].T + np.asarray(M)[:3, 3]


def vise(A0, B0, A1, B1):
    """matrice rigide qui porte le segment A0 -> B0 sur la direction A1 -> B1, A0 allant en A1 (corps de verin ; pour la tige, appeler vise(B0, A0, B1, A1))"""
    A0, B0, A1, B1 = (np.asarray(q, float) for q in (A0, B0, A1, B1)); u = (B0 - A0) / np.linalg.norm(B0 - A0); v = (B1 - A1) / np.linalg.norm(B1 - A1); w = np.cross(u, v); s = np.linalg.norm(w); c = float(u @ v)
    R = np.eye(4) if s < 1e-9 else rot(w, math.degrees(math.atan2(s, c))); return tra(A1) @ R @ tra(-A0)


def lisse(t, a=0.0, b=1.0):
    """avance douce de 0 a 1 quand t va de a a b"""
    t = min(max((t - a) / (b - a), 0.0), 1.0); return t * t * (3 - 2 * t)


def angle_capot(e): return -CAPOT_OUVERT * lisse(e["capot"], .10, 1.0)            # les grenouilleres se dégagent d'abord (0 a 0,10), puis l'avant du capot se leve ; le timon doit etre baisse (comportements)
def angle_timon(e): return TIMON_BAISSE * lisse(e["timon"], 0.0, 1.0)             # 0 : dresse contre le capot ; 1 : baisse vers l'avant, position pour tirer


def etat(e):
    C = tra((0, 0, RECUL * e["approche"])); return {"CHARIOT": C, "CAPOT": C @ matrice(*CHARNIERE_CAPOT, angle_capot(e)), "TIMON": C @ matrice(*AXE_TIMON, angle_timon(e)), **{g: C for g in VOYANTS}}


if __name__ == "__main__":
    print("face du pupitre %.1f x %.1f mm, inclinee a %.1f deg, normale" % (L_FACE, H_FACE, math.degrees(math.atan2(V_FACE[1], V_FACE[0]))), np.round(N_FACE, 3)); print("prise de l'avion dans le repere du chariot (pouces)", np.round(PRISE, 2), "axe sortant", np.round(Z_PRISE, 3), "; distance au trou de sortie %.1f in" % np.linalg.norm(PRISE - BOUCHE))
    e = dict(capot=1.0, timon=1.0, approche=0.0); M = etat(e)
    for n in "BDFHI": print("capot ouvert", n, np.round(applique(M["CAPOT"], pt(*C_CAPOT[n])) * IN))
    print("timon baisse, haut :", np.round(applique(M["TIMON"], pt(0, TIMON["h"][1], np.mean(TIMON["haut"][:2]))) * IN)); t = np.linspace(0, 1, 101)
    P = np.array([[applique(matrice(*CHARNIERE_CAPOT, -CAPOT_OUVERT * k), pt(*C_CAPOT[n])) * IN for n in "BDFGHI"] for k in t]); print("capot : avance maximale a = %.0f mm, hauteur maximale %.0f mm" % (P[..., 2].max(), P[..., 1].max()))
