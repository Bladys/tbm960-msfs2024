# Fuselage du TBM 960 (sans les ailes) : cahier des charges commun

But : modéliser en 3D, pièce par pièce, le fuselage complet du Daher TBM 960 (peau, vitrages, portes avec leurs escaliers, coffre avant, trappe de prise de parc, cabine, antennes, empennage, raccords d'aile), avec **tous les ouvrants animés**.
Destination : Microsoft Flight Simulator 2024, et une visionneuse 3D où l'utilisateur examine chaque pièce de près. Sa demande, mot pour mot : « Dans le fuselage faudra tout détailler, vis, antennes etc... Coffre, trappe GPU, porte (avec leur escalier respectif) et leur animation à eux tous ».
Il compare aux photos et a déjà fait refaire une pièce dont la forme était approximative : **la forme vue sur les photos prime sur l'imagination**. Le nez (hélice, moteur, capot) et le train avant existent déjà ; le fuselage doit être du même niveau de détail.

Dix modules. `peau` (la tôle extérieure et ses trous) est déjà faite par l'intégrateur. Un auteur pour chacun des neuf autres : `vitrage`, `porte_cabine`, `escalier`, `porte_pilote`, `coffre`, `cabine`, `equipements`, `empennage`, `karman`. Fiche de chaque module : `fiches/<module>.md`.

## 1. Dossiers et règles

```
W = C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad       (dans bash : /c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad)
W/fuselage/src/                      bibliothèque et outils communs, cotes_fuselage.py (= F), ce contrat, les fiches
W/fuselage/travail/<module>/         ton dossier de travail (essais, rendus, .blend)
W/fuselage/faits_<sujet>.txt         rapports de recherche, faits numérotés avec leurs sources (portes, trappes, antennes, empennage, structure, photos, videos, manuel, simulateur)
W/fuselage/recherche/<sujet>/        photos, dessins et recadrages de référence (à ouvrir avec l'outil Read)
W/fuselage/vues_fus/*.jpg            photos calées : on peut y superposer le modèle (section 5)
W/refs/pim_txt.txt                   texte du manuel du TBM 960 (lignes « ===== pdf page N ===== ») ; W/refs/pim960/pim960.pdf : le manuel lui-même
```
- Tu écris **seulement** `pieces_fus_<module>.py`, et si besoin `mouv_fus_<module>.py`, `trous_fus_<module>.py`, `dessins_fus_<module>.py` dans `W/fuselage/src/`, plus ton dossier `W/fuselage/travail/<module>/`.
- Tu ne modifies aucun fichier commun. S'il faut changer une cote ou ajouter une finition, dis-le dans ton rapport ; en attendant, prends la finition existante la plus proche.
- Ne touche pas à `H:\TBM 980\`, ni à `W/train/`, ni au Blender de l'utilisateur (aucun outil `mcp__blender__*`), ni au navigateur. Aucun téléchargement. Ne lance pas de sous-agent. N'arrête que tes propres processus. Le disque C: est presque plein : pas de fichiers inutiles, un seul .blend par essai (écrase le précédent).
- Les photos servent de référence de forme : ne recopie jamais une photo dans une texture ou une étiquette ; les étiquettes sont redessinées.
- Commentaires et libellés en français. Les libellés (`libelle`) portent les accents et disent ce que fait la pièce, en une courte phrase sans jargon inutile.
- Toute cote ou forme devinée est marquée `[E]` dans `ref` (section 6) et citée dans ton rapport.

## 2. Repère, unités, état du fichier

- **H = (x, y, a)**, en pouces : x > 0 = côté GAUCHE de l'avion ; y vers le haut ; a vers le nez (a négatif = derrière l'hélice). Repère direct. Bras officiel en mètres = (43,25 − a) × 0,0254. Sur une photo prise de face, la droite de l'image est la gauche de l'avion.
- Repères utiles : joint capot / fuselage a = −73,15 ; base du pare-brise −95 ; porte pilote −114 à −146 ; porte de cabine −196 à −241 ; fin de la peau −363,6 ; saumon de dérive y 104 ; toit y ≈ 36 ; ventre y ≈ −28 ; plancher y −13,8 ; sol y ≈ −53 ; demi-largeur 26,1.
- **Tout est modélisé dans l'état FERMÉ** : portes et trappes fermées, escaliers et marchepied relevés et rangés à l'intérieur, vérins rentrés, poignées rangées, gouvernes au neutre. Une pièce plus facile à décrire ouverte se modélise ouverte puis se ramène : `piece.T(F.ferme("ESCALIER", cabine=1))`.
- Les rapports de recherche emploient d'autres repères : convertis avec `F.de_portes(bras, gauche, Z)`, `F.de_antennes(bras, profondeur)`, `F.de_empennage(bras, hauteur)`, `F.de_videos(bras, hauteur)` ; mode d'emploi dans `W/fuselage/notes_conversion.txt`. Les coordonnées H écrites dans ta fiche (relevées sur photos calées) priment sur les rapports ; ces conversions valent à 1 ou 2 cm près : recale sur un point commun (bord de porte, hublot).

## 3. Ce que rend un module

`pieces_fus_<module>.py` offre `pieces()`, qui rend une liste de dictionnaires :
```python
dict(p=<Piece ou objet Blender>, nom="PC_POIGNEE_EXT", os_="PORTE_CABINE", libelle="Poignée extérieure de la porte de cabine ...", ref="[M] [R]",
     eclate=(dx, dy, da), atlas="D", densite=1.0, niv=0)          # + ouvert=1 ou creux=1 si le maillage n'est pas fermé, à justifier
```
- `nom` : MAJUSCULES, unique, préfixe du module : `VITRE_` `ISSUE_` (vitrage), `PC_` (porte de cabine), `ESC_` `RAMPE_` `MP_` (escalier, main courante, marchepied), `PP_` (porte pilote), `SOUTE_` `GPU_` `CARB_` (coffre), `CABINE_` (cabine), `EQ_` (équipements), `QUEUE_` (empennage), `KARMAN_` (karman).
- `os_` : groupe mobile. Communs : `FUSELAGE PORTE_CABINE ESCALIER RAMPE PORTE_PILOTE PORTE_SOUTE`. Tes autres groupes (poignées, vérins, marches, trappes, gouvernes) sont déclarés dans `mouv_fus_<module>.py` (section 4).
- `eclate` : déplacement dans la vue éclatée, pouces dans H (0 à 30), dans le sens du démontage.
- `atlas` : `"A"` peau et pièces extérieures de l'avant (a > −170), `"B"` peau et pièces extérieures du milieu et de l'arrière, `"Q"` empennage et équipements, `"D"` ouvrants (portes, escaliers, coffre), `"C"` cabine, `"V"` vitrages transparents (sans texture : finitions `vitre`, `vitre_cabine`, `verre_feu`), `"L"` pièces lumineuses (`diode_blanche`, `eclairage`). Un objet ne mélange pas V ou L avec d'autres finitions.
- `densite` : 1 par défaut ; 0,4 à 0,7 pour les grandes surfaces cachées ou unies ; 1,2 à 1,5 pour une petite pièce très visible.
- `niv` : dernier niveau de détail où la pièce existe (0 = automatique, 1 = le plus fin seulement : vis, petite visserie ; 5 = tous).
- Un objet par pièce réelle ou par famille de petites pièces du même groupe (pas un objet par vis). Une pièce qui bouge avec un autre groupe est un autre objet. Repère : 12 à 40 objets par module.
Listes facultatives au niveau du module :
- `DECORS` : étiquettes et plaques, `dict(nom="plaque_gpu", sur="PEAU_AV_G", o=(x,y,a) point de la surface, n=(...) normale sortante, x=(...) sens de lecture, l=2.0, h=1.4, forme="rect"|"disque", plat="haut"|"mediane" (plaque rigide ; absent = épouse la surface), libelle="...", ref="[O]")`. L'image est dessinée par `dessins_fus_<module>.py` : `dessine(dossier)` écrit `<nom>.png` (300 points par pouce, Pillow, hors de Blender ; polices de C:\Windows\Fonts ; fond transparent permis pour des lettres seules : les étiquettes ont leur propre planche de texture, avec transparence). La surface doit exister sous toute l'étiquette. Pas de numéro de série inventé. Les textes des placards sont dans `faits_manuel.txt` et le manuel, pages pdf 82 à 92.
- `LIGNES` : ce qui sera PEINT dans la texture au lieu d'être modélisé (joints de tôle, rangées de rivets) : `dict(genre="joint", largeur=.05, P=[(x,y,a), ...])`, `dict(genre="rivets", pas=1.0, d=.16, P=[...])` (rivets à tête fraisée, affleurants), points tous les 2 in au plus, sur la surface.
- `FEUX` : sources de lumière, `dict(nom="FEU_QUEUE", genre="nav|strobe|givre|cabine|coffre|acces", p=(x,y,a), dir=(dx,dy,da), piece="QUEUE_FEU_VERRE")`.

## 4. Mouvements

`mouv_fus_<module>.py` (numpy seul, pas de Blender) :
```python
import numpy as np, cotes_fuselage as F
GROUPES = {"PC_POIGNEE": dict(anim="cabine", parent="PORTE_CABINE", origine=(x, y, a))}        # origine : un point de l'axe, état fermé
def pose(M, e):                       # M : matrices déjà calculées (dont F.etat) ; e : {"cabine": 0..1, "pilote": 0..1, "soute":, "gpu":, "issue":, "oxygene":, "direction": deg, ...}
    c = F.chrono("cabine", e["cabine"])
    return {"PC_POIGNEE": M["PORTE_CABINE"] @ F.matrice(A, B, 90 * c["poignee"])}
```
- Matrices 4×4 absolues dans H, appliquées à l'état fermé : **identité quand tout est fermé** (`python mouvement_fus.py` le vérifie). `F.matrice(A, B, deg)`, `F.applique(M, P)`, `F.vise(A0, B0, A1, B1)` (vérin, biellette : corps et tige sont deux groupes), `F.etire(A0, B0, A1, B1)` (câble souple qui s'allonge).
- Chronologie : `F.ETAPES` et `F.chrono(ouvrant, t)`. t = 0 fermé, t = 1 grand ouvert. L'ordre est celui du manuel : poignée, puis porte, puis escalier et main courante ; poignée, porte pilote, marchepied basculé, marchepied déplié ; loquets puis porte du coffre ; loquet puis trappe de parc.
- Gouvernes : `direction` (degrés, + = à droite), `profondeur` (+ = à cabrer), `tab_dir`, `tab_prof` (+ = bord de fuite du même sens que la gouverne) ; bornes `F.GOUVERNES`.
- Aucune pièce ne doit en traverser une autre pendant le mouvement, sauf contact voulu (< 0,04 in).

## 5. Commandes

```bash
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=<module>; PY="$SP/venv/Scripts/python.exe"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
"$PY" -X utf8 "$W/fuselage/src/mouvement_fus.py"                                                                              # les groupes sont-ils à l'identité quand tout est fermé ?
"$PY" -X utf8 "$W/fuselage/src/dessiner_fus.py" "$W/fuselage/travail/$M" $M                                                    # étiquettes, avant la construction
timeout 580 "$B52" $O --python "$W/fuselage/src/construire_fus.py" -- "$W/fuselage/travail/$M" brut modules=$M nom=$M.blend < /dev/null       # ton module ; avec la peau : modules=peau,$M (la peau prend 30 s)
"$B52" $O --python "$W/fuselage/src/controle_fus.py" -- "$W/fuselage/travail/$M/$M.blend" $M < /dev/null                       # défauts de maillage et budget
"$B52" $O --python "$W/fuselage/src/voir_fus.py" -- "$W/fuselage/travail/$M/$M.blend" "$W/fuselage/travail/$M/vues" vues=G,CABINE photos=hf_cabine,ho_escalier < /dev/null       # vues types, et caméras calées sur les photos
"$B52" $O --python "$W/fuselage/src/voir_fus.py" -- "$W/fuselage/travail/$M/$M.blend" "$W/fuselage/travail/$M/vues" centre=26,4,-211 dir=1,.1,.1 large=14 nom=poignee etat=cabine:.05 < /dev/null       # vue libre, état quelconque
cd "$SP/fuselage"; "$PY" superpose_fus.py travail/$M/vues hf_cabine travail/$M/vues/s_hf_cabine.jpg contour        # contours du modèle sur la photo ; autres modes : trois (planche), melange ; cadre facultatif x0,y0,x1,y1
"$B52" $O --python "$W/fuselage/src/collisions_fus.py" -- "<fichier.blend>" module=$M min=.04 etats=cabine < /dev/null        # avec des modules voisins dans le même fichier (modules=$M,peau,...) ; etats=cabine+pilote+soute+gpu+issue+oxygene+gouvernes
```
- Options de `voir_fus.py` : `vues=G,D,AVG,AVD,ARG,ARD,DESSUS,DESSOUS,AV,AR,CABINE,PILOTE,SOUTE,QUEUE`, `etat=cabine:1,pilote:.5,direction:20`, `seul=NOM,...`, `cache=NOM,...` (début de nom, groupe ou module), `gris=1` (juger la forme sans la matière), `taille=1100`, `ech=40`.
- Photos calées (`photos=`) : F-HAHF côté gauche, tout fermé `hf_av hf_pilote hf_hublots hf_cabine hf_arriere hf_queue` ; N330KT trois quarts avant gauche `kt_av kt_pilote kt_hublots kt_cabine kt_karman kt_queue` ; N961PG côté droit `pg_av pg_vitre pg_hublots pg_karman pg_arriere pg_queue` ; OE-EMH toit vu de haut `oe_toit` ; fuselage nu en usine, sans portes `us_avant us_arriere` ; F-HAHF portes ouvertes `ho_pilote ho_cabine ho_escalier ho_soute` ; N960DH portes ouvertes, escalier et marchepied dépliés `dh_pilote dh_cabine dh_escalier dh_queue` (panneaux et cordons blancs pendus aux portes = accessoires de salon, à ignorer). Précision : environ 0,2 à 0,4 in sur la peau.
- Deux rendus au plus tournent à la fois sur la carte graphique, tous auteurs confondus (d'autres auteurs finissent le train avant) : `voir_fus.py` attend son tour. Regroupe plusieurs vues dans une même commande et limite-toi à ce qui t'apprend quelque chose. De même, cinq programmes Blender du fuselage au plus tournent ensemble, et seulement s'il reste assez de mémoire (la machine sert aussi à son propriétaire) : les outils communs attendent leur tour et l'écrivent (« file d'attente »). Pendant qu'une construction tourne, relis tes photos ou ton code au lieu d'en lancer une autre ; si tu écris un petit programme Blender à toi, commence-le par `import file_attente`.
- Une commande de plus de 10 minutes est coupée : passe `timeout: 600000` à l'outil, ou lance en arrière-plan. Termine une commande qui fait `cd` par `cd "/h/TBM 980/TBM 960"`.
- Blender n'a ni scipy ni Pillow. Dans du code Python, écris les chemins `C:/...`, jamais `/c/...` ni `/tmp`.

## 6. Bibliothèque et exigences

Lis les en-têtes et les fonctions utiles avant d'écrire :
- `cotes_fuselage.py` (= `F`) : contours des ouvertures, charnières, vérins, chronologie, limites communes. **Lis-le en entier.** N'écris jamais en dur une cote qui y figure.
- `surface_fuselage.py` (= `S`) : la surface extérieure exacte. `S.flanc(y, a, cote, d)`, `S.toit(x, a, d)`, `S.ventre(x, a, d)`, `S.point(th, a, d)`, `S.normale(th, a)`, `S.theta_y`, `S.theta_x` ; d > 0 vers l'extérieur ; θ = 0 au toit, 90° à gauche, 180° au ventre. **Chaque appel coûte environ 0,3 s quel que soit le nombre de points : passe des tableaux, jamais une boucle point par point.**
- `tolerie.py` (= `T`) : tôles et panneaux qui épousent la peau. `T.Carte(theta0)` (développement plat (u, a) vu de dehors), `T.tole(nom, carte, contour, trous=(), d0=-.05, d1=0, maille=(1.4,3.6), biseau=.02, fin=..., fin_dos=..., fin_chant=...)` → objet Blender fermé ; `T.moulure(carte, contour, profil[(e,d)...], fin, ferme, boucle, ...)` (joint, cadre, collerette le long d'un contour ; e = écart au contour, d = hauteur sur la peau) → Piece ; `T.reperes(carte, P, d)`, `T.vis_fraisee(d, fin, empreinte)` (dessous ouvert exprès : déclare la pièce avec `ouvert=1`), `T.seme(piece, reperes)`, `T.decale`, `T.arrondi`, `T.au_long`, `T.le_long(C, pas, e, ...)` (points réguliers le long d'un contour : vis). Exemple complet : `pieces_fus_peau.py`.
- `fonte.py` : pièces moulées ou embouties à congés, par champs de distance : `boule capsule cylindre pave prisme tourne tore plan boudin`, `union(..., r=congé) moins(..., r=arrondi) inter gonfle place miroir`, puis `coule(f, lo, hi, nom, triangles=8000, fin="...", M=np.eye(4), pas=.05, zones=[(champ, finition)])`. Pour poignées, ferrures, crochets, sièges, coques d'antenne.
- `geo.py` : `Piece`, `revolution`, `extrusion`, `boite`, `six_pans`, `tige`, `tube`, `tore`, `ressort`, `cercle`, `courbe`, `rot`, `tra`, `booleen`, `nettoie`. `formes.py` : `repere(p, z, x)`, `bloc`, `rect`, `enveloppe`, `balaye`, `tuyau`, `cable`, `ecrou`, `vis12`, `chc`, `bombee`, `rotule`, `goupille`, `connecteur`, `collier`…
- `finitions.py` : noms permis (dictionnaire `F`). Extérieur : `fuselage_ext` (**toute surface extérieure peinte**, quelle que soit sa couleur réelle : la décoration est appliquée ensuite d'après la position), `ventre_ext`, `vis_peinte`, `joint_noir`, `joint_caoutchouc`, `joint_blanc`, `antenne_blanche`, `antenne_noire`, `degivreur`, `alu_poli_ext`, `alu_brosse`, `plaque_alu`, `autocollant_blanc`, `composite_blanc`, `primaire_vert`. Intérieur : `garniture_claire`, `garniture_grise`, `garniture_noire`, `cadre_porte_gris`, `cuir_noir`, `cuir_clair`, `couture_claire`, `moquette`, `antiderapant`, `plastique_noir`, `plastique_blanc`, `ecran`, `rouge_peint`, `bois_vernis`. Mécanique : `inox`, `acier_nu`, `acier_phosphate`, `chrome`, `cadmium_jaune`, `alu_brut`, `anodise_gris`, `bronze`, `visserie`, `peinture_noire`, `peinture_blanche`, `rouge_vif`, `jaune_vif`, `teflon`… Donne toujours `fin=` ; les finitions par défaut de `geo.py` n'existent pas ici.

Exigences : coques fermées, normales vers l'extérieur, pas de faces nulles, pas de faces confondues entre deux pièces (écart ≥ 0,01 in ou recouvrement ≥ 0,02 in). Chanfrein ou arrondi sur toute arête visible (0,02 à 0,08 in). Segments : 40 à 48 au-delà de 2 in de diamètre, 24 à 32 de 1 à 2 in, 16 à 20 de 0,4 à 1 in, 10 à 12 en dessous.
**Vis : de vraies vis** (géométrie, empreinte cruciforme, `niv=1`), au nombre, au pas et à la place vus sur les photos. Rivets et joints entre tôles : `LIGNES`. Le détail attendu est celui de la vraie pièce, pas un décor inventé. Le budget de triangles de ta fiche est un maximum : mets-le là où l'œil regarde.
Provenance (`ref`) : `[O]` document officiel · `[M]` relevé sur photo calée (ta fiche, cotes_fuselage) · `[R]` rapport de recherche · `[P]` vu sur photo d'un 960 · `[V]` vidéo · `[E]` estimé, à dire honnêtement.

## 7. Limites entre modules

**Peau.** Les tôles ont 0,05 in (d de −0,05 à 0). Trous de la peau : `F.trou(nom)` ; bord du panneau ou de la porte : `F.panneau(nom)` (fente visible de 0,07 in). La peau n'a ni encadrement ni épaisseur de structure : **l'auteur de l'ouvrant fait aussi son encadrement fixe** (groupe FUSELAGE) derrière le trou : feuillure sur laquelle s'appuie le joint, montants, ferrures, puis collerette.
**Garniture de cabine** (`cabine`) : face vue à d = −`F.GARNI` (−2,6) au-dessus de la tablette ; tablette dessus y 11,6 et bord à |x| 19,7 ; garniture basse à |x| 18,9 ; plafond y 34,3 au milieu. Elle s'arrête à `F.contour(nom, +F.BORD_GARNI)` autour de chaque ouverture. L'auteur de l'ouverture recouvre ce bord par une collerette `F.COLLERETTE` : face contre la garniture d = −2,61, face vue d = −2,75, débord 1,15 in au-delà du contour. Ainsi aucun vide n'est visible, du dehors ni du dedans.

| Zone | Qui fait quoi |
|---|---|
| Vitres | `vitrage` fait TOUTES les glaces, leurs joints, leurs cadres vissés, leurs embrasures et encadrements intérieurs : pare-brise, vitre droite, hublots F1 F2 R1 R3 R4 (groupe FUSELAGE), `vitre_pilote` (groupe PORTE_PILOTE), F3 (groupe PORTE_CABINE), R2 (groupe ISSUE). Les portes ne font que le trou `F.trou(nom)` dans leur tôle et `F.contour(nom, +0,8)` dans leur garniture (à d = −2,6 au droit de la vitre) ; `F.dans(carte, nom, d)` donne ce contour dans la carte de la porte |
| Issue de secours (`issue`) | `vitrage` : panneau extérieur, structure, garniture intérieure, cadre fixe, poignées, vitre R2, mouvement (groupe ISSUE) |
| Porte de cabine | `porte_cabine` : porte entière, encadrement, seuil, charnière et gouttière, poignées, voyants, crochets et gâches, vérins, câbles et poulies, boutons de fermeture. `escalier` : escalier, ses paliers posés sur le seuil, main courante et sa platine sur le montant avant |
| Place de l'escalier relevé | l'escalier reste en deçà de `F.x_escalier(y, a)`, entre a −200,4 et −219,6, y −17,6 à 8,2, et à x ≥ 16,6 ; la porte reste au-delà de `F.x_escalier + 0,15` dans ce volume (niche creusée dans la garniture basse de la porte, a −199,9 à −220,3) |
| Place de la main courante repliée | a −195,9 à −198,6, y −13 à 10,5, x 16,6 à 24,0 : la porte n'y met rien |
| Seuil de la porte de cabine | `cabine` : le plancher s'arrête à x = `F.X_PLANCHER` (18,6) entre a −196 et −241. `porte_cabine` : tôle de seuil, joint à lèvres, du plancher jusqu'à la peau. Axe de l'escalier `F.AXES["ESCALIER"]` : `escalier` pose ses deux paliers noirs sur la tôle de seuil, dont le dessus est à y = −17,0 sur toute la largeur de la baie (a −197,5 à −239,5), de la contremarche du plancher (x 18,6, y −17,0 à −13,8) jusqu'à la lèvre extérieure |
| Porte pilote | `porte_pilote` : porte, encadrement, charnières et leurs poches dans la peau, poignées, voyants, serrures, phare de givre, seuil plat à y = −11,4 (bord intérieur x 19,5). `escalier` : marchepied et sa platine sur ce seuil, relevé dans a −119,8 à −126,4, y −11,3 à 1,0, x 19,0 à 22,6 ; la porte et `cabine` laissent ce volume libre |
| Coffre avant | `coffre` : porte, encadrement, compartiment entier de `F.A_PAREFEU` (−75,8) à `F.A_CLOISON_AV` (−94,4), derrière du panneau droit compris. Le caisson du puits de train (déjà fait) occupe \|x\| ≤ 7,6, y ≤ −8,8, a de −73 à −92,2 : le plancher du coffre passe au-dessus |
| Ventre avant | puits du train : déjà fait. `coffre` : panneau du filtre à carburant (gauche). `equipements` : antennes et le reste |
| Trappe de prise de parc | `coffre` ; elle est sur le CAPOT (a −68,5 à −73,1) : l'intégrateur percera le capot d'après ton contour (`GPU_TROU`, liste de points (x, y, a) dans H, sur la peau du capot : `pieces_capot.pt`, `ny`, `normale`) |
| Raccords d'aile | `karman` : carénages gauche et droit, nervure de fermeture à \|x\| = `F.X_NERVURE`, attaches de longeron, porte à oxygène, ventre entre les ailes. **Le coin arrière gauche du carénage est porté par la porte de cabine** : `karman` le fait aussi, en objets `KARMAN_COIN_…` du groupe PORTE_CABINE ; `porte_cabine` fait sa tôle lisse au-dessous, sans s'en occuper |
| Empennage | `empennage` : tout ce qui est derrière a = −363,6 (cône de queue), dérive et arête dorsale, plan horizontal, gouvernes, quilles ventrales, dégivreurs, antennes NAV sur la dérive, perditances, feu de queue. La peau s'arrête à −363,6 et passe sous l'arête dorsale |
| Petits équipements | `equipements` : antennes, prises statiques, grilles, trappe de balise, détecteur de givre, plaques, marquages de service, feux du fuselage hors portes. Trous dans la peau : `trous_fus_equipements.py`, `TROUS = [dict(nom=..., theta0=degrés, contour=[(u, a), ...])]` dans `T.Carte(theta0)` ; un trou ne coupe pas un joint de panneaux |
| Cabine | `cabine` : tout l'intérieur, poste de pilotage simplifié compris, derrière les limites ci-dessus. Du poste au filet a = −246,3 puis soute arrière jusqu'à la cloison `F.A_CLOISON_AR` (−273,4) |

## 8. Méthode de travail et rapport

1. Lis ce contrat, ta fiche, `cotes_fuselage.py`, les rapports de recherche cités, les en-têtes de la bibliothèque. Ouvre les photos citées dans ta fiche ; note ce que tu vois avant de modéliser.
2. Écris une première version complète, construis, contrôle, puis compare aux photos par les caméras calées et par des vues libres prises sous le même angle que chaque photo. Corrige. Fais au moins trois tours « comparer, corriger » sur les pièces les plus visibles ; arrête quand les contours tombent sur ceux de la photo à l'incertitude près et que chaque détail listé est présent ou expliqué.
3. Vérifie les mouvements (`etat=` à 0, 0,3, 0,6, 1) et les passages : construis avec les voisins dont le fichier existe déjà (`modules=$M,peau,...`), lance `collisions_fus.py`.
4. Termine par un rapport court et factuel : ce qui est fait, ce qui diffère du contrat, ce qui est estimé, ce qui reste faux ou douteux, ce que les voisins ou les cotes communes devraient changer. Ne déclare « conforme » que ce que `controle_fus.py` a vraiment accepté.
