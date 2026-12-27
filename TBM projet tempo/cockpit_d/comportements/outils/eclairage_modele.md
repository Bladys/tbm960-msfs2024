# Éclairage du poste

Écrit par `outils/ecrit_eclairage.py` : ne pas corriger ce fichier, mais `outils/eclairage_modele.md` ou le programme, puis relancer.

Rien de tout cela n'a encore été vu dans le jeu. Les forces sont estimées ou calculées, jamais mesurées.

## 1. Les fichiers

| Fichier | Contenu | Où il va |
|---|---|---|
| `lampes.json` | {NOMBRE} nœuds sans maille : nom, parent, position et quaternion absolus au repos, en mètres dans le repère du modèle | dans le modèle du poste (`socle/jeu.py`), niveau 0 et suivants |
| `eclairage.cfg` | {NOMBRE} lignes `lightdef` | `config/systems.cfg` de la pièce du poste |
| `effects/*.fx` | {EFFETS} effets | dossier `effects` de la même pièce |

La méthode est celle des feux extérieurs, déjà vus dans le jeu : une lampe est attachée à un nœud vide, et le +Z de ce nœud est l'axe du faisceau. `LocalPosition` et `LocalRotation` restent à zéro.

## 2. Les lampes

| Nœud | Ce qu'elle éclaire | Commande | Circuit | Barre, disjoncteur | Rhéostat | Force, faisceau |
|---|---|---|---|---|---|---|
{LAMPES}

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
{LIGNES}
```

## Règle des effets de lumière (ajoutée par `integration` le 25/12, à la demande du coordinateur)

Vu en jeu avec la copie 4 : aucun de nos effets `.fx` n'éclaire, alors que les circuits, les rhéostats et les effets `LIGHT_ASOBO_…` marchent. À partir de la copie 5, et pour la refonte comme pour la 0.7.0 :

1. **Place** : tous les `.fx` sont dans `common/effects` de l'avion, aucun dans `attachments/…/effects`. Les mêmes fichiers partent aussi dans `effects/` à la racine du paquet, par un groupe `Copy` de la définition : la documentation dit que le jeu regarde toujours ce dossier.
2. **Contenu** : six sections, dans cet ordre : `[Library Effect]`, `[Properties]`, `[Emitter.0]`, `[Particle.0]`, `[ParticleAttributes.0]`, `[LightAttributes.0]`. Texte sans accent. `Blend Mode=2`.
3. **Lien** : `EffectFile` dans `systems.cfg` est le nom du fichier sans `.fx` ; `EmMesh:""` pour une lampe d'intérieur commandée par les comportements.
4. Les fichiers de `effects/` ici gardent leurs trois sections : ce sont nos valeurs. `integration/outils/lampes.py` (`complet` et `effets`) les complète et les range ; `controle.py` échoue si une section manque, si un effet est ailleurs ou si un `EffectFile` ne trouve pas son fichier.

Ce qui n'est pas prouvé : la documentation de MSFS 2024 autorise `attachments/…/effects` et ne décrit que les trois dernières sections. Les trois autres viennent du format public de Microsoft ESP. La vraie cause ne sera connue qu'à l'essai de la copie 5.
