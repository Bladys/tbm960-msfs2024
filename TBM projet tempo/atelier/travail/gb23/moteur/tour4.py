"""tour 4 : photo du dessus (plaque du reniflard, bouchon d'huile, patte du réservoir), tranches de la grille à l'endroit, tambour de la cloche, densité de texture"""
import sys
D = sys.argv[1]
def ouvre(n):
    global s, nom
    nom = D + "/" + n; s = open(nom, encoding="utf8").read()
def ferme(): open(nom, "w", encoding="utf8").write(s)
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (nom, s.count(a), a[:100]); s = s.replace(a, b)
ouvre("part2.py")
r('''F.append((B_, A, A + o, B_ + o)); k += 1; U.append([(1200 + w, 3 * (k % 4)), (1200, 3 * (k % 4)), (1200, 3 * (k % 4) + e), (1200 + w, 3 * (k % 4) + e)])''',
  '''F.append((A, B_, B_ + o, A + o)); k += 1; U.append([(1200, 3 * (k % 4)), (1200 + w, 3 * (k % 4)), (1200 + w, 3 * (k % 4) + e), (1200, 3 * (k % 4) + e)])''')
r('''FIX_AR = [(-57, 64.5, 429), (62, 92, 422)]''', '''FIX_AR = [(-59, 66, 429), (62, 92, 422)]''')
r('''[(x - 18, z + 24), (x - 18, z - 4), (x - 9, z - 11.5), (x + 8, z - 11.5), (x + 17, z - 4), (x + 19, z + 24)]''', '''[(x - 16, z + 24), (x - 16, z - 4), (x - 9, z - 12.5), (x + 2, z - 12.5), (x + 14, z - 3), (x + 18, z + 24)]''')
r('''p = p + an(adouci(ch([(-71, -40), (-78, 28), (-20, 0), (-50, -46)]), [10, 12, 14, 10], 45), [(0, 434), (0, 439), (1.4, 440.6)], NOIR, FH, bouts=(False, True))''',
  '''p = p + an(ch(enveloppe([(-67.8, 19, 11), (-66.4, -30, 11), (-28.8, 1.3, 14)], 10)), [(0, 428), (0, 439), (1.4, 440.6)], NOIR, FH, bouts=(False, True))''')
r('''    M = tra(-2 * m, 0, 25 * m) @ FH @ rot("Z", 24); p = rv([(426, 16), (433, 16), (433, 19), (438.8, 18.8), (440, 16.6), (437.6, 14.2), (437.6, 0)], 16, "gb_orange", M, seuil=50)
    return p + an([(-15.4, -3.2), (15.4, -3.2), (15.4, 3.2), (-15.4, 3.2)], [(0, 437), (0, 441.2), (1.3, 442.4)], "gb_orange", M, bouts=(False, True))''',
  '''    M = tra(0, 0, 28.5 * m) @ FH @ rot("Z", 24); p = rv([(426, 14), (433.6, 14), (433.6, 16.6), (439.4, 16.4), (440.6, 14.6), (438, 12.6), (438, 0)], 16, "gb_orange", M, seuil=50)
    return p + an([(-13.8, -3.4), (13.8, -3.4), (13.8, 3.4), (-13.8, 3.4)], [(0, 437.4), (0, 442), (1.3, 443.2)], "gb_orange", M, bouts=(False, True))''')
r('''pose(v_creuse(5, n=6), [((-67, 440.4, -31), HAUT), ((-67.5, 440.4, 17), HAUT), ((-34, 440.4, -5), HAUT)])''', '''pose(v_creuse(5), [((-66.4, 440.4, -30), HAUT), ((-67.8, 440.4, 19), HAUT), ((-28.8, 440.4, 1.3), HAUT)])''')
ferme()
ouvre("part3.py")
r('''rv([(31, 88), (62, 88)], 18, "noir_mat")''', '''rv([(31, 91.5), (62, 91.5)], 18, "noir_mat")''')
ferme()
ouvre("fin2.py")
r('''def pieces():
''', '''DENSITE = dict(CARTER=.85, CYLINDRE=.5, PLATINE=.7, BERCEAU=.5, PLOTS=.6, VENTILO=.6, CLOCHE=.8, VOLUTE=.9, ALTERNATEUR=.9, BOITIER_AR=.9, REDRESSEUR=.75, EQUERRE=.8, RESERVOIR=1.15, POT=1.1, LANCEUR=1.3, CULBUTEURS=1.4, COMMANDES=1.4, BOUCHON_RESERVOIR=1.5, BOUCHON_HUILE=1.5,
    BOUCHONS_CARTER=1.4, POIGNEE_LANCEUR=1.4, FILTRE_GAZOLE=1.3, INJECTION=1.3, ANNEAU=1.4, CONTACTEUR=1.3, BARRE_MASSE=1.3, DEMARREUR=1.15, VIS=1.3, COLLIERS=1.3)      # texture : plus de pixels aux petites pièces regardées de près, moins aux grandes surfaces unies ou cachées


def pieces():
''')
r('''    return L''', '''    for d in L: d["densite"] = DENSITE.get(d["nom"][4:], 1.0)
    return L''')
ferme()
