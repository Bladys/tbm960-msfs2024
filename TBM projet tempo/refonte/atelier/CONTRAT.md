# Contrat commun des auteurs de pièces (atelier 2 : groupe de parc, puis ailes)

But général : des modèles 3D pour Microsoft Flight Simulator 2024 et pour une visionneuse 3D où la personne qui a commandé ce travail examine chaque pièce de près, compare aux photos, et a déjà fait refaire une pièce dont la forme était approximative. Elle veut « tout détaillé », « beaucoup, beaucoup plus réaliste », avec les mécanismes animés. **La forme vue sur les références prime sur l'imagination.** Le nez, le train avant et le fuselage du TBM 960 existent déjà : le nouveau travail doit être du même niveau.

Chaque famille de pièces (`gpu` = groupe de parc, `aile` = ailes) a son cahier (`<famille>/CAHIER.md` : but, cotes, limites entre modules) et une fiche par module (`<famille>/fiches/<module>.md`). Ce contrat-ci dit comment travailler.

## 1. Dossiers et règles

Première ligne de chaque commande bash (elle définit `$SP`, `$W`, `$PY`, `$B52`, `$O`, `$CO` outils communs, `$FD` dossier de la famille, `$TR` dossier de travail, et la fonction `bl`) :
```bash
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu        # ou aile
```
`$CO` = `W/atelier/commun`, `$FD` = `W/atelier/<famille>`, `$TR` = `W/atelier/travail/<famille>`, avec `W = C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad`. (Ces dossiers sont physiquement dans `H:\TBM 980\TBM 960\TBM projet tempo\atelier` : c'est là que la personne veut les fichiers temporaires.)

- Tu écris **seulement** `$FD/pieces_<famille>_<module>.py`, et si besoin `$FD/mouv_<famille>_<module>.py` et `$FD/dessins_<famille>_<module>.py`, plus ton dossier `$TR/<module>/` (essais, rendus, .blend ; écrase le précédent au lieu d'accumuler).
- Tu ne modifies aucun fichier commun. S'il faut changer une cote ou ajouter une finition, dis-le dans ton rapport ; en attendant, prends la finition la plus proche.
- Ne touche à rien d'autre dans `H:\TBM 980\`, ni aux dossiers voisins, ni au Blender de la personne (aucun outil `mcp__blender__*`), ni au navigateur. Aucun téléchargement. Ne lance pas de sous-agent. N'arrête que tes propres processus, par leur numéro.
- **Interdit : `bpy.ops.wm.read_factory_settings`, `read_homefile`, `save_userpref`** (cela abîme le Blender de la personne). Tous les programmes Blender passent par la fonction `bl` ou par `"$B52" $O --python ...` avec `< /dev/null`.
- Les photos servent de référence de forme : ne recopie jamais une photo dans une texture ou une étiquette ; les marquages sont redessinés. Ne copie aucun modèle 3D existant.
- Commentaires et libellés en français. Les libellés (`libelle`) portent les accents et disent en une courte phrase ce que fait la pièce.
- Toute cote ou forme devinée est marquée `[E]` dans `ref` et citée dans ton rapport.

## 2. Repère et état du fichier

- **H = (x, y, a)**, en pouces : x > 0 = GAUCHE, y vers le haut, a vers l'avant. Repère direct. L'origine est dite dans le cahier de la famille.
- Tout est modélisé dans l'**état de repos** (toutes les commandes `FA.CLES` à leur valeur de départ). Une pièce plus facile à décrire dans un autre état se modélise ainsi puis se ramène : `piece.T(np.linalg.inv(matrice))`.

## 3. Ce que rend un module

`pieces_<famille>_<module>.py` offre `pieces()`, qui rend une liste de dictionnaires :
```python
dict(p=<Piece ou objet Blender>, nom="CAISSE_FLANC_G", os_="CHARIOT", libelle="Flanc gauche de la caisse ...", ref="[M] [E]",
     eclate=(dx, dy, da), atlas="P", densite=1.0, niv=0)          # + ouvert=1 ou creux=1 si le maillage n'est pas fermé, à justifier
```
- `nom` : MAJUSCULES, sans accent, unique, avec le préfixe donné par ta fiche.
- `os_` : groupe mobile (section 4).
- `eclate` : déplacement dans la vue éclatée, en pouces (0 à 30), dans le sens du démontage.
- `atlas` : lettre d'une planche de texture de la famille (cahier) ; `"V"` pièces transparentes (finitions `vitre`, `verre_feu`, `glace_...`) ; `"L"` pièces lumineuses (`diode_blanche`, `eclairage`, `lumiere_...`). Un objet ne mélange pas V ou L avec d'autres finitions.
- `densite` : 1 par défaut ; 0,3 à 0,7 pour les grandes surfaces cachées ou unies ; 1,2 à 1,6 pour une petite pièce très visible.
- `niv` : dernier niveau de détail où la pièce existe (0 = automatique, 1 = le plus fin seulement : vis, petite visserie ; 5 = tous).
- Un objet par pièce réelle ou par famille de petites pièces du même groupe (pas un objet par vis). Une pièce qui bouge avec un autre groupe est un autre objet. Repère : 12 à 45 objets par module.

Listes facultatives au niveau du module :
- `DECORS` : étiquettes, plaques, marquages : `dict(nom="logo_g", sur="CAISSE_PORTE_G", o=(x,y,a) point de la surface, n=(...) normale sortante, x=(...) sens de lecture, l=2.0, h=1.4, forme="rect"|"disque", plat="haut"|"mediane" (plaque rigide ; absent = épouse la surface), libelle="...", ref="[O]")`. L'image est dessinée par `dessins_<famille>_<module>.py` : `dessine(dossier)` écrit `<nom>.png` (Pillow, hors de Blender ; fond transparent permis ; les étiquettes ont leur propre planche de texture, avec transparence). La surface doit exister sous toute l'étiquette. Pas de numéro de série inventé.
- `LIGNES` : ce qui sera PEINT dans la texture au lieu d'être modélisé : `dict(genre="joint", largeur=.05, P=[(x,y,a), ...])` ou `dict(genre="rivets", pas=1.0, d=.16, P=[...])`, points tous les 2 in au plus, sur la surface.
- `FEUX` : sources de lumière, `dict(nom="...", genre="...", p=(x,y,a), dir=(dx,dy,da), piece="...")` (genres dans le cahier).

## 4. Mouvements

`mouv_<famille>_<module>.py` (numpy seul, pas de Blender) :
```python
import numpy as np, cotes_gpu as G
GROUPES = {"LOQUET": dict(anim="porte", parent="PORTE", origine=(x, y, a))}            # origine : un point de l'axe, au repos ; anim : commande principale
def pose(M, e):                       # M : matrices déjà calculées ; e : toutes les commandes (FA.CLES)
    return {"LOQUET": M["PORTE"] @ G.matrice(A, B, 60 * G.lisse(e["porte"], 0, .12))}
```
- Matrices 4×4 absolues dans H, appliquées à l'état de repos : **identité quand tout est au repos** (`"$PY" "$CO/mouvement.py"` le vérifie). Un groupe suit son parent : toujours partir de `M[parent]`.
- `python articulation.py` vérifie que l'export saura rejouer le mouvement : les commandes d'un même groupe doivent se composer (l'ordre parent → enfant suffit presque toujours).
- Câble ou flexible souple à plusieurs os : `CHAINES = {"NOM": dict(cle="commande", repos=[4x4, ...], poses=fonction(v) -> [4x4, ...], abscisse=fonction(P, s) facultative)}` ; la pièce porte `os_="NOM"` ; chaque sommet suit les deux os voisins. Au plus 24 os. Si le câble est porté par un groupe mobile, ajoute `parent="GROUPE"` : les poses sont alors données par rapport à ce groupe (comme s'il était au repos), et tout le câble le suit.
- Aucune pièce ne doit en traverser une autre pendant le mouvement, sauf contact voulu (< 0,04 in).

## 5. Commandes

```bash
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu; M=caisse        # ta famille, ton module
"$PY" "$CO/mouvement.py"; "$PY" "$CO/articulation.py"                                                      # groupes au repos, noeuds d'animation
"$PY" "$CO/dessiner.py" $M                                                                                 # tes étiquettes (dessins_...), rangées dans $FD/decors
bl "$CO/construire.py" "$TR/$M" brut modules=$M nom=$M.blend                                               # ton module ; avec des voisins : modules=$M,caisse,...
bl "$CO/controle.py" "$TR/$M/$M.blend" $M                                                                  # défauts de maillage et budget
bl "$CO/voir.py" "$TR/$M/$M.blend" "$TR/$M/vues" vues=G,PHOTO                                              # vues types de famille.py
bl "$CO/voir.py" "$TR/$M/$M.blend" "$TR/$M/vues" centre=14,30,-10 dir=1,.2,.3 large=14 nom=poignee etat=porte:.05        # vue libre, état quelconque
bl "$CO/collisions.py" "$TR/$M/$M.blend" module=$M min=.04 etats=porte                                     # passages entre groupes mobiles
```
- Options de `voir.py` (lis son en-tête) : `ortho=1` (projection droite, à comparer à un plan), `etat=`, `seul=NOM,...`, `cache=NOM,...` (début de nom, groupe ou module), `avec=<fichier.blend>` (contexte : avion, autre famille), `gris=1` (juger la forme sans la matière), `taille=1100`, `ech=40`, `ratio=.8`, `focale=85`, `cote=d` (famille `aile` : montre l'aile droite au lieu de la gauche), `photos=` (caméras calées, si la famille en a).
- La machine sert aussi à son propriétaire : quelques programmes Blender à la fois au plus et deux rendus à la fois, tous auteurs confondus ; les outils attendent leur tour et l'écrivent (« file d'attente »). Regroupe plusieurs vues dans une même commande. Pendant l'attente, relis tes références ou ton code au lieu d'en lancer une autre. Si tu écris un petit programme Blender à toi, commence-le par `import chemin, file_attente` (dossier `$CO` dans `sys.path`).
- Une commande de plus de 2 minutes demande `timeout: 600000` à l'outil (10 minutes au plus), ou l'arrière-plan. Termine une commande qui fait `cd` par `cd "/h/TBM 980/TBM 960"`.
- Blender n'a ni scipy ni Pillow ; `$PY` (hors de Blender) a numpy, scipy, Pillow. Dans du code Python, écris les chemins `C:/...`, jamais `/c/...` ni `/tmp`.

## 6. Bibliothèque et exigences

Lis les en-têtes et les fonctions utiles avant d'écrire (dossier `$CO`) :
- `cotes_<famille>.py` (dans `$FD`) : toutes les cotes communes. **Lis-le en entier.** N'écris jamais en dur une cote qui y figure.
- `geo.py` : `Piece` (méthodes `ajoute`, `T(M)`, `+`), `revolution(profil [(r, z)], n, fin)`, `extrusion(contour, z0, z1, trous, fin)`, `boite(x, y, z, fin, chanfrein)`, `six_pans`, `tige`, `tube`, `tore`, `ressort`, `cercle`, `courbe`, `rot`, `tra`, `polaire`, `somme`, `objet`, `booleen`, `nettoie`, `jette`.
- `formes.py` : `repere(p, z, x)` (matrice qui pose une pièce : Z local = z), `bloc(contour, z0, z1, c=chanfrein, trous)`, `rect(l, h, r)`, `rentre`, `enveloppe`, `coude`, `souple`, `balaye(P, r, n)`, `tuyau`, `cable`, `annelee`, `manchon`, `ecrou`, `vis12`, `chc` (six pans creux), `bombee`, `rotule`, `goupille`, `connecteur`, `raccord`, `collier`, `ligature`, `feuillard`.
- `tolerie.py` (= `T`) : tôles et panneaux sur une surface. `T.CartePlane(origine, u, v)` (panneau plat) ou une carte de la famille ; `T.tole(nom, carte, contour, trous=(), d0=-.06, d1=0, maille=(1.4,3.6), biseau=.02, fin=..., fin_dos=..., fin_chant=...)` → objet Blender fermé, normales exactes ; `T.moulure(carte, contour, profil[(e,d)...], fin, ferme, boucle)` (joint, cadre, bord tombé le long d'un contour ; e = écart au contour, d = hauteur sur la surface) → Piece ; `T.reperes(carte, P, d)`, `T.vis_fraisee(d, fin, empreinte)` (dessous ouvert exprès : `ouvert=1`), `T.seme(piece, reperes)`, `T.decale`, `T.arrondi(P, R)`, `T.au_long`, `T.le_long(C, pas, e)`, `T.bande`.
- `fonte.py` (= `c` souvent) : pièces moulées ou embouties à congés, par champs de distance : `boule capsule cylindre pave prisme tourne tore plan boudin`, `union(..., r=congé) moins(..., r=arrondi) inter gonfle place miroir`, puis `coule(f, lo, hi, nom, triangles=8000, fin="...", M=np.eye(4), pas=.05, zones=[(champ, finition)])` → objet Blender à normales exactes.
- `finitions.py` (dictionnaire `F`) et `FINITIONS` de `famille.py` : noms permis. Donne toujours `fin=` ; la finition par défaut de `geo.py` n'existe pas ici.
- Exemples complets de bon niveau, à lire si tu hésites : `W/avion/src/fuselage/pieces_fus_coffre.py`, `pieces_fus_porte_pilote.py`, `pieces_fus_empennage.py`, et `W/avion/src/pieces_train_roue.py` (roue et pneu du train avant).

Exigences : coques fermées, normales vers l'extérieur, pas de faces nulles, pas de faces confondues entre deux pièces (écart ≥ 0,01 in ou recouvrement ≥ 0,02 in). Chanfrein ou arrondi sur toute arête visible (0,02 à 0,10 in) : une arête vive fait jouet. Segments : 40 à 48 au-delà de 2 in de diamètre, 24 à 32 de 1 à 2 in, 16 à 20 de 0,4 à 1 in, 10 à 12 en dessous.
**Vis : de vraies vis** (géométrie, empreinte, `niv=1`), au nombre et à la place des références. Le détail attendu est celui d'une vraie pièce. Le budget de triangles de ta fiche est un maximum : mets-le là où l'œil regarde.
Provenance (`ref`) : `[O]` document officiel · `[M]` mesuré sur référence · `[R]` rapport de recherche · `[P]` vu sur photo · `[V]` vidéo · `[E]` estimé, à dire honnêtement.

## 7. Méthode de travail et rapport

1. Lis ce contrat, le cahier de la famille, ta fiche, le fichier de cotes, les faits de recherche cités, les en-têtes de la bibliothèque. Ouvre les images citées avec l'outil Read ; note ce que tu vois avant de modéliser.
2. Écris une première version complète, construis, contrôle, puis compare aux références sous le même angle. Corrige. Fais au moins **trois tours « comparer, corriger »** sur les pièces les plus visibles. Arrête quand les contours tombent sur ceux de la référence et que chaque détail listé est présent ou expliqué.
3. Vérifie les mouvements (`etat=` à 0, 0,3, 0,6, 1) et les passages, avec les voisins dont le fichier existe déjà.
4. Termine par un rapport court et factuel (c'est ta réponse finale) : ce qui est fait, ce qui diffère de la fiche, ce qui est estimé, ce qui reste faux ou douteux, ce que les voisins ou les cotes communes devraient changer. Ne déclare « conforme » que ce que `controle.py` a vraiment accepté.
