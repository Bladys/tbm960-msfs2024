# Train avant du TBM 960 : cahier des charges commun

But : modéliser en 3D, pièce par pièce, le train avant complet du Daher TBM 960 courant (2024 et suivants, jambe portant un phare à diodes), avec tout son mécanisme :
jambe, phare, compas, amortisseur, demi-fourche, roue, vérin de rentrée, attaches, direction, trappes et leur commande, puits, ventre. Destination : Microsoft Flight Simulator 2024
et une visionneuse 3D où l'utilisateur examine chaque pièce de près. Il compare aux photos et refuse les formes approximatives : **la forme vue sur les photos prime sur l'imagination**.
Le moteur, le capot et l'hélice existent déjà ; le train doit être du même niveau de détail.

Huit modules, un auteur par module : `corps`, `phare`, `bas`, `roue`, `verin`, `direction`, `trappes`, `soute` ; un neuvième auteur (`capot`) adapte le capot et l'entourage moteur existants.
Fiche de chaque module : `fiches/<module>.md`, à côté de ce fichier.

## 1. Dossiers et règles

```
W = C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad       (dans bash : /c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad)
W/train/src/          bibliothèque et outils communs, cotes_train.py (= K), ce contrat, les fiches
W/train/travail/<module>/    ton dossier de travail (essais, rendus, .blend)
W/train/photos, W/train/aopa, W/train/vues, W/bas, W/train/garantie.png      photos de référence (à ouvrir avec l'outil Read)
```
- Tu écris **seulement** `W/train/src/pieces_train_<module>.py`, `W/train/src/dessins_train_<module>.py` (si tu as des étiquettes) et ton dossier `W/train/travail/<module>/`.
- Tu ne modifies aucun fichier commun (`cotes_train.py`, `fonte.py`, `geo.py`, `formes.py`, `finitions.py`, outils). S'il faut changer une cote ou ajouter une finition, dis-le dans ton rapport ; en attendant, prends la finition existante la plus proche.
- Ne touche pas à `H:\TBM 980\`, ni au Blender de l'utilisateur (aucun outil `mcp__blender__*`), ni au navigateur. Aucun téléchargement. Ne lance pas de sous-agent. N'arrête que tes propres processus.
- Les photos servent de référence de forme : ne recopie jamais une photo dans une texture ou une étiquette ; les étiquettes sont redessinées.
- Les commentaires et libellés sont en français. Les libellés (`libelle`) portent les accents et disent ce que fait la pièce, en une courte phrase sans jargon inutile.
- Toute cote ou forme que tu as devinée est marquée `[E]` dans `ref` (voir § 6) et citée dans ton rapport.

## 2. Repères (unités : pouces, degrés)

- **H = (x, y, a)** : repère du nez, commun à tout l'avion. x > 0 = côté GAUCHE de l'avion ; y vers le haut ; a vers le nez (a négatif = derrière l'hélice).
- **T = (X, Y, Z)** : repère de la jambe, train sorti, avion posé. Y le long de l'axe de la jambe vers le haut, Z vers l'avant, X vers la gauche de l'avion, origine sur l'axe de la jambe à hauteur de l'essieu. La jambe penche de 14,6° (haut en arrière).
- `K.T2H` (4×4) passe de T à H ; `K.t(X,Y,Z)` point T→H ; `K.dt(...)` direction T→H ; `K.h(x,y,a)` point H→T.
- Attention aux photos prises de face : la droite de l'image est la GAUCHE de l'avion (x > 0).
- **Tout est modélisé dans l'état statique** : train sorti, avion posé (amortisseur à sa position moyenne), roue droite, trappes OUVERTES. Les mouvements sont appliqués ensuite par `K.etat(sortie, compression, braquage, roue)`.
- Les fonctions de la bibliothèque travaillent en H (les pièces `Piece` sont converties vers Blender par `objet()`). Pour une pièce décrite en T : `piece.T(K.T2H)` ; pour une fonderie : `coule(..., M=K.T2H)`.

## 3. Ce que rend un module

`pieces_train_<module>.py` offre `pieces()` qui rend une liste de dictionnaires :
```python
dict(p=<Piece ou objet Blender>, nom="CORPS_FUT", os_="JAMBE", libelle="Corps de l'atterrisseur, fonderie ...", ref="[P] [C]",
     eclate=(dx, dy, da), atlas="T", densite=1.0, coupe=0, niv=0)          # + ouvert=1 ou creux=1 si le maillage n'est pas fermé, à justifier
```
- `nom` : MAJUSCULES, préfixe du module (`CORPS_`, `PHARE_`, `BAS_`, `ROUE_`, `VERIN_` ou `ATTACHE_`, `DIR_`, `TRAPPE_`, `PUITS_` ou `VENTRE_`), unique.
- `os_` : groupe mobile, un de `K.GROUPES` : FIXE JAMBE TOURNANT COULISSANT COMPAS_HAUT COMPAS_BAS ROUE VERIN_CORPS VERIN_TIGE ARBRE_PORTES PORTE_G PORTE_D BIELLE_PORTE_G BIELLE_PORTE_D LEVIER_GALET_G LEVIER_GALET_D BIELLE_LIAISON BIELLE_DIRECTION LEVIER_RELAIS BIELLE_RESSORT AMORT_CORPS AMORT_TIGE.
- `eclate` : déplacement de la pièce dans la vue éclatée, en pouces dans H (0 à 20) ; les pièces s'écartent dans leur sens de démontage.
- `atlas` : `"T"` (jambe, phare, bas, vérin, direction), `"S"` (attaches de la jambe, trappes et leur commande, puits, ventre), `"R"` (roue). `densite` : 1 par défaut ; 0,5 à 0,8 pour les grandes surfaces cachées ou unies ; 1,2 à 1,5 pour une petite pièce très visible.
- `niv` : dernier niveau de détail où la pièce existe (0 = automatique, 1 = le plus fin seulement : petites vis, freinage, colliers ; 5 = tous).
- Un objet par pièce réelle ou par famille de petites pièces de même groupe (pas un objet par vis). Repère : 8 à 25 objets par module. Une pièce qui bouge avec un autre groupe est un autre objet.
- `DECORS` (facultatif, au niveau du module) : étiquettes et plaques, `dict(nom="plaque_corps", sur="CORPS_FUT", o=(x,y,a) point de la surface en H, n=(...) normale sortante en H, x=(...) sens de lecture en H, l=2.0, h=1.4, forme="rect"|"disque", plat="haut"|"mediane" (plaque rigide ; absent = épouse la surface), libelle="...", ref="[P]")`. L'image est dessinée par `dessins_train_<module>.py` : `dessine(dossier)` écrit `<nom>.png` (300 points par pouce, Pillow, hors de Blender ; polices de C:\Windows\Fonts). La surface doit exister sous toute l'étiquette. Pas de numéro de série inventé : laisse la case vide.

## 4. Bibliothèque (lis les en-têtes et les fonctions utiles avant d'écrire)

- `fonte.py` : **fonderies et forgeages** par champs de distance (OpenVDB) : `boule capsule cylindre pave prisme tourne tore plan boudin`, combinaisons `union(..., r=congé) moins(..., r=arrondi) inter gonfle place miroir`, puis `coule(f, lo, hi, nom, triangles=8000, fin="train_blanc", M=K.T2H, pas=.05, zones=[(champ, finition)])` → objet Blender fermé, avec normales exactes et UV. C'est l'outil des pièces moulées, à congés. Prends `pas=.05` (ou .035 pour une petite pièce) ; la boîte `lo, hi` doit contenir la pièce. Exemple qui marche : `W/train/essai1/corps0.py`.
- `geo.py` : `Piece`, `revolution([(z,R)...], n, fin, fins=, repet=)` autour de Z, `extrusion(contour, z0, z1, trous, fin)`, `boite`, `six_pans`, `douze_pans`, `tige(z0,z1,r,n,fin,ch)`, `tube(z0,z1,ri,re,n,fin,ch)`, `tore`, `ressort`, `cercle`, `courbe`, `rot`, `tra`, `booleen(base, outils, op)`, `nettoie`. Les pièces s'additionnent (`a + b`) et se transforment (`p.T(M)`).
- `formes.py` : `repere(p, z, x)` (4×4 d'origine p, axe Z suivant z), `bloc(contour,z0,z1,c,fin)` (chanfreiné), `rect`, `enveloppe([(x,y,r)...])` (contour qui enveloppe des cercles : biellettes, pattes), `rentre`, `adouci`, `coude`, `souple`, `balaye(P,r,n,fin)`, `tuyau`, `cable`, `annelee`, `manchon`, `ecrou`, `vis12`, `chc`, `bombee`, `aux`, `connecteur`, `raccord`, `collier`, `ligature`, `feuillard`, `rotule`, `goupille`.
- `finitions.py` : noms de finitions (dictionnaire `F`) : pour le train surtout `train_blanc chrome acier_nu acier_phosphate cadmium_jaune or_verin bronze mastic_noir mastic_creme rouge_brique jante_argent pneu pneu_use silicone_orange soute_gris soute_kaki soute_blanc ventre_noir gris_boitier tresse_metal phare_corps phare_optique phare_fond phare_diode phare_glace teflon flexible_noir caoutchouc_noir visserie inox alu_brut anodise_gris rouge_vif jaune_vif manchon_rouge peinture_blanche`. La finition donne la matière ; l'usure et la crasse sont ajoutées plus tard, à la cuisson des textures. Donne toujours `fin=` : les finitions par défaut de `geo.py` (`acier`, `cadmium`, `caoutchouc`, `ressort`) n'existent pas ici et la construction les refuse.
- `peau_ventre.py` : `y_peau(x,a)`, `normale_peau(x,a)`, `point_peau(x,a,d)` : peau extérieure du ventre, à suivre pour les trappes et le ventre.
- `cotes_train.py` (= `K`) : **toutes les cotes et la cinématique**. Lis-le en entier. N'écris jamais en dur une cote qui y figure.

Exigences de maillage : coques fermées, normales vers l'extérieur, pas de faces nulles, pas de faces confondues entre deux pièces (écart ≥ 0,01 in ou recouvrement ≥ 0,02 in). Chanfrein ou arrondi sur toute arête visible (0,02 à 0,06 in).
Segments : 40 à 48 pour un cylindre de plus de 2 in de diamètre, 28 à 32 de 1 à 2 in, 16 à 20 de 0,4 à 1 in, 10 à 12 en dessous. Le budget de triangles de ta fiche est un maximum : mets-le là où l'œil regarde.
Le détail attendu est celui de la vraie pièce : congés de fonderie, nervures, évidements, bagues, rondelles, écrous freinés, goupilles, graisseurs, mastic, repères de peinture, colliers. Pas de décor inventé.

## 5. Commandes

```bash
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=<module>; PY="$SP/venv/Scripts/python.exe"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
"$PY" -X utf8 "$W/train/src/dessiner_train.py" "$W/train/travail/$M"                                                       # étiquettes, avant la construction
timeout 580 "$B52" $O --python "$W/train/src/construire_train.py" -- "$W/train/travail/$M" brut modules=$M nom=$M.blend < /dev/null     # construit ton module
"$B52" $O --python "$W/train/src/controle_train.py" -- "$W/train/travail/$M/$M.blend" $M < /dev/null                       # défauts de maillage et budget
"$B52" $O --python "$W/train/src/voir_train.py" -- "$W/train/travail/$M/$M.blend" "$W/train/travail/$M/vues" vues=AVG,D photos=gar_haut,28kemb < /dev/null        # vues types, et caméras calées sur les photos
"$B52" $O --python "$W/train/src/voir_train.py" -- "$W/train/travail/$M/$M.blend" "$W/train/travail/$M/vues" T=1 centre=0,21.9,2.5 dir=.5,.1,1 large=8 nom=detail1 < /dev/null    # vue libre, ici dans T
cd "$SP/train"; "$PY" superpose.py travail/$M/vues 28kemb travail/$M/vues/s_28kemb.jpg trois        # planche : photo | photo + contours du modèle | rendu ; autres modes : melange, contour ; cadre facultatif x0,y0,x1,y1
"$B52" $O --python "$W/train/src/collisions_train.py" -- "<fichier.blend>" module=$M min=.04 etats=tout < /dev/null        # avec des modules voisins dans le même fichier (modules=$M,corps)
```
- Autres options de `voir_train.py` : `etat=sortie,compression|air,braquage,roue` (ex. `etat=0,air,0,0` = rentré), `seul=NOM,...`, `cache=NOM,...` (début de nom, groupe ou module), `gris=1` (juger la forme sans la matière), `taille=1100`, `ech=40`.
- Caméras calées (`photos=`) : photo officielle de trois quarts avant gauche `gar_tout gar_jambe gar_haut gar_bas` ; TBM 960 de 2024 vu de face, un peu par-dessous `3l95vt` (haut large) `28kemb` (haut) `7b222a` (milieu) `6prd11` `q49cpv` (compas) `ia07gt` (roue) ; côté droit (N961PG) `lksn93` (jambe) `hx0frf` (large) ; côté gauche (F-HAHF, modèle sans phare) `ydy4d3` `wg3kyn`. `voir_train.py` applique la compression et le braquage de chaque photo.
- **Les calages ont une incertitude** : environ 0,1 in sur la vue de face, 0,3 in sur la photo officielle (basse définition ; côté droit de l'avion peut-être 0,3 à 0,5 in trop à droite). N961PG ne vaut que pour la jambe, pas pour les pièces fixes de l'avion.
- Deux rendus au plus tournent à la fois sur la carte graphique, tous auteurs confondus : `voir_train.py` attend son tour. Regroupe plusieurs vues dans une même commande et limite-toi à ce qui t'apprend quelque chose.
- Le dossier courant de la session doit rester `H:\TBM 980\TBM 960` : termine une commande qui fait `cd` par `cd "/h/TBM 980/TBM 960"`.
- Blender n'a ni scipy ni Pillow. Dans du code Python, écris les chemins `C:/...`, jamais `/c/...` ni `/tmp`.

## 6. Provenance (champ `ref`, et commentaires)

`[O]` document officiel (manuel du TBM 960, manuels de l'atterrisseur, de la roue, du pneu, du vérin) · `[P]` mesuré ou vu sur photo d'un TBM 960 · `[V]` vu sur vidéo (TBM 900 : intérieur du puits ; TBM 850 : relevage sur vérins) · `[C]` pièce réelle de TBM 700 photographiée (même famille d'atterrisseur) · `[D]` dessin officiel · `[E]` estimé, à dire honnêtement.

## 7. Limites entre modules (repère T sauf indication)

| Zone | Qui fait quoi |
|---|---|
| Axe chromé avant (`K.AXE_CHROME`) | `corps` : axe Ø 0,98 de X 1,62 à −4,42 en (Y 21,95 ; Z 2,55), oreilles `K.OREILLE_D/G`, rondelle crème X −3,29…−3,10, rondelle acier X −4,42…−4,31, écrou borgne doré X −4,85…−4,42. `verin` : œil doré de la tige X −4,31…−3,29, Ø 2,56 (`K.OEIL_TIGE`) |
| Haut de la jambe | `corps` : fonderie jusqu'à Y 29,15, alésage r 1,36 débouchant ; petite bride triangulaire avant gauche, face supérieure à Y 29,15, centrée en (X 2,15 ; Z 1,95), rayon 0,9 environ, trois trous. `direction` : tout ce qui est au-dessus (bague de tête Y 29,17–29,97, came Y 29,97–30,22, amortisseur de shimmy et son axe vissé sur la bride). `bas` : tube tournant r 1,33 jusqu'à Y 29,70, dans la bague |
| Tourillons | `corps` : bras jusqu'à |X| 5,95, axes de tourillon creux r 0,52 de |X| 5,3 à 7,4 et leur boulon d'arrêt arrière. `verin` : anneaux à rotule des attaches, |X| 6,50–7,30, alésage 0,53 (`K.PALIER`) |
| Bas de la jupe | `corps` : jupe jusqu'à Y 14,20, alésage r 1,98 jusqu'à Y 16,6, joint noir et bague bronze dedans, butées fixes (faces rouges) à l'avant. `bas` : collier tournant Y 12,30–14,05, r ≤ 1,47 (bride ≤ 1,95), index central qui remonte devant la jupe |
| Butées de braquage | `corps` : deux blocs d'acier, faces avant rouges à Z 2,85, |X| 1,67 à 2,08, Y 14,45 à 15,20 ; flancs intérieurs taillés suivant la droite X = 0,469 r + 0,278 ; Z = 0,883 r − 0,148 (r = distance à l'axe), écartée de 0,02, pour un contact à 28°. `bas` : index X ±0,315, Z 2,36 à 2,95, Y 13,95 à 15,25 |
| Phare | `corps` : nervure verticale `K.NERVURE_PHARE` avec deux trous transversaux. `phare` : support, ses deux boulons, collier, phare, fils |
| Boulons des compas | pivot haut = TOURNANT ; genou = COMPAS_HAUT ; pivot bas = COULISSANT ; tous dans `bas`, ainsi que la tresse de masse (coupée au genou) |
| Roue | tout ce qui tourne = `roue` (autour de l'axe X passant par `K.AXE`). Ne tournent pas et sont dans `bas` : essieu r 0,625 de X −2,45 à 4,95, entretoise dorée côté fourche X 2,24–2,75, écrou et capuchon côté droit X −2,45…−1,90 (r 0,59) |
| Vérin | `verin` : corps, tige, œil, tuyaux, flexibles, support arrière fixé à la paroi droite du puits (x = −7,40 en H) |
| Attaches (deux trépieds de tubes) | `verin` : anneaux, trois pattes par côté, douille des arbres de direction, tôle de recentrage, chapes boulonnées sur la cloison et sur le bâti moteur, platine grise du palier de l'arbre des trappes au droit de `K.ARBRE` (rotule Ø 0,95, alésage 0,30). `trappes` : l'arbre et ses embouts r 0,29 qui entrent dans ces rotules à x = −4,35 et x = +4,60 (platine côté patte, |x| 4,25 à 4,75) |
| Direction | `direction` : arbres, leviers, galets, bielles, levier-relais et son support sur la cloison, tube à ressort jusqu'à a = −98 (caché derrière la paroi). `soute` : passe-cloison noir en H (−4,40 ; −23,00 ; paroi arrière), trou r 0,95 |
| Bord de l'ouverture | `capot` (a > −77,35) et `soute` (a < −77,35, pièce VENTRE_ARRIERE) : la peau s'arrête à |x| = `K.paroi_puits(a)`, bord replié de 0,28 in vers l'intérieur. `trappes` : poutre-cornière fixe au-dessus de ce bord (|x| = charnière + 0,10 à 0,22 ; de peau + 0,32 à peau + 1,18), charnières, joint, vis. `soute` : tout le reste du puits |
| Cloison pare-feu | `capot` : découpe `K.DECOUPE_CLOISON`. `soute` : cadre blanc autour, derrière (a −75,2…−75,8), caisson derrière. `verin` : chapes devant (a = −74,1) |
| Mécanisme des trappes | `trappes` : arbre, bras de came, leviers doubles, bielles, chapes et ferrures des trappes |

Place disponible train rentré, trappes fermées (au-dessus de la face extérieure de la trappe) : collier du phare 0,59 in en x 0,3…3,5, a −56,8…−60 ; pneu 1,20 in en a −78…−87 ; genou des compas 1,93 in en a −70,6 ; oreilles 1,65 in en a −57 ; ailleurs plus de 2,9 in.
La bielle de porte droite passe à 0,06 in du tube intermédiaire du vérin (r 1,106) en a −69,2 : rien ne doit dépasser du vérin de ce côté (côté intérieur et dessous) entre a −66 et −72.
Au relevage, tout ce qui est à une distance de l'axe des tourillons comprise entre 2,2 et 2,95 in passe sous la bielle de liaison de la direction (T : Y 25,55 ; Z 3,75 ; r 0,32) : devant la tête, reste sous Z = 1,75 + 0,21 × (Y − 27,3) pour Y > 29,3.

## 8. Méthode de travail et rapport

1. Lis ce contrat, ta fiche, `cotes_train.py`, les en-têtes de la bibliothèque. Ouvre **toutes** les photos citées dans ta fiche ; note ce que tu vois avant de modéliser.
2. Écris une première version complète, construis, contrôle, puis compare aux photos par les caméras calées et par des vues libres prises sous le même angle que chaque photo. Corrige. Fais au moins trois tours « comparer, corriger » sur les pièces les plus visibles ; arrête quand les contours tombent sur ceux de la photo à l'incertitude près et que chaque détail listé est présent ou expliqué.
3. Vérifie les passages : construis ton module avec les voisins dont le fichier existe déjà et se construit (`modules=<module>,corps,...`), lance `collisions_train.py`. Les contacts voulus (galet contre came, axe dans son alésage) restent sous 0,04 in.
4. Termine par un rapport court et factuel : ce qui est fait, ce qui diffère du contrat, ce qui est estimé, ce qui reste faux ou douteux, ce que les voisins ou les cotes communes devraient changer. Ne déclare « conforme » que ce que `controle_train.py` a vraiment accepté.
