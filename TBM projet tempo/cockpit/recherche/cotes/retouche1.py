# -*- coding: utf-8 -*-
"""Retouches de elements.py : noms complets, boule de train, dalles du MD302, diametre des disjoncteurs"""
s = open("elements.py", encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
r('''for u, nom, code, x, dy, da in (("L", "PFD 1 (GDU 1250W gauche), cadre", "GAU-009"''', '''for u, nom, code, x, dy, da in (("L", "PFD 1 (GDU 1250W gauche), cadre", "GAU-009"''')
r('''    dansP("dalle allumée de cet écran", code''', '''    court = {"L": "PFD 1", "M": "MFD", "R": "PFD 2"}[u]
    dansP(court + ", image allumée", code''')
r('dansP("vis de cadre, " + n, code', 'dansP(court + ", vis de cadre, " + n, code')
r('dansP("touche %d sous l\'écran" % k', 'dansP(court + ", touche %d" % k')
r('dansP("languette GARMIN en haut du cadre"', 'dansP(court + ", languette GARMIN en haut du cadre"')
r('dansP("fente de carte SD " + n', 'dansP(court + ", fente de carte SD " + n')
r('for x in (1.956, 1.197, -.235, -4.481): dansP("GMC 711, filet blanc vertical"', 'for q, x in enumerate((1.956, 1.197, -.235, -4.481)): dansP("GMC 711, filet blanc vertical %d" % (q + 1)')
r('"rectangle", "2,4 pouces de diagonale [D]")', '"rectangle", "taille officielle : 2,4 pouces en QVGA 4:3, donc 48,8 x 36,6 mm [D] ; prendre celle-ci")')
r('[8.31, 6.02, -116.07], 38., 38., "photos A et E croisées", 5., "disque noir à jante blanche", "position', '[8.31, 6.02, -116.07], 26., 26., "photos A et E croisées", 5., "disque noir à jante blanche", "diamètre lu en hauteur dans la photo E ; position')
r('MM), 3. if lu_ else 5., "poussoir de disjoncteur", "" if lu_', 'MM), 3. if lu_ else 5., "poussoir de disjoncteur", "diamètre supposé [E] : trou de panneau 7/16 in du Klixon 7274" if lu_')
r('"photo E, projeté sur la bande", 4., "poussoir de disjoncteur" if "garde" not in nom else "garde rouge")', '"photo E, projeté sur la bande", 4., "poussoir de disjoncteur" if "garde" not in nom else "garde rouge", "taille supposée [E]")')
open("elements.py", "w", encoding="utf-8").write(s); print("ok")
