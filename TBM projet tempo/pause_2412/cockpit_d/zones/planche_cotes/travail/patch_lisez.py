import os
F="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail/lisezmoi.py"
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:80]); return t.replace(a,b)
t=open(F,encoding="utf-8").read()
t=une(t,"- Dessous : lèvre arrondie, tôle noire, prise USB et prise casque côté pilote, tirette RAM AIR et son verrou côté droit.",
"- Dessous : lèvre arrondie ; tôle noire qui s'incline de 15,6 degrés vers le nez sous son bord droit, avec un bossage autour de la prise casque (côté pilote seulement) et un gousset de chaque côté de la console, tracés d'après cinq photos recoupées ; prise USB et son étiquette, prise casque ; à droite, tirette RAM AIR (boîtier carré, pastille ronde) et son verrou.")
t=une(t,"et la tôle noire jusqu'à la casquette. Visserie : 25 vis bombées, 8 vis cruciformes, 8 vis des cadres Garmin.","et la tôle noire jusqu'à la casquette et derrière la garniture de paroi (x 23,86). Visserie : 25 vis bombées, 8 vis cruciformes, 8 vis des cadres Garmin.")
t=une(t,"- Profondeurs qu'aucune photo ne montre : fond des platines, dessous des capots, socle des poussoirs, dos des tôles.","- Profondeurs qu'aucune photo ne montre : fond des platines, dessous des capots, socle des poussoirs, dos des tôles, creux de la prise casque (4,6 mm). RAM AIR est 15 mm devant la tôle, à 5 mm près.")
t=une(t,"- Rebord du dessous arrêté à x = ±4,20 devant la console centrale.","- Rebord du dessous arrêté à x = ±4,20 devant la console centrale ; retour de 18 mm vers le nez le long du bossage et des goussets.")
t=une(t,"## Ce qui reste imparfait\n","## Ce qui reste imparfait\n\n- @VOISINS@")
t=t.replace("@VOISINS@\n\n- Finesse","@VOISINS@\n- Finesse")
t=une(t,'f = Z + "sortie/LISEZMOI.md"','V = open(Z + "travail/voisins.txt", encoding="utf-8").read().strip(); S = S.replace("@VOISINS@", V)\nf = Z + "sortie/LISEZMOI.md"')
open(F+".neuf","w",encoding="utf-8").write(t); os.replace(F+".neuf",F)
open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail/voisins.txt","w",encoding="utf-8").write("La garniture de paroi et la casquette de `coque` (forme de 21 h 51) passent 25 à 35 mm trop à l'intérieur : elles cachent CB LIGHT, la moitié de BARO et le bord gauche des platines. Vraies cotes envoyées à `coque` le 24/12 à 22 h 50 ; mes platines sont à leur place mesurée.")
print("ok")
