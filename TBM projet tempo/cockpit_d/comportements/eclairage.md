# Éclairage du poste

Écrit par `outils/ecrit_eclairage.py` : ne pas corriger ce fichier, mais `outils/eclairage_modele.md` ou le programme, puis relancer.

Rien de tout cela n'a encore été vu dans le jeu. Les forces sont estimées ou calculées, jamais mesurées.

## 1. Les fichiers

| Fichier | Contenu | Où il va |
|---|---|---|
| `lampes.json` | 16 nœuds sans maille : nom, parent, position et quaternion absolus au repos, en mètres dans le repère du modèle | dans le modèle du poste (`socle/jeu.py`), niveau 0 et suivants |
| `eclairage.cfg` | 16 lignes `lightdef` | `config/systems.cfg` de la pièce du poste |
| `effects/*.fx` | 8 effets | dossier `effects` de la même pièce |

La méthode est celle des feux extérieurs, déjà vus dans le jeu : une lampe est attachée à un nœud vide, et le +Z de ce nœud est l'axe du faisceau. `LocalPosition` et `LocalRotation` restent à zéro.

## 2. Les lampes

| Nœud | Ce qu'elle éclaire | Commande | Circuit | Barre, disjoncteur | Rhéostat | Force, faisceau |
|---|---|---|---|---|---|---|
| `LUM_POSTE_LISEUSE_G` | Plafonnier pilote : par-dessus l'appuie-tête, le volant et les genoux | toucher `SUP_028` ; CABIN coupe tout | `Circuit_PLAFONNIER_G` | BUS_2, `DIS_060` | 5 | 60 cd, 18 à 50° |
| `LUM_POSTE_RENVOI_G` | Lumière renvoyée du plafonnier pilote | toucher `SUP_028` ; CABIN coupe tout | `Circuit_PLAFONNIER_G` | BUS_2, `DIS_060` | 5 | 1.5 cd, ronde |
| `LUM_POSTE_SECOURS_G` | Projecteur de secours pilote : la planche ; le faisceau suit la tête orientable | molette `SUP_027` | `Circuit_EMER_LIGHT` | BATT_BUS, `DIS_077` | 7 | 55 cd, 16 à 40° |
| `LUM_POSTE_LISEUSE_D` | Plafonnier place droite : par-dessus l'appuie-tête, le volant et les genoux | toucher `SUP_029` ; CABIN coupe tout | `Circuit_PLAFONNIER_D` | BUS_2, `DIS_060` | 6 | 60 cd, 18 à 50° |
| `LUM_POSTE_RENVOI_D` | Lumière renvoyée du plafonnier place droite | toucher `SUP_029` ; CABIN coupe tout | `Circuit_PLAFONNIER_D` | BUS_2, `DIS_060` | 6 | 1.5 cd, ronde |
| `LUM_POSTE_SECOURS_D` | Projecteur de secours place droite : la planche ; le faisceau suit la tête orientable | molette `SUP_027` | `Circuit_EMER_LIGHT` | BATT_BUS, `DIS_077` | 7 | 55 cd, 16 à 40° |
| `LUM_POSTE_RENVOI_SECOURS` | Lumière renvoyée des projecteurs de secours | molette `SUP_027` | `Circuit_EMER_LIGHT` | BATT_BUS, `DIS_077` | 7 | 1.5 cd, ronde |
| `LUM_POSTE_ACCES` | Lampe d'accès : le plancher entre les sièges et l'entrée du poste | ACCESS `SUP_008` | `Circuit_ACCESS` | BATT_BUS, `DIS_079` | aucun | 30 cd, 35 à 75° |
| `LUM_POSTE_DISJONCTEURS` | Réglette CB LIGHT : le panneau de disjoncteurs | CB LIGHT `GAU_012` | `Circuit_CB_LIGHT` | BUS_2, `DIS_061` | 8 | 3 cd, 45 à 85° |
| `LUM_POSTE_CASQUETTE_G` | Tube sous la casquette, à gauche | PANEL `SUP_006` | `Circuit_PANEL_LIGHT` | BUS_2, `DIS_061` | 3 | 1.2 cd, 50 à 95° |
| `LUM_POSTE_CASQUETTE_C` | Tube sous la casquette, au centre | PANEL `SUP_006` | `Circuit_PANEL_LIGHT` | BUS_2, `DIS_061` | 3 | 1.2 cd, 50 à 95° |
| `LUM_POSTE_CASQUETTE_D` | Tube sous la casquette, à droite | PANEL `SUP_006` | `Circuit_PANEL_LIGHT` | BUS_2, `DIS_061` | 3 | 1.2 cd, 50 à 95° |
| `LUM_POSTE_PUPITRE` | Pupitre et manettes | PANEL `SUP_006` | `Circuit_PEDESTAL` | BUS_2, `DIS_061` | 3 | 3 cd, 22 à 48° |
| `LUM_POSTE_ECRAN_G` | Lueur de l'écran gauche | aucune : suit l'écran | aucun |  | 9 | 1 cd, 70 à 150° |
| `LUM_POSTE_ECRAN_C` | Lueur de l'écran central | aucune : suit l'écran | aucun |  | 10 | 1 cd, 70 à 150° |
| `LUM_POSTE_ECRAN_D` | Lueur de l'écran droit | aucune : suit l'écran | aucun |  | 11 | 1 cd, 70 à 150° |

- Le vrai avion a deux liseuses avant, deux projecteurs de secours au plafond, une réglette au-dessus des disjoncteurs, des tubes sous la casquette et des spots d'accès [manuel, p. 813 à 820]. Les lampes de lumière renvoyée et la lueur des écrans n'existent pas comme pièces : elles remplacent ce que le jeu ne calcule pas.
- Les deux projecteurs de secours sont enfants de `SUP_024` et `SUP_025` : le faisceau suit la tête orientable, ±8°.
- La lueur des écrans suit leur vraie luminosité. Le jour, elle ne se voit pas.

## 3. Les rhéostats

| Numéro | Bouton | Valeur |
|---|---|---|
| 3 | PANEL `SUP_006` | 0 à 100 ; à fond à gauche, tout s'éteint |
| 4 | aucun | toujours 100 : lampes de la cabine, à venir |
| 5 et 6 | plafonniers, au toucher | 100, 60, 30, puis éteint |
| 7 | molette de secours `SUP_027` | 0 à 100 |
| 8 | aucun | toujours 100 : CB LIGHT est tout ou rien |
| 9, 10, 11 | aucun | lueur des écrans gauche, central, droit |

La boucle `AUTO_ECLAIRAGE` est seule à les écrire. ACCESS se coupe après trois minutes si la barre CRASH LEVER est baissée, comme dans le manuel (p. 813).

## 4. Ce qu'il faut changer dans les autres pièces

1. **`TBM960_Fuselage/config/systems.cfg`**
   - Retirer `CABINE_FEU_POSTE_D` et `CABINE_FEU_POSTE_G` : les plafonniers du poste les remplacent.
   - `CABINE_FEU_ACCES_D` et `CABINE_FEU_ACCES_G` : écrire `#Type:10 #Index:2 #PotentiometerIndex:0`. Elles sont à deux centimètres des plafonniers. Laissées sur CABIN, elles les feraient paraître allumés même éteints au toucher.
   - Garder `CABINE_FEU_SOUTE_D` et `CABINE_FEU_SOUTE_G` : elles suivent CABIN et les portes, comme aujourd'hui.
2. **`TBM960_Aile_Droite/config/systems.cfg`** : `PhareAtterrissageDroit` passe à `#Index:2`. Sans cela, PULSE fait clignoter les deux ailes ensemble.

## 5. La lumière des écrans, des voyants et des inscriptions

**Écrans.** La règle vient d'essais dans le jeu, le 24/12 vers 6 h 30, après la demande « augmente la luminosité des PFD, MFD » (`essai_2312/notes.md`) :

- matière à 20 000 cd/m², métal 0,85, rugosité 0,25, couleur noire. Avec 3 500, l'image serait près de six fois trop sombre en plein jour. Avec un métal à 0, la vitre prend un voile gris-olive ;
- `LUM_ECRANS` = capteur de lumière × 0,000075, entre 0,0032 et 1, soit 64 cd/m² la nuit et jusqu'à 20 000 en plein soleil ;
- réglage à la main dans la page Lighting Config, de 5 à 100 % : la puissance 2,2 de ce réglage remplace `LUM_ECRANS`.

**Voyants** : 5 000 cd/m² dans la matière, multipliés par `LUM_VOYANTS`, qui suit le capteur et la molette PANEL. **Inscriptions** : 400 cd/m², multipliés par `LUM_GRAVURES` ; éteintes quand PANEL est à fond à gauche ou que son disjoncteur est tiré.

**La nuit**, par calcul : un voyant donne 77 cd/m² avec PANEL à gauche et 231 au plus avec PANEL à fond ; une inscription, 6 au plus ; un écran en réglage automatique, 64. Le jeu a montré qu'une surface de 500 cd/m² éblouit déjà et qu'il faut viser 150 à 300 : rien ici ne dépasse 231, sauf un écran monté à la main dans la page Lighting Config (jusqu'à 20 000, à la demande de la personne). Le verre d'un plafonnier suit la même règle que les voyants.

Les plaques des volants, des sièges, du plancher et des disjoncteurs restent peintes, sans lumière.

## 6. À regarder dans le jeu, de nuit, batterie branchée

1. PANEL à moitié : les inscriptions se lisent, la planche reçoit une lueur faible, le pupitre est visible.
2. PANEL à fond à gauche : tout s'éteint, sauf les écrans.
3. Un plafonnier : volant et genoux éclairés, l'appuie-tête n'est pas blanc.
4. Molette de secours : la planche s'éclaire ; tourner la tête d'un projecteur déplace la tache.
5. CB LIGHT : le panneau de disjoncteurs seul.
6. Un phare de poste trop fort ou trop faible : changer `Intensity` dans son effet, rien d'autre.
7. Si une lampe n'éclaire pas : fenêtre « User Lights » du mode développeur, puis l'option « Lights » des outils de débogage, qui dessine le cône.

## 7. Les lignes

```
; Lampes du poste, écrites par cockpit_d/comportements/outils/ecrit_eclairage.py : ne pas corriger à la main.
; À mettre dans config/systems.cfg de la pièce du poste. Les nœuds LUM_POSTE_… viennent de lampes.json ; le +Z du nœud est l'axe du faisceau.
; EmMesh reste vide : pour une lampe d'intérieur commandée par les comportements, un maillage cité ici éteint l'émissif du verre (documentation « Implementing lights »).
[LIGHTS]
; Plafonnier pilote : par-dessus l'appuie-tête, le volant et les genoux (Circuit_PLAFONNIER_G, rhéostat 5)
lightdef.0 = Name:POSTE_LISEUSE_G #Type:10 #Index:3 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_LISEUSE #Node:LUM_POSTE_LISEUSE_G #PotentiometerIndex:5 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Lumière renvoyée du plafonnier pilote (Circuit_PLAFONNIER_G, rhéostat 5)
lightdef.1 = Name:POSTE_RENVOI_G #Type:10 #Index:3 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_RENVOI #Node:LUM_POSTE_RENVOI_G #PotentiometerIndex:5 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Projecteur de secours pilote : la planche ; le faisceau suit la tête orientable (Circuit_EMER_LIGHT, rhéostat 7)
lightdef.2 = Name:POSTE_SECOURS_G #Type:12 #Index:1 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_SECOURS #Node:LUM_POSTE_SECOURS_G #PotentiometerIndex:7 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Plafonnier place droite : par-dessus l'appuie-tête, le volant et les genoux (Circuit_PLAFONNIER_D, rhéostat 6)
lightdef.3 = Name:POSTE_LISEUSE_D #Type:10 #Index:4 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_LISEUSE #Node:LUM_POSTE_LISEUSE_D #PotentiometerIndex:6 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Lumière renvoyée du plafonnier place droite (Circuit_PLAFONNIER_D, rhéostat 6)
lightdef.4 = Name:POSTE_RENVOI_D #Type:10 #Index:4 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_RENVOI #Node:LUM_POSTE_RENVOI_D #PotentiometerIndex:6 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Projecteur de secours place droite : la planche ; le faisceau suit la tête orientable (Circuit_EMER_LIGHT, rhéostat 7)
lightdef.5 = Name:POSTE_SECOURS_D #Type:12 #Index:1 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_SECOURS #Node:LUM_POSTE_SECOURS_D #PotentiometerIndex:7 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Lumière renvoyée des projecteurs de secours (Circuit_EMER_LIGHT, rhéostat 7)
lightdef.6 = Name:POSTE_RENVOI_SECOURS #Type:12 #Index:1 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_RENVOI #Node:LUM_POSTE_RENVOI_SECOURS #PotentiometerIndex:7 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Lampe d'accès : le plancher entre les sièges et l'entrée du poste (Circuit_ACCESS, rhéostat aucun)
lightdef.7 = Name:POSTE_ACCES #Type:10 #Index:2 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_ACCES #Node:LUM_POSTE_ACCES #PotentiometerIndex:0 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Réglette CB LIGHT : le panneau de disjoncteurs (Circuit_CB_LIGHT, rhéostat 8)
lightdef.8 = Name:POSTE_DISJONCTEURS #Type:4 #Index:2 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_DISJONCTEURS #Node:LUM_POSTE_DISJONCTEURS #PotentiometerIndex:8 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Tube sous la casquette, à gauche (Circuit_PANEL_LIGHT, rhéostat 3)
lightdef.9 = Name:POSTE_CASQUETTE_G #Type:4 #Index:1 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_CASQUETTE #Node:LUM_POSTE_CASQUETTE_G #PotentiometerIndex:3 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Tube sous la casquette, au centre (Circuit_PANEL_LIGHT, rhéostat 3)
lightdef.10 = Name:POSTE_CASQUETTE_C #Type:4 #Index:1 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_CASQUETTE #Node:LUM_POSTE_CASQUETTE_C #PotentiometerIndex:3 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Tube sous la casquette, à droite (Circuit_PANEL_LIGHT, rhéostat 3)
lightdef.11 = Name:POSTE_CASQUETTE_D #Type:4 #Index:1 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_CASQUETTE #Node:LUM_POSTE_CASQUETTE_D #PotentiometerIndex:3 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Pupitre et manettes (Circuit_PEDESTAL, rhéostat 3)
lightdef.12 = Name:POSTE_PUPITRE #Type:11 #Index:1 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_PUPITRE #Node:LUM_POSTE_PUPITRE #PotentiometerIndex:3 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Lueur de l'écran gauche (sans circuit : lampe d'ambiance, rhéostat 9)
lightdef.13 = Name:POSTE_ECRAN_G #Type:13 #Index:0 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_ECRAN #Node:LUM_POSTE_ECRAN_G #PotentiometerIndex:9 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Lueur de l'écran central (sans circuit : lampe d'ambiance, rhéostat 10)
lightdef.14 = Name:POSTE_ECRAN_C #Type:13 #Index:0 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_ECRAN #Node:LUM_POSTE_ECRAN_C #PotentiometerIndex:10 #EmMesh:"" #EmMeshMaterialName:LIGHTS
; Lueur de l'écran droit (sans circuit : lampe d'ambiance, rhéostat 11)
lightdef.15 = Name:POSTE_ECRAN_D #Type:13 #Index:0 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_POSTE_ECRAN #Node:LUM_POSTE_ECRAN_D #PotentiometerIndex:11 #EmMesh:"" #EmMeshMaterialName:LIGHTS
```

## Règle des effets de lumière (ajoutée par `integration` le 25/12, à la demande du coordinateur)

Vu en jeu avec la copie 4 : aucun de nos effets `.fx` n'éclaire, alors que les circuits, les rhéostats et les effets `LIGHT_ASOBO_…` marchent. À partir de la copie 5, et pour la refonte comme pour la 0.7.0 :

1. **Place** : tous les `.fx` sont dans `common/effects` de l'avion, aucun dans `attachments/…/effects`. Les mêmes fichiers partent aussi dans `effects/` à la racine du paquet, par un groupe `Copy` de la définition : la documentation dit que le jeu regarde toujours ce dossier.
2. **Contenu** : six sections, dans cet ordre : `[Library Effect]`, `[Properties]`, `[Emitter.0]`, `[Particle.0]`, `[ParticleAttributes.0]`, `[LightAttributes.0]`. Texte sans accent. `Blend Mode=2`.
3. **Lien** : `EffectFile` dans `systems.cfg` est le nom du fichier sans `.fx` ; `EmMesh:""` pour une lampe d'intérieur commandée par les comportements.
4. Les fichiers de `effects/` ici gardent leurs trois sections : ce sont nos valeurs. `integration/outils/lampes.py` (`complet` et `effets`) les complète et les range ; `controle.py` échoue si une section manque, si un effet est ailleurs ou si un `EffectFile` ne trouve pas son fichier.

Ce qui n'est pas prouvé : la documentation de MSFS 2024 autorise `attachments/…/effects` et ne décrit que les trois dernières sections. Les trois autres viennent du format public de Microsoft ESP. La vraie cause ne sera connue qu'à l'essai de la copie 5.
