# -*- coding: utf-8 -*-
import re
s = open("elements.py", encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
L = s.split("\n"); k = [i for i, l in enumerate(L) if l.startswith('quad("plaque de la colonne gauche (courte)"')]; assert len(k) == 1; del L[k[0]]; s = "\n".join(L)
open("elements.py", "w", encoding="utf-8").write(s)
s = open("postmod3.py", encoding="utf-8").read()
i = s.index('aj("plaque de la colonne gauche (longue)"'); j = s.index("\n", i)
s = s[:i] + '''aj("plaque de la colonne gauche", "", Z3, [20.6, 12.9, -113.19], 64, 184, "colonne", None, mV + " ; haut et bord oblique : photo D", 4., "trapèze à sommet arrondi", "de y 16,5 à y %.2f ; bord intérieur vertical à x %.2f ; bord extérieur oblique jusqu'à x 21,9 vers y 12, puis vertical ; largeur = celle du bas. Bas caché par le volant sur les photos d'avant modification" % (pb[0][1], g1[0])); O[-1]["norme"] = EL.DE''' + s[j:]
i = s.index('aj("plaque de la colonne droite (longue)"'); j = s.index("\n", i)
s = s[:i] + '''aj("plaque de la colonne droite", "", Z3, [-20.6, 12.9, -113.19], 64, 184, "colonne", None, "image de N960JB, caméra calculée sur le PFD 2", 4., "trapèze à sommet arrondi", "bord intérieur vertical à x %.2f ; bord extérieur au plus large x %.2f à y %.1f ; bas caché par le volant, pris comme à gauche [E]" % (ci[0], ce[0], ce[1])); O[-1]["norme"] = EL.DE''' + s[j:]
i = s.index('"| Plaques des deux colonnes'); j = s.index('"| CREW MUSIC', i); s = s[:i] + s[j:]
open("postmod3.py", "w", encoding="utf-8").write(s)
s = open("ecrire_faits.py", encoding="utf-8").read()
r('w("- **Norme** : les photos calées montrent deux avions d\'AVANT la modification MOD70-0800-00 (F-WWRJ, F-HAHF). L\'avion à construire est celui d\'APRÈS. Colonne « norme » : « avant » = à ne pas construire tel quel ; vide = identique avant et après.")',
  'w("- **Norme** : les cinq photos calées montrent deux avions d\'AVANT la modification MOD70-0800-00 (F-WWRJ, F-HAHF). L\'avion à construire est celui d\'APRÈS. Les pièces qui changent ont été remesurées sur deux avions d\'après modification. Colonne « norme » : « après » = à construire ; « avant » = à ne PAS construire ; vide = identique.")')
r('AV: "vu sur les photos calées (F-HAHF, F-WWRJ) ; ne pas construire tel quel", AP: "avion à construire", DE: "identique avant et après"', 'AV: "propre aux avions d\'avant modification (F-HAHF, F-WWRJ) ; à ne pas construire", AP: "avion à construire ; mesuré sur deux avions d\'après modification", DE: "identique avant et après : à construire"')
r('"Position des commandes d\'après modification : voir 4.4 ; les photos calées sont toutes d\'avant."', '"Après modification : contenu de la platine droite (sans CREW MUSIC) et aspect du compteur horaire, variable d\'un avion à l\'autre."')
r('CTRL = [', 'CTRL = [("Places relatives lues par ailleurs dans les figures du manuel (avion d\'après modification), 47 commandes en 7 groupes : DE ICE, PRESSURIZATION / ECS, quatre blocs du plafond, GMC 711", "mêmes places que mes mesures", "écart moyen 0,4 à 1,5 mm par groupe, 2,3 mm au pire"), ("Colonne droite de N960JB : DISPLAY BACKUP, BARO, fentes de carte SD, vis haute (hors calage)", "places mesurées sur les photos d\'avant", "écart de 1 mm au plus"), ("DISPLAY BACKUP gauche sur l\'image vidéo (hors calage)", "place mesurée avant", "écart de 2 mm au plus"), ("Micro de bord sur N960JB (hors calage)", "place mesurée avant", "écart de 0,7 mm"), ')
r(' ["Console, dessus", "203 mm",', ' ["Colonnes gauche et droite", "64 mm en bas", "184 mm", "x ±19,35 à ±21,9 ; y 16,5 à 9,3", "6,2°"],\n ["Console, dessus", "203 mm",')
r('w("Tôle bombée. Pour poser un élément', 'w("Les figures du manuel donnent les mêmes places à 1,4 mm près, mais des cadres gravés 3 à 10 % plus étroits que les limites ci-dessous."); w(""); w("Tôle bombée. Pour poser un élément')
i = s.index("else:\n    w(\"Après MOD70-0800-00 (PIM 960"); j = s.index("\n", s.index("w(\"\")", i)); s = s[:i] + "else:\n    raise SystemExit('postmod_texte.json manque')" + s[j:]
open("ecrire_faits.py", "w", encoding="utf-8").write(s); print("ok")
