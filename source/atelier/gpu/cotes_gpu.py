# -*- coding: utf-8 -*-
"""Cotes communes du groupe de parc Raystudio « GPU TBM SERIES » (projet de l'utilisateur, planches A, B, C). Mesures des planches dans faits/faits_groupe_de_parc.txt.

Repere du chariot, en pouces, memes axes que l'avion : x = GAUCHE du chariot (+), y = hauteur au-dessus du SOL (0), a = vers l'avant du chariot (0 = face avant de la caisse, l'arriere est negatif).
Les planches donnent (s, h, lat) en millimetres : s vers l'arriere depuis la face avant, h au-dessus du sol, lat vers la gauche. Conversion : A(s), Y(h), X(lat), pt(s, h, lat).

HAUTEURS : les dessins sont plus hauts que leurs propres cotes imprimees (toit dessine a 1569 mm pour 1380 imprimes). Choix : tout ce qui est sous h = 600 garde sa hauteur dessinee (roues, chassis,
pare-chocs) ; au-dessus, h' = 600 + 0,805 (h - 600), ce qui met la ligne de toit a 1380 mm. Y(h) fait cette conversion : toujours donner a Y la hauteur LUE SUR LA PLANCHE B.
Un objet rond ou un texte garde ses proportions : on place son centre avec Y, on ne l'ecrase pas."""
import math
import numpy as np

IN = 25.4
A = lambda s: -np.asarray(s, float) / IN
X = lambda lat: np.asarray(lat, float) / IN
K_H = .805


def hauteur(h):
    """hauteur lue sur la planche B (mm) -> hauteur retenue (mm)"""
    h = np.asarray(h, float); return np.where(h > 600, 600 + K_H * (h - 600), h)


Y = lambda h: hauteur(h) / IN


def pt(s, h, lat): return np.stack(np.broadcast_arrays(X(lat), Y(h), A(s)), -1)


mm = lambda v: np.asarray(v, float) / IN                                          # longueur en mm -> pouces

# ================================================================== caisse (coque blanche), mm
LONGUEUR, LARGEUR, EMPATTEMENT = 2058.0, 1180.0, 1400.0                           # caisse ; largeur hors tout (garde-boue, pare-chocs) ; empattement
DEMI = 372.0                                                                      # demi-largeur de la caisse, faces des flancs
H_BANDE_BAS, H_BANDE_HAUT, H_TOIT, H_CAPOT = 598.0, 681.0, 1569.0, 1598.0         # bande noire du bas ; ligne de toit ; dessus du capot releve
# contour de la coque vu de gauche (s, h de planche) : face avant, cassure, pan incline, toit, chanfrein arriere, face arriere
COQUE = [(0, 598), (0, 1251), (225, 1569), (1998, 1569), (2058, 1486), (2058, 598)]
PENTE = math.degrees(math.atan2(float(hauteur(1569) - hauteur(1251)), 225.0))     # pente du pan avant : 48,7 degres
CH_AV = (56.0, 52.0)                                                              # chanfrein des montants avant : largeur en lat, profondeur en s (de lat 316 en face a s 52 sur le flanc)
CH_AR = 26.0                                                                      # chanfrein des montants arriere
BISEAU_TOIT = (24.0, 29.0)                                                        # biseau clair au bord du toit : largeur en lat, hauteur de planche
EP_TOLE = 1.5                                                                     # tole de carrosserie
CAPOT_TOIT = dict(s=(498.0, 1695.0), lat=265.0, h=(1569.0, 1598.0))               # capot releve au milieu du toit
JEU = 4.0                                                                         # fente visible autour d'une porte ou d'un panneau

# porte du flanc : joint (s, h). Meme trace a droite, ou le panneau est fixe. Charniere le long du bord haut ; ouverture vers le haut.
PORTE = [(63, 896), (60, 1251), (265, 1540), (1618, 1540), (1618, 1443), (1540, 1443), (1168, 896)]
CHARNIERE = (np.array([X(DEMI - 6), Y(1545), A(1612)]), np.array([X(DEMI - 6), Y(1545), A(270)]))      # axe de la porte gauche, un peu en dedans de l'arete du toit
PORTE_OUVERTE = 88.0                                                              # degres, bord bas vers l'exterieur puis vers le haut
LOQUET = dict(s=(140.0, 229.0), h=(839.0, 1065.0), oeillet=(180.0, 1099.0))       # poignee verrou, a gauche seulement
VERIN = dict(fixe=(1000.0, 1330.0, 250.0), porte=(1000.0, 1010.0, 352.0))         # verin a gaz : point fixe et point sur la porte fermee (s, h, lat) ; a ajuster par l'auteur de l'interieur

# grille laterale en L (cadre) et ouverture, bande blanche, quart arriere noir : (s, h)
GRILLE_CADRE = [(1569, 1346), (2018, 1346), (2018, 1114), (1590, 1114), (1306 + 30, 675), (1150, 675)]
GRILLE_OUV = [(1587, 1314), (1987, 1314), (1987, 1139), (1575, 1139), (1306, 687), (1180, 687)]
GRILLE_LAMES = dict(nombre=17, pas=35.0, barres_haut=(1655.0, 1718.0, 1809.0, 1904.0))
BANDE_BLANCHE = 28.0                                                              # largeur de la bande claire entre le cadre de grille et le quart noir : horizontale h 1085-1108, puis diagonale jusqu'a s 1283-1317 a h 593
QUART_NOIR = [(2058, 1085), (1612, 1085), (1317, 593), (2058, 593)]

# coins noirs du toit et anneaux de levage
COIN_AV = dict(s=(212.0, 624.0), h=(1523.0, 1578.0), lat=(262.0, 372.0)); COIN_AR = dict(s=(1586.0, 2038.0), h=(1512.0, 1572.0), lat=(262.0, 372.0), languette=1397.0)
ANNEAU_AV = dict(s=427.0, h_axe=1578.0, d_ext=112.0, d_trou=58.0, lat=308.0); ANNEAU_AR = dict(s=1787.0, h_axe=1572.0, d_ext=130.0, d_trou=70.0, lat=308.0)      # h_axe : pied de l'anneau ; plan de l'anneau parallele a la longueur

# ================================================================== face avant noire, pupitre, arceau
FACE_AV = dict(lat=316.0, bas=598.0)                                              # panneau noir entre les montants blancs, de la bande jusqu'au toit, avec la meme cassure que la coque
POCHE = dict(lat=252.0, bas=1022.0, haut=1532.0)                                  # poche du pupitre, vue de face (hauteurs de planche)
# plan du pupitre dans la poche : du bord bas (s 18) au haut (s 214) ; plus raide que le pan, la poche est donc plus profonde a la cassure
PUPITRE_BAS, PUPITRE_HAUT = (18.0, 1032.0), (214.0, 1480.0)
ECRAN = dict(cadre=(292.0, 212.0), lumiere=(240.0, 152.0), lat=0.0, h=1310.0)     # planche B : centre lat +23 ; recentre [E]
ARRET = dict(lat=-166.0, h=1111.0, d=58.0, d_jaune=92.0); MARCHE = dict(lat=-42.0, h=1102.0, d=34.0); ARRET_BP = dict(lat=70.0, h=1102.0, d=34.0); SELECTEUR = dict(lat=189.0, h=1108.0, d=50.0)      # tailles un peu reduites vers les vraies commandes [E]
TOUCHES = [(-190.0, 1363.0), (-190.0, 1260.0), (190.0, 1348.0), (190.0, 1263.0)]  # petites touches carrees a droite et a gauche de l'ecran
POIGNEES_AV = dict(l=83.0, h=(687.0, 971.0), lat=(205.0, 219.0))                  # deux fentes verticales avec barre
SORTIE_CABLE = dict(platine=(335.0, 616.0, 962.0), boite=(209.0, 616.0, 905.0), bouche=(0.0, 700.0, -34.0))      # platine : largeur, bas, haut ; boite ; bouche : (lat, h, s) du milieu de la sortie des cables
ARCEAU = dict(lat=410.0, s=-73.0, h_haut=1755.0, r=172.0, section=(64.0, 58.0), r_section=20.0, h_coude=780.0, pied=(38.0, 593.0, 392.0), bride_h=1085.0)      # axe des montants, axe en s, axe du haut, rayon des coins, section arrondie (face, cote), coude du bas, pied (s, h, lat), bride vers le montant blanc

# ================================================================== arriere
FACE_AR = dict(lat=316.0); GRILLE_AR = dict(lat=268.0, h=(991.0, 1529.0), lames=11, pas=46.0); TRIANGLE = dict(l=150.0, h=(810.0, 959.0)); LOQUET_AR = dict(lat=(170.0, 275.0), h=(836.0, 922.0))
ARRIVEE = dict(lat=130.0, h=(573.0, 756.0), prises=((55.0, 661.0), (-62.0, 661.0)), d=86.0)      # renfoncement avec deux connecteurs ronds : arrivee secteur 400 V (CEE rouge) et commande a distance
SECTIONNEUR = dict(lat=-215.0, h=880.0, cote=92.0)                                # sectionneur rouge sur platine noire, a gauche du triangle [E] : la planche C le montre sans dire ou

# ================================================================== chassis
PLATEAU = dict(lat=565.0, h=(570.0, 596.0)); LONGERON = dict(lat=565.0, h=(301.0, 570.0), s=(292.0, 1330.0), chanfrein=((407.0, 301.0), (295.0, 432.0)))      # jupe laterale au droit des roues avant ; dessous sombre a h 283
PARECHOC_AV = dict(lat=590.0, s=(-34.0, 292.0), h=(402.0, 587.0), h_coin=459.0, coin=95.0)      # coins a 45 degres ; bas releve aux coins, plus bas au milieu
FEU_AV = dict(face=(152.0, 77.0), cote=(126.0, 74.0), h=504.0, lat=495.0)         # fenetre de face et retour sur le cote
CATADIOPTRE = dict(s=(344.0, 452.0), h=(472.0, 541.0)); FEU_COTE = dict(s=(876.0, 1008.0), h=(610.0, 661.0))      # catadioptre rouge de la jupe ; lampe ambre de la bande noire, a gauche
PARECHOC_AR = dict(lat=518.0, s=(2056.0, 2101.0), h=(329.0, 587.0)); FEU_AR = dict(lat=(298.0, 455.0), h=(421.0, 495.0))
OREILLES = dict(s=(670.0, 1225.0), l=143.0, h=46.0)                                # boucles d'arrimage sous chaque longeron
CROCHET_AV = dict(s=(23.0, 69.0), h=(329.0, 415.0)); ATTELAGE_AR = dict(l=142.0, h=130.0, h_axe=395.0)      # crochet sous le pare-chocs avant ; boite d'attelage arriere (planche C)
ROUE_AV = dict(s=303.0, r=245.0, l=175.0, lat=455.0, r_jante=165.0); ROUE_AR = dict(s=1703.0, r=307.0, l=185.0, lat=466.0, r_jante=181.0)      # pneus : avant 492 de diametre, arriere 185/70 R14 ; ecrasement au sol 5 mm
GARDE_BOUE = dict(r=396.0, ep=6.0, levre=46.0, lat=(372.0, 590.0), angles=(-8.0, 171.0))      # arc autour de la roue arriere, degres depuis l'arriere horizontal
DOMES = [(290.0, 1569.0, -318.0), (1960.0, 1569.0, 318.0)]                        # gyrophares : avant droit et arriere gauche (planche A)
BOUCHON_TOIT = dict(s=560.0, d=113.0)                                             # couvercle rond gris sur l'axe, pres de l'avant du capot de toit

# ================================================================== raccordement a l'avion
# le chariot est gare a gauche du nez, parallele a l'avion ; repere avion H (pouces) : x gauche, y haut (0 = axe d'helice), a vers le nez (0 = plan de l'helice)
_t = -.005345; _u = np.array([0.0, _t, 1.0]) / math.hypot(1, _t); _v = np.array([0.0, 1.0, -_t]) / math.hypot(1, _t)      # le sol monte un peu vers l'arriere dans le repere de l'avion
X_AVION, A_AVION = 150.0, -19.0; Y_SOL = lambda a: -54.0 + (a + 46.3) * _t
VERS_AVION = np.eye(4); VERS_AVION[:3, 1], VERS_AVION[:3, 2], VERS_AVION[:3, 3] = _v, _u, (X_AVION, Y_SOL(A_AVION), A_AVION)      # chariot -> avion
DEPUIS_AVION = np.linalg.inv(VERS_AVION)
Z_PRISE_H = np.array([.60, -.78, .10]) / np.linalg.norm([.60, -.78, .10]); PRISE_H = np.array([18.35, -20.68, -70.13])      # embouchure de la prise de l'avion et axe sortant
PRISE = (DEPUIS_AVION @ np.r_[PRISE_H, 1])[:3]; Z_PRISE = DEPUIS_AVION[:3, :3] @ Z_PRISE_H      # les memes dans le repere du chariot
COURSE_FICHE = 54.0 / IN                                                          # enfoncement droit de la fiche sur les broches
L_CABLE = 6100.0 / IN                                                             # 20 pieds de cable souple 2 x 4/0
RECUL = 118.0                                                                     # le chariot arrive de l'avant, a reculons, sur 3 m

# ================================================================== mouvements communs
GROUPES = {"CHARIOT": dict(anim="approche", parent="SOL", origine=(0, 0, 0)), "PORTE": dict(anim="porte", parent="CHARIOT", origine=tuple(CHARNIERE[0]))}
PAGES = ("ECRAN_ATTENTE", "ECRAN_BRANCHE", "ECRAN_SERVICE"); GROUPES.update({g: dict(anim=None, parent="CHARIOT", origine=(0, 0, 0)) for g in PAGES})      # pages de l'ecran : une seule se montre a la fois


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


def angle_porte(e): return PORTE_OUVERTE * lisse(e["porte"], .12, 1.0)            # la poignee tourne d'abord (0 a 0,12), puis la porte se leve


def etat(e):
    C = tra((0, 0, RECUL * e["approche"])); return {"CHARIOT": C, "PORTE": C @ matrice(*CHARNIERE, angle_porte(e)), **{g: C for g in PAGES}}


if __name__ == "__main__":
    print("pente du pan avant %.1f deg ; toit %.1f mm ; anneaux %.0f mm ; arceau %.0f mm" % (PENTE, hauteur(H_TOIT), hauteur(1572) + 130, hauteur(ARCEAU["h_haut"]) + 32)); print("prise de l'avion dans le repere du chariot", np.round(PRISE, 2), "axe", np.round(Z_PRISE, 3), "distance a la bouche des cables", round(float(np.linalg.norm(PRISE - pt(-34, 700, 0))), 1), "in")
    P = applique(matrice(*CHARNIERE, PORTE_OUVERTE), pt(600, 896, DEMI)); print("bord bas de la porte ouverte (pouces)", np.round(P, 1))
