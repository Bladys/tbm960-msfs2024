# -*- coding: utf-8 -*-
import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/outils")
from ed import Ed
S = ""
e = Ed(S + "cotes.py")
e.r("""# vrillage par rapport a la station 30 in : [V] 8,0 deg / 10 in vers le bout ; vers le pied [F] largeurs vues sur deux photos
# de trois quarts (F-HAHF et OE-EMH), a 1,5 deg pres a R 18, 2,5 a R 14, 4 a R 12 ; [E] sous R 10, cache par le cone
vrillage = _pchip([5.0, 7.5, 9.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.5, 25.0, 30.0, 35.0, 40.0, 45.5],
                  [39.5, 39.0, 37.0, 34.0, 27.0, 20.5, 16.5, 13.5, 10.7, 7.4, 4.5, 0.0, -4.1, -8.2, VRILLAGE_POINTE])
""", """# vrillage par rapport a la station 30 in : [V] 8,0 deg / 10 in vers le bout ; [V] mesure de nouveau sur les deux vues de la video,
# a 0,7 deg pres de R 14 a R 20 et 1,2 deg pres a R 12 ; [E] sous R 11, cache par le cone
vrillage = _pchip([5.0, 7.5, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 17.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.5],
                  [27.0, 27.0, 26.4, 25.4, 23.9, 21.8, 18.8, 16.1, 14.5, 12.4, 9.3, 4.5, 0.0, -4.1, -8.2, VRILLAGE_POINTE])
""")
e.r("""# epaisseur relative [E], rond au pied ; pied aminci de 15 % vers R 12 d'apres les largeurs vues sur photo (0 a -18 %)
""", """# epaisseur relative [E], rond au pied
""")
e.r("[1.0, 1.0, .820, .564, .391, .278, .215, .165, .140, .113, .094, .0745, .062, .054, .048, .044, .041])",
    "[1.0, 1.0, .885, .675, .492, .356, .270, .192, .152, .116, .094, .0745, .062, .054, .048, .044, .041])")
e.r("CP_PROFIL = [(1.95, 7.46), (1.95, 6.34), (2.75, 6.32), (3.65, 5.22), (4.05, 5.28), (4.42, 5.85), (2.50, 7.46)]",
    "CP_PROFIL = [(1.95, 7.90), (1.95, 6.34), (2.75, 6.32), (3.65, 5.22), (4.05, 5.28), (4.42, 5.85), (2.50, 7.90)]")
e.r("""BOUCLIER_DEBUT = 24.0            # bout du filet de metal du bord d'attaque, coupe d'equerre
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
""", """BOUCLIER_DEBUT = 23.8            # bout du filet de metal du bord d'attaque : R 23,6 a 24,0 sur les photos ; il touche le degivreur sur l'avion de la video
BOUCLIER_LARGE = 0.52            # largeur visible du filet, face avant, constante (0,45 a 0,65 in selon l'avion)
BOUCLIER_DOS = 0.05              # retour sur la face arriere, qui est peinte en noir jusqu'au bord
# degivreur : largeurs developpees depuis le bord d'attaque (face avant, face arriere), a 0,15 in pres
DEGIVREUR = (1.95, 2.50)         # caoutchouc ; sous R 17 face avant : [E], une main le cache sur la video
DEGIVREUR_FILM = (2.95, 3.25)    # film mat qui deborde du caoutchouc
DEGIVREUR_TAPIS = (1.35, 1.60)   # tapis chauffant plus epais
DEGIVREUR_FIN = (23.20, 23.40)   # bout du caoutchouc : rayon au bord d'attaque, rayon au coin exterieur
DEGIVREUR_FIN_FILM, DEGIVREUR_FIN_TAPIS = 23.75, 22.20
DEGIVREUR_PLIS = [21.55, 20.1, 19.55, 19.1, 18.0, 17.05, 16.55, 15.3, 14.4]      # nervures en travers les plus marquees (N330KT) ; les fines [V], places [E]
AUTOCOLLANT = dict(station=25.4, fraction=0.49, demi_long=2.17, demi_large=1.32)      # R 27,05 ; 26,65 a 27,9 selon l'avion
REPERE_JAUNE = dict(r=30.0, fraction=0.53, long=2.0, large=0.18)        # face arriere, station de mesure du calage ; R 29,5 a 30,5 selon l'avion
""")
e.fin()
e = Ed(S + "pieces_pale.py")
e.r("[7.42, 7.9, 8.4, 8.9, 9.4, 9.9, 10.4, 10.9, 11.4, 11.9, 12.5, 13.1, 13.8, 14.6, 15.5, 16.5, 17.6, 19.0,", "[7.42, 7.9, 8.4, 8.9, 9.4, 10.0, 10.6, 11.2, 11.7, 12.2, 12.6, 13.0, 13.4, 13.8, 14.2, 14.7, 15.3, 16.0, 17.3, 19.0,")
e.r("[7.42, 8.4, 9.4, 10.4, 11.4, 12.6, 14.2, 16.2, 19.0,", "[7.42, 8.4, 9.4, 10.6, 11.7, 12.6, 13.4, 14.2, 15.3, 17.0, 19.0,")
e.r("long_ = sorted(range(m), key=lambda i: -L[i]); dessus, dessous = long_[0], long_[1]", "long_ = sorted(range(m), key=lambda i: -L[i]); dessus = long_[0]; dessous = next(i for i in long_[1:] if abs(P[(i + 1) % m][0] - P[i][0]) > .5)")
e.r("((.75, .55, [(0, .115), (.02, .095), (.10, .095), (.14, 0)], 12), (1.72, .24,", "((1.13, .76, [(0, .115), (.02, .095), (.10, .095), (.14, 0)], 12), (2.06, .33,")
e.r("(1.80, .56, [(0, .115)", "(2.18, .64, [(0, .115)")
e.fin()
e = Ed(S + "pieces_moyeu.py")
e.r("ext = [(-2.62, rc(-2.62) - .02), (-2.66, rc(-2.66)), (-3.2, rc(-3.2)), (-3.8, rc(-3.8)),", "ext = [(-3.08, rc(-3.08) - .02), (-3.12, rc(-3.12)), (-3.45, rc(-3.45)), (-3.85, rc(-3.85)),")
e.fin()
e = Ed(S + "exporter.py")
e.r("prof = [(-2.66, rc(-2.66)), (-4.22,", "prof = [(-3.12, rc(-3.12)), (-4.22,")
e.fin()
e = Ed(S + "cuire.py")
e.r('"alu_moyeu": ((.47, .48, .49), .42, 1, .07, .09, ((.72, .73, .74), .55), .20),', '"alu_moyeu": ((.61, .58, .51), .55, 0, .04, .06, ((.70, .675, .61), .25), .22),      # peint en gris clair chaud : moyeu de la meme serie, manuel Hartzell 486 figure 3-3')
e.r('"contrepoids": ((.31, .308, .30), .46, 1, .12, .10, ((.58, .575, .565), .50), .30),', '"contrepoids": ((.42, .41, .39), .50, 1, .12, .10, ((.60, .59, .57), .45), .30),')
e.fin()
print("ok")
