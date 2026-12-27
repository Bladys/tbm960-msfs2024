# modifie cotes.py : remplacements exacts, chacun doit apparaitre une seule fois
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/src/cotes.py"
b=open(F,"rb").read(); crlf=b"\r\n" in b; t=b.decode("utf-8").replace("\r\n","\n")
def r(a,n):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]); t=t.replace(a,n)
r('''# vrillage par rapport a la station 30 in : [V] 8,0 deg / 10 in vers le bout, [E] vers le pied
vrillage = _pchip([5.0, 7.5, 9.0, 12.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.5],
                  [19.6, 19.5, 19.0, 17.2, 14.4, 9.3, 4.5, 0.0, -4.1, -8.2, VRILLAGE_POINTE])
''','''# vrillage par rapport a la station 30 in : [V] 8,0 deg / 10 in vers le bout ; vers le pied [F] largeurs vues sur deux photos
# de trois quarts (F-HAHF et OE-EMH), a 1,5 deg pres a R 18, 2,5 a R 14, 4 a R 12 ; [E] sous R 10, cache par le cone
vrillage = _pchip([5.0, 7.5, 9.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.5, 25.0, 30.0, 35.0, 40.0, 45.5],
                  [39.5, 39.0, 37.0, 34.0, 27.0, 20.5, 16.5, 13.5, 10.7, 7.4, 4.5, 0.0, -4.1, -8.2, VRILLAGE_POINTE])
''')
r('''def section(r, n):
    """Section de pale au rayon r, calage 0 a 30 in.
    Renvoie deux tableaux (n+1, 2) : extrados et intrados, du bord d'attaque au bord de fuite."""
    xa, xf = bords(r)
    d = math.radians(float(vrillage(r)))
    w = float(melange(r))
    k = 1 + w * (1 / math.cos(d) - 1)                 # le dessin est une projection ; le pied rond n'en depend pas
    xa, xf = xa * k, xf * k
    c = xa - xf
''','''_CORDES = {}


def section(r, n, cordes=None):
    """Section de pale au rayon r, calage 0 a 30 in.
    Renvoie deux tableaux (n+1, 2) : extrados et intrados, du bord d'attaque au bord de fuite."""
    xa, xf = bords(r)
    d = math.radians(float(vrillage(r)))
    w = float(melange(r))
    if cordes is None:                                # corde vraie : le contour vu de profil reste celui de la planche, malgre le vrillage
        cle = round(float(r), 6)
        if cle not in _CORDES:
            k = 1 + w * (1 / math.cos(d) - 1); q = (xa * k, xf * k)
            for _ in range(5):
                P = np.vstack(section(r, 64, q)); q = (q[0] + xa - P[:, 0].max(), q[1] + xf - P[:, 0].min())
            _CORDES[cle] = q
        cordes = _CORDES[cle]
    xa, xf = cordes
    c = xa - xf
''')
r('''# ------------------------------------------------------------------ marquages de pale [V]
# fraction de corde depuis le bord d'attaque ; stations du dessin
BANDE_ARGENT = [(40.6, 0.10), (41.8, 0.51), (42.8, 1.0)]      # argent / noir
BANDE_NOIRE = [(39.75, 0.09), (40.7, 0.48), (41.46, 1.0)]     # noir / blanc
BANDE_BLANCHE = [(38.8, 0.09), (39.37, 0.45), (39.8, 1.0)]    # blanc / noir
BOUCLIER_FIN = 21.3
BOUCLIER_EXTRADOS = [(21.3, .098), (21.8, .100), (23.5, .091), (26.0, .080), (29.4, .080), (32.9, .070),
                     (35.1, .075), (37.2, .084), (41.5, .092), (43.6, .11), (44.0, .13)]
DEGIVREUR = [(5.0, .50), (12.0, .47), (16.4, .436), (18.15, .385), (20.3, .345), (21.7, .325)]
DEGIVREUR_FIN = 21.95
AUTOCOLLANT = dict(station=25.7, fraction=0.545, demi_long=2.10, demi_large=1.25)
''','''# ------------------------------------------------------------------ marquages de pale [F]
# mesures sur les photos calees de N330KT, N961PG, N960DH et F-HAHF (a 0,1-0,2 in pres) ; pouces, rayons depuis l'axe de rotation
# deux bandes blanches a bords droits : (rayon au bord d'attaque, rayon au bord de fuite) de chaque bord
BANDE_ARGENT = (41.75, 44.26)    # bord interieur de la bande du bout
BANDE_NOIRE = (40.95, 42.92)     # bord exterieur de la seconde bande
BANDE_BLANCHE = (40.03, 41.27)   # bord interieur de la seconde bande
BOUCLIER_DEBUT = 24.0            # bout du filet de metal du bord d'attaque, coupe d'equerre
BOUCLIER_LARGE = 0.50            # largeur visible du filet, face avant (0,33 a 0,69 in sur N330KT, 0,3 a 0,4 sur F-HAHF et N960DH)
BOUCLIER_DOS = 0.08              # retour sur la face arriere, qui est peinte en noir jusqu'au bord
# degivreur : largeur depuis le bord d'attaque (rayon, pouces), bout d'equerre
DEGIVREUR = [(7.4, 2.15), (10.0, 2.38), (12.0, 2.62), (14.0, 2.80), (16.0, 2.93), (18.0, 2.97), (19.5, 2.95), (21.0, 2.86), (22.5, 2.66), (23.45, 2.50)]
DEGIVREUR_DOS = 2.45
DEGIVREUR_FIN = 23.45
DEGIVREUR_COLLERETTE = (0.80, 1.00)      # bord plat autour du tapis chauffant en relief : cote interieur, bout (N330KT)
DEGIVREUR_PLIS = [20.3, 18.2, 16.7, 15.3, 14.4]      # plis du tapis vus sur la face arriere de N330KT
AUTOCOLLANT = dict(station=25.3, fraction=0.50, demi_long=2.15, demi_large=1.40)
REPERE_JAUNE = dict(r=29.85, fraction=0.53, long=1.90, large=0.18)      # face arriere, station de mesure du calage
''')
r('''# ------------------------------------------------------------------ cone [V]
R_CONE = 10.05
L_CONE = 25.80
A_CONE_AR = -3.85                # bord arriere du cone
''','''# ------------------------------------------------------------------ cone [F] N330KT et quatre autres photos calees : 26,95 +-0,25 x 19,8 +-0,2 in
R_CONE = 9.92
L_CONE = 26.95
A_CONE_AR = -4.35                # bord arriere du cone ; l'origine des distances s du capot (A_S = -3,85) n'en depend pas
''')
r('''A_VIS_CONE = A_CONE_AR + 0.68
''','''A_VIS_CONE = A_CONE_AR + 0.60    # [F] ligne de vis vers -3,75
''')
open(F,"wb").write((t.replace("\n","\r\n") if crlf else t).encode("utf-8")); print("ok",crlf)
