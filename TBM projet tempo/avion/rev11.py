W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:110]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("LISEZMOI_modele.md", [
    ("« Blanc neutre » et « Cone noir ».", "« Blanc neutre » et « Cône noir »."),
    ("Maj+C pour prendre les commandes, puis Ctrl+E.", "Maj+C (touche par défaut) pour prendre les commandes, puis Ctrl+E."),
    ("au sol, clic sur la porte, ou Maj+E : poignée,", "au sol, clic sur la porte, ou Maj+E (touche par défaut) : poignée,"),
    ("- L'immatriculation se lit dans le bon sens des deux côtés.", "- L'immatriculation se lit dans le bon sens des deux côtés : blanche sur la livrée 960, noire sur la livrée « Blanc neutre ». Si elle ne se voit pas, remplacer `[TBM960_IMMAT_COULEUR]` par `white` dans `attachments\\Rays\\TBM960_Fuselage\\panel\\panel.cfg`."),
    ("| Longueur totale | 10,79 m au lieu de 10,736 m |", "| Longueur totale | 10,82 m au lieu de 10,736 m : la pointe du cône est environ 5 cm trop en avant, le cône de queue 4 cm trop en arrière |"),
    ("| Longueur | 10,736 m | 10,79 m | manuel d'information pilote (PIM) du TBM 960 |", "| Longueur | 10,736 m | 10,82 m | manuel d'information pilote (PIM) du TBM 960 |"),
    ("| Sommet de la dérive au-dessus de l'axe d'hélice | 2,915 m | 2,907 m | PIM, vue de côté |", "| Hauteur | 4,355 m, avion à plat et amortisseurs détendus ; 3,89 à 4,0 m pour les avions garés sur les photos | 3,88 m, avion posé | PIM ; photos |"),
    ("| Envergure du plan horizontal | 4,988 m | 4,983 m | PIM |", "| Envergure du plan horizontal | 4,988 m | 4,986 m | PIM |"),
    ("1 308 mm de large à ce joint.", "1 303 mm de large à ce joint."),
    ("| Placards | trois placards d'options du manuel ne sont pas posés |", "| Placards | trois placards d'options du manuel ne sont pas posés : n° 4 (grand filet à bagages), n° 31 (porte-manteau) et n° 33 (guide de boucle de ceinture) |"),
    ("clic, touche des portes ou embarquement donnent le même mouvement. Au sol seulement |", "le clic et la touche des portes donnent le même mouvement. Au sol seulement |"),
    ("Trois images par jeu : `ALBD` (couleur), `COMP` (occlusion, rugosité, métal), `NORM` (relief, convention DirectX).", "Trois images par jeu : `ALBD` (couleur), `COMP` (occlusion, rugosité, métal), `NORM` (relief, convention DirectX). « 4096 / 2048 » veut dire : couleur en 4096, les deux autres en 2048. Les étiquettes n'ont qu'une image de couleur, avec transparence."),
    ("L'immatriculation n'est dans aucune texture : le simulateur l'écrit sur deux films transparents, réglés par `attachments\\Rays\\TBM960_Fuselage\\panel\\panel.cfg`.",
     "L'immatriculation n'est dans aucune texture : le simulateur l'écrit sur deux films transparents, réglés par `attachments\\Rays\\TBM960_Fuselage\\panel\\panel.cfg`. Sa couleur se choisit livrée par livrée, dans `livery.cfg` : section `[Panel_DynamicParameters]`, `param.0 = \"TBM960_IMMAT_COULEUR,black\"`. L'image `TBM960_IMMATRICULATION_APERCU_ALBD.png` ne sert qu'à Blender et au visionneur."),
    ("Les nœuds terminés par `_2` ou `_3` sont la suite du même maillage : le format limite chaque maillage à 65 535 sommets.", "Les nœuds terminés par `_2` ou `_3` sont la suite du même maillage, coupé pour rester sous 65 535 sommets."),
    ("- Photos de TBM 960 sur Wikimedia Commons : ", "- Photos de TBM 960 sur Wikimedia Commons : [OE-EMH](https://upload.wikimedia.org/wikipedia/commons/5/53/OE-EMH_-_Socata_TBM960_-_Aerodrome_d%27Aubenas_dec_2024.jpg), "),
    ("| `rendus\\` | images |", "| `rendus\\` | images : hélice, moteur et capot (01 à 21), train avant (22 à 38), avion complet dans `rendus\\avion\\` |")])
