# -*- coding: utf-8 -*-
"""construire_moteur.py : pieces ajoutees au capot, libelles, densites."""
S = open("src0/construire_moteur.py", encoding="utf-8").read()


def rempl(a, b, n=1):
    global S
    if S.count(a) != n: raise SystemExit("motif trouve %d fois : %s" % (S.count(a), a[:90]))
    S = S.replace(a, b)


rempl('CAPOT_INF=("Capot inférieur : volets, entrées NACA, rejets du séparateur", (0, -52, -20), "FIXE")', 'CAPOT_INF=("Capot inférieur : ouverture du train avant, entrée NACA gauche, joints à vis quart de tour", (0, -52, -20), "FIXE")')
rempl('pose(P.purges(), "DRAINS", G, "Mât de purge et drains", "[F]", (0, -60, -20), "K", .8)\n',
      'pose(P.ouies_ventre(), "OUIES_VENTRE", G, "Ouïes de ventilation du ventre, trois par côté, et bagues des deux sorties rondes du séparateur", "[P] [V]", (0, -56, -20), "K", .8)\n'
      'pose(P.goulotte_ventre(), "GOULOTTE_VENTRE", G, "Goulotte de sortie d\'air du côté droit, son conduit et son volet", "[P] [V]", (-6, -58, -20), "K", 1.0)\n'
      'pose(P.purges(), "DRAINS", G, "Mât de drainage, tube blanc et purge, à gauche sous le ventre", "[P]", (0, -60, -20), "K", .8)\n')
rempl('pose(P.calculateur(), "CALCULATEUR_EEC", M,', 'pose(P.calculateur().T(PM.tra(0, 4.3, 0)), "CALCULATEUR_EEC", M,')
rempl('pose(P.boitier_allumage(), "BOITIER_ALLUMAGE", M,', 'pose(P.boitier_allumage().T(PM.tra(7.0, 7.9, 0)), "BOITIER_ALLUMAGE", M,')
rempl('"Brides et goulottes du conduit d\'admission", "[E]"', '"Brides du conduit d\'admission", "[E]"')
rempl('pose(P.cloison_pare_feu(), "CLOISON_PAREFEU"', 'pose(P.sorties_separateur(), "SORTIES_SEPARATEUR", A, "Dérivation du séparateur inertiel : chambre et ses deux gaines vers les trous ronds du ventre", "[PIM] principe, tracé [E]", (0, -34, -44), densite=.6, **k)\npose(P.cloison_pare_feu(), "CLOISON_PAREFEU"')
rempl('"Condenseur de climatisation et soufflante"', '"Condenseur de climatisation, sa grille et sa soufflante"')
rempl('"Radiateur d\'huile et vanne thermostatique"', '"Radiateur d\'huile, bloc thermostatique et boîte à air"')
open("src/construire_moteur.py", "w", encoding="utf-8", newline="\n").write(S); print("construire_moteur.py ecrit", len(S))
