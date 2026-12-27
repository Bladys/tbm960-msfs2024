import sys
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
rem('''se fait à la création des solides (K). Les panneaux noirs passent RT = 2,5 mm derrière la face de la tôle blanche.
[M] mesuré sur les planches (cotes de G), [E] estimé."""''', '''se fait à la création des solides (K). Les panneaux noirs passent RT = 2,5 mm derrière la face de la tôle blanche.
Écarts voulus avec G, faute de place ou parce que les planches disent autre chose : pied de l'arceau (LAT_PIED), hauteur des brides (H_BRIDE), haut de la poche (PO_HAUT), haut de la grille arrière (GR), renfoncement des prises (NICHE).
À lire par les voisins : S_PIED, LAT_PIED, Y_PIED (pied de l'arceau, platine du châssis).
[M] mesuré sur les planches (cotes de G), [P] vu sur les planches, [E] estimé."""''')
rem('''    z = 0.0; a("PUPITRE_VOYANT_BAGUE"''', '''    a("PUPITRE_VOYANT_BAGUE"''')
i = t.rindex("    return L"); t = t[:i] + '''    for q in L: q["ref"] = REF.get(q["nom"], q["ref"])
    return L
'''
rem('''def pieces():
''', '''REF = dict(PUPITRE_FACADE="[M] G.COQUE, G.FACE_AV ; planche A", PUPITRE_POCHE="[M] G.POCHE ; bord haut abaissé de 19 mm, dépouille des parois [E]", PUPITRE_PANNEAU="[M] G.PUPITRE_BAS, G.PUPITRE_HAUT ; replat de 18 mm en haut [E]",
    PUPITRE_ECRAN_CADRE="[M] G.ECRAN ; relief de 9 mm [E]", PUPITRE_ECRAN="[M] G.ECRAN", PUPITRE_TOUCHES="[M] G.TOUCHES ; 30 mm de côté, relief de 11 mm [E]", PUPITRE_ARRET_COLLERETTE="[M] G.ARRET ; hauteurs [E]", PUPITRE_ARRET_CHAMPIGNON="[M] G.ARRET ; hauteur de 49 mm [E]",
    PUPITRE_MARCHE_CORPS="[M] G.MARCHE ; hauteurs [E]", PUPITRE_MARCHE_LENTILLE="[M] G.MARCHE ; hauteurs [E]", PUPITRE_ARRET_BP="[M] G.ARRET_BP ; hauteurs [E]", PUPITRE_SELECTEUR_BASE="[M] G.SELECTEUR ; hauteurs [E]", PUPITRE_SELECTEUR="[M] G.SELECTEUR ; seize gorges, hauteur [E]",
    PUPITRE_POIGNEES="[M] G.POIGNEES_AV, planche A ; profondeur de 52 mm, embouts [E]", PUPITRE_POIGNEES_BARRES="[E] diamètre 24 mm ; la planche A ne laisse voir qu'une fente noire", SORTIE_PLATINE="[M] G.SORTIE_CABLE", SORTIE_CAPOT="[M] G.SORTIE_CABLE, planche A ; profil du coin et bouche [E]", SORTIE_MANCHONS="[E] diamètre du brin et axe : mouv_gpu_cable",
    ARCEAU_TUBE="[M] G.ARCEAU ; pied à lat 408 au lieu de 392, coudes de rayon 70 [E]", ARCEAU_BRIDES="[P] planches A, B et C ; section, hauteur 1174 au lieu de 1085 [E]", PUPITRE_ARRIERE="[M] G.FACE_AR, planches B et C", PUPITRE_GRILLE_CADRE="[M] G.GRILLE_AR ; haut arrêté sous la cassure blanche [E]", PUPITRE_GRILLE_LAMES="[M] onze lames, G.GRILLE_AR ; section [E]",
    PUPITRE_GRILLE_POIGNEE="[P] planche B ; cotes [E]", PUPITRE_LOQUET_AR="[M] G.LOQUET_AR, planche B ; palette et pêne [E]", PUPITRE_NICHE="[M] G.ARRIVEE ; remontée de 32 mm, profondeur de 34 mm [E]", PUPITRE_PRISE_SECTEUR="[M] G.ARRIVEE ; embase et couvercle d'une CEE 63 A [E]", PUPITRE_PRISE_COMMANDE="[M] G.ARRIVEE, planche B ; huit broches [E]",
    PUPITRE_SECTIONNEUR_PLATINE="[M] G.SECTIONNEUR, planche C ; épaisseur [E]", PUPITRE_SECTIONNEUR="[M] G.SECTIONNEUR, planche C ; hauteurs [E]")


def pieces():
''')
open(f, "w", encoding="utf-8").write(t); print("ok")
