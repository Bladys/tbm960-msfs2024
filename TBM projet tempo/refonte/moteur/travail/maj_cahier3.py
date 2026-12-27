# -*- coding: utf-8 -*-
import re
F = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/CAHIER.md"; t = open(F, encoding="utf-8").read()
def r(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
# 1
r("on ne comprend pas ce qui tient la porte.", "on ne comprend pas ce qui tient la porte. Les deux images du 930 (930_6, 930_7 ; planche 03) montrent le même principe, lisible d'un coup d'œil : crochet coudé vert dans la bouche du tube blanc, bout qui ressort dessous.")
r("(20,60 ; 10,23 ; 65,09) → (20,72 ; 10,20 ; 66,33)", "(20,60 ; 10,25 ; 65,09) → (20,72 ; 10,22 ; 66,33)")
r("| Ø 0,32 in, à 0,65 in (± 0,12) derrière la bouche |", "| Ø 0,32 in, centré sur la branche basse, 0,74 in derrière la bouche (mesuré 0,65 ± 0,12) |")
r("| Goujon sous le tube |", "| Décrochage | la barre pivote et coulisse en même temps (images 70 à 98) : la branche basse du vrai crochet couperait la paroi du tube de part en part [calculé] | manœuvre non vue | à la fermeture, la tige remonte d'abord de 0,8 in, puis la barre pivote ; à l'ouverture, l'inverse. Reste un frottement de 0,1 in caché dans l'épaisseur du tube. Donner à TIGE sa propre plage (`articulations.py` l. 13) : mêmes noms, même durée |\n| Goujon sous le tube |")
r("la tige tourne d'un quart de tour, pointe vers la charnière, pendant qu'elle coulisse ;", "la tige tourne d'un quart de tour pendant qu'elle coulisse, pointe vers la charnière (270° autour de l'axe pivot → pied ; il faut 0,45 in de plus au pied) ;")
# 2
r("- Même cause, plus petites :", "- Effacées aussi, sans doute pour la même raison (non vérifié une par une) :")
# 3
r("- Tube du nœud gauche gris sombre avec une coupure nette : il partage ses pixels avec celui de droite (65 % de sa peau). 13 % de la surface vue partage ainsi ses pixels avec une pièce éloignée.", "- Tube du nœud gauche gris sombre, avec une coupure nette : 65 % de sa peau a moins d'un quart de sa lumière, parce que ses pixels sont ceux du tube droit, recopiés tels quels. 13 % de la surface vue partage ainsi ses pixels avec une pièce éloignée.")
# 5
r("- Bandes de part et d'autre des nervures beaucoup trop sombres, à bords en dents de scie.", "- Bandes de part et d'autre des nervures (`raidisseurs` l. 899, finition composite_semelle) beaucoup trop sombres, à bords en dents de scie.")
r("- Le dos de la prise d'air en demi-dôme manque :", "- Le dos de la prise d'air en demi-dôme (`event_porte` l. 1105) manque :")
r("aucune face vue de dos, rien ne manque à l'œil, sauf le crochet cassé du point 1.", "rien ne manque à l'œil, sauf le crochet cassé du point 1. Ce contrôle ne voit pas toutes les faces effacées : l'export doit réunir ce qui se voit à plusieurs ouvertures (`ouverte(nom, k)` accepte déjà une fraction).")
# 6
r("- Triangles : 61 172 sont une copie réservée au puits de train ; un tiers du compartiment n'est jamais vu portes ouvertes. Un tube plus rond se paie avec ceux-là.", "- Répétitions : la trame des gaines rouges et le gaufrage de la batterie sont réguliers d'un bout à l'autre ; le vrai a des plis, des marques et des reflets cassés.\n- Triangles : 61 172 sont une copie réservée au puits de train ; un tiers du compartiment n'est jamais vu par les portes (60 vues, capot en place). Un tube plus rond se paie avec ceux-là.")
r("Mieux rangées, à mémoire égale : ALENTOUR 0,80 → 1,25 px/mm, MOTEUR 1,24 → 2,16, CAPOT 1,03 → 1,45, CAPOT_INT 0,48 → 0,71 (× 2 en 4096). Le reste par des", "Mieux rangées, à mémoire égale : ALENTOUR 0,80 → 1,25 px/mm, CAPOT 1,03 → 1,45. MOTEUR garde 1,24 px/mm et sa place libre accueille l'intérieur des portes et les barres (0,48 → 0,96), ce qui supprime la petite planche CAPOT_INT de 2048 : tout est en 4096, avec 17 Mo de moins. Le reste par des")
# b
a, b = t.index("Planches : M = "), t.index("Par nœud, visé :")
L = [("TIGE_G + TIGE_D (crochet, épingle, cordelette) *", "refaire", 2333, 7000, "alu nu, vert, inox ; M"), ("TIRANT_G + TIRANT_D *", "retoucher", 566, 1400, "alu nu ; M"), ("CROCHET_TIRANT_G + D (fixes) *", "supprimer", 308, 0, ""),
     ("Intérieur de PORTE_G + PORTE_D (nervures, loquets, crochet, agrafe, patin, chape) *", "refaire", 8011, 13000, "composite peint ; M"), ("Coupelle de la prise d'air en demi-dôme *", "créer", 0, 300, "gris-vert ; M"),
     ("BATI_MOTEUR (bras, nœuds, gousset, trou)", "refaire", 5918, 12000, "blanc brillant ; A"), ("RUBANS_BATI", "retoucher", 15118, 10000, "ruban brun, liens bleus ; A"), ("TUBES_PRELEVEMENT (avec bulbe et venturi)", "refaire", 5315, 12000, "inox poli, doré aux soudures ; A"),
     ("VANNES + COLLIERS_PRELEVEMENT", "retoucher", 25332, 23000, "champagne brossé, inox ; A"), ("GAINES_ANNELEES", "retoucher", 19784, 15000, "caoutchouc noir, tissu gris ; A"), ("GAINES_ANTIFEU (rouges)", "refaire", 8498, 13000, "silicone lisse ; A"),
     ("COLLIERS_DURITES + COLLIERS", "garder", 10818, 10500, "inox, caoutchouc ; A, M"), ("TRESSES, FAISCEAUX, FAISCEAUX_CLOISON, CONNECTEURS", "retoucher", 22359, 28500, "tresse, nickel ; A, M"), ("CAISSON_ISOLE + CAISSON_FERRURES (batterie)", "retoucher", 7383, 10000, "aluminium gaufré ; A et tuile GAUFRE"),
     ("DEMARREUR, BOITIER_ALLUMAGE, SILENTBLOCS, BRAS_TENDEUR, REGULATEUR_CARBURANT", "retoucher", 15636, 19000, "remettre les pièces effacées ; A, M"), ("ALTERNATEUR + COMPRESSEUR + CONDENSEUR", "garder", 27637, 26000, "A"), ("CLOISON_PAREFEU, PLENUM_RACCORD, FERRURES_VERTES", "retoucher", 17160, 17700, "A"),
     ("INJECTEURS, RAMPES_CARBURANT, CLOISON_MOTEUR_1 à 3", "retoucher", 5639, 2600, "ôter ce qui est caché ; M"), ("Nœud MOTEUR_AVANT (réducteur, bride C, régulateur d'hélice, balais)", "supprimer, sous condition", 11072, 1000, "M"), ("Reste (poutre, circuit d'huile, platines, pompe, boîtiers, bouchon, arbre)", "garder", None, 40000, "A, M"),
     ("Nœud MOTEUR_OUVERTURES (prise d'air, tuyères)", "retoucher", 27946, 18000, "M"), ("Nœuds MOTEUR_PUITS_1, 2, 3 (copie vue par le puits de train)", "refaire", 61172, 15000, "M, A")]
m = [x for x in L if not x[0].endswith("*")]; reste = 325361 - sum(x[2] for x in m if x[2] is not None); L = [(n, a_, reste if v is None else v, w, z) for n, a_, v, w, z in L]; m = [x for x in L if not x[0].endswith("*")]; c = [x for x in L if x[0].endswith("*")]; f = lambda n: ("%d" % n) if n < 1000 else "%d %03d" % (n // 1000, n % 1000)
print("reste", reste, "| moteur", sum(x[2] for x in m), "->", sum(x[3] for x in m), "| capot", sum(x[2] for x in c), "->", sum(x[3] for x in c))
T = "Planches 4096 : A = TBM960_ALENTOUR ; M = TBM960_MOTEUR, qui accueille aussi l'intérieur des portes et les barres (aujourd'hui TBM960_CAPOT_INT). Chacune : couleur, relief, et ombre-rugosité-métal. Chaque triangle n'est compté qu'une fois.\n\n| Pièce (* module CAPOT) | Action | Triangles : actuels → visés | Matière ; planche |\n|---|---|---|---|\n" + "".join("| %s | %s | %s → %s | %s |\n" % (n, a_, f(v), f(w), z) for n, a_, v, w, z in L)
T += "\nTotaux : module MOTEUR 325 361 → %s ; pièces du capot %s → %s ; compartiment affiché portes ouvertes 236 243 → %s. Les seuils de distance actuels restent bons.\n" % tuple(f(k) for k in (sum(x[3] for x in m), sum(x[2] for x in c), sum(x[3] for x in c), sum(x[3] for x in m) - 33000))
T += "**Condition.** MOTEUR_AVANT, n1 et n6 ne se voient pas par les portes, mais se verraient avec le réglage facultatif `TBM960_MOTEUR_TOUJOURS_VISIBLE` (moteur montré sans capot, déjà incomplet aujourd'hui). Demander à la personne avant de les ôter.\n"
t = t[:a] + T + t[b:]
r("Garder moins de 65 000 sommets par maillage, limite déjà posée dans `exporter_moteur.py`.", "Moins de 65 000 sommets par maillage : `exporter_moteur.py` coupe déjà au-delà.")
r("| n1, n6 | jamais vus | supprimer |", "| n1, n6 | jamais vus par les portes | supprimer, même condition que MOTEUR_AVANT (partie b) |")
# d
a, b = t.index("- Nœuds CAPOT : "), t.index("- Le compartiment n'est affiché")
t = t[:a] + """- Nœuds CAPOT : TBM960_CAPOT, CAPOT_FIXE, CAPOT_FIXE_2, PORTE_G, PORTE_D, PORTE_G_MESH, PORTE_D_MESH, TIRANT_G, TIRANT_D, TIRANT_G_MESH, TIRANT_D_MESH, TIGE_G, TIGE_D, TIGE_G_MESH, TIGE_D_MESH, FX_ECH_G, FX_ECH_D.
- Nœuds MOTEUR : TBM960_MOTEUR, COMPARTIMENT_MOTEUR, MOTEUR_OUVERTURES, MOTEUR_PUITS, MOTEUR_PUITS_1, MOTEUR_PUITS_2, MOTEUR_PUITS_3, MOTEUR_AVANT, MOTEUR_ARRIERE, MOTEUR_FAISCEAUX, MOTEUR_GENERATEUR, ENTOURAGE_EQUIPEMENTS, ENTOURAGE_EQUIPEMENTS_2, ENTOURAGE_GAINES, ENTOURAGE_STRUCTURE, ENTOURAGE_STRUCTURE_2, ARBRE_HELICE, ARBRE_HELICE_MESH, BOUCHON_HUILE, BOUCHON_HUILE_MESH, ATTACH_POINT_Oil_Dipstick, TAMIS_ENTREE.
- Animations (0 à 3,33 s, 101 clés) : CAPOT_PORTE_G et CAPOT_PORTE_D (PORTE tourne sur la charnière, TIRANT sur son pivot, TIGE coulisse de 0,117 m), MOTEUR_BOUCHON_HUILE.
- Variables et repères lus par le jeu : TBM960_CAPOT_GAUCHE_POSITION, TBM960_CAPOT_DROIT_POSITION, TBM960_CAPOT_GAUCHE_OUVERT, TBM960_CAPOT_DROIT_OUVERT, L:1:TBM960_MOTEUR_TOUJOURS_VISIBLE, Anim_Oil_Cap_Position, Anim_Oil_Cap_Position_Progression, OIL_COVER.
""" + t[b:]
# e
r("refaire le calcul des bouts, qui doit rendre zéro bout libre.", "refaire le calcul des bouts, qui doit rendre zéro bout libre, hors bouches ouvertes justifiées (gaine crème n169, gros tubes des nœuds).")
r("2. Pied de barre, des deux côtés : bras, gousset, trou, crochet, épingle, cordelette, rangement.", "2. Pied de barre, des deux côtés : bras, gousset, trou, crochet, épingle, cordelette, rangement, mouvement ; vérifier à dix instants de l'animation.")
a = t.index("**Non vérifié** :"); t = t[:a] + """**Non vérifié** : rien n'a été rejoué dans le jeu ; tout le côté droit du compartiment (aucune photo du vrai) ; manœuvre réelle de décrochage et hauteur de la barre rangée ; départ avant de n162, n170 à 176 et n179 ; pied de n139 ; fluide de n122 ; rôle du soufflet derrière l'alternateur et des embouts de la prise d'air ; tringle vue à 846 s ; prise de parc et son câble dans le coin bas gauche de la cloison ; triangles « jamais vus » depuis le puits, la prise d'air et l'échappement (à recalculer avant de supprimer) ; seconde carte de pixels pour les ombres dans le jeu.
"""
open(F, "w", encoding="utf-8", newline="\n").write(t); print(t.count("\n"), "lignes")
