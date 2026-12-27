# Socle : mode d'emploi

Tout se passe dans un script Blender lancé en tâche de fond. Les longueurs locales sont en **mm**, les points du poste dans le repère **H en pouces**.

```bash
bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/tour.sh" "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python mon_script.py < /dev/null > journal.log 2>&1
```

```python
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle")
from atelier import *            # geo, Piece, objet, tole, biseaute, decoupe, range_textures, finalise, sauve...
import pieces as P, matieres as MA, gravures as G, rendu as RE, repere as R, controle
vide()                           # fichier neuf (jamais read_factory_settings)
```

## 1. Se placer : `repere`

`R.PLANS` : `ecran`, `bandeau`, `colonne`, `bas`, `console_dessus`, `console_avant`, `console_arriere`, `superieur` (tôle bombée), `disj_plaque`, `disj_bande`.

```python
pl = R.PLANS["bas"]
u, v, n = pl.uv((9.3, 19.4, -114.0))   # point H (pouces) -> mm sur la tôle ; u vers la droite du pilote, v vers le haut, n vers le pilote
M = pl.M(u, v, n=0, tourne=0)          # matrice de pose d'une pièce locale (mm) : X à droite, Y en haut, Z vers le pilote
P_H = pl.p(u, v, n)                    # retour en H
mon_plan = R.Plan("volant", o=(x, y, a), v=(0, 1, 0), n=(0, 0, -1))   # un plan à soi : origine, haut, normale (dans H)
M = R.cadre(o, u, v, n)                # pose quelconque à partir d'une origine et de trois axes de H
```

## 2. Familles répétées : `pieces`

Chaque famille a sa forme basse, sa forme haute et ses textures dépliées. `pose` crée les deux, note le mouvement et partage les pixels entre exemplaires identiques.

```python
P.vis_bombee().pose("VIS_001", pl.M(u, v))                       # bronze noirci, six pans creux ; fin= pour une autre finition
P.vis_fraisee(fin="acier_zingue").pose("VIS_002", pl.M(u, v))    # cruciforme, affleure
P.poussoir_rond().pose("CEN_026", pl.M(u, v))                    # nœuds CEN_026 (pastille), _FIXE, _LUM_BLANC, _LUM_BLEU, _LUM_VERT
P.voyant_rond(couleur="VERT", eteint="verre_vert").pose("TRN_004", pl.M(u, v), cellule={"VERT": "TRAIN_L"})
P.voyant_rect(22.4, 16.8, 11, couleur="ROUGE", eteint="verre_rouge", course=1.5).pose("PIL_001", pl.M(u, v))
P.inverseur_plat().pose("SUP_010", pl.M(u, v), positions={"OFF": -8, "ON": 8})
P.inverseur_levier(18, "bout_blanc").pose("SUP_020", pl.M(u, v), positions={"OFF": -15.5, "ON": 15.5})   # noir, bout_blanc, ogive, chrome ; manchon=True : pied rouge orangé
P.garde().pose("SUP_030", pl.M(u, v))                             # positif = ouverte
P.bouton_molete(16, 14).pose("ECS_001", pl.M(u, v), positions={"OFF": 180, "AUTO": 249})                 # 0 = trait en haut, sens horaire positif
P.bouton_double().pose("GTC_001", pl.M(u, v))                     # nœuds GTC_001_EXT et GTC_001_INT ; noms={"EXT": "…", "INT": "…"} pour changer
P.bouton_simple().pose("GMC_001", pl.M(u, v)); P.touche(17.5, 6.2).pose("PFD_001", pl.M(u, v))
P.disjoncteur("rouge_collerette").pose("DIS_009", pl.M(u, v))
f, vis = P.plaque(135, 51, r=4, e=1.6, vis=True); f.pose("PLAQUE_ENGINE", pl.M(u, v))    # vis : places (x, y) des quatre vis
P.note_mouvement("CEN_050", "rotation", axe=(1, 0, 0), pivot=(x, y, a), positions={"HAUT": 0, "BAS": 30})     # pièce à vous
P.ecrit_mouvements("planche_centre")                              # sortie/mouvements.json
```

Pièce portée par une autre (bouton de volant, capot, gâchette sur sa manette) : `P.attache("VOL_010", "VOL_001")`. Elle suivra son porteur dans les contrôles et dans le jeu. Un même nœud peut avoir deux mouvements (volant : une translation et une rotation) : appelez `note_mouvement` deux fois.

Sens des axes : bouton rond = horaire positif vu du pilote ; inverseur = positif vers le haut ; poussoir et disjoncteur = translation en mm.

## 3. Vos pièces : `atelier`

```python
p = geo.extrusion(...); o = objet(p, "NOM", pl.M(u, v), "BAS")   # pièce locale en mm ; sans M : pièce en pouces dans H, pivot=(x, y, a)
h = objet(p2, "NOM__CORPS", pl.M(u, v), "HAUT")                   # forme haute : nom du nœud bas + deux soulignés
t = tole(contour_mm, trous=[contour, ...], e=1.6, ch=.4)          # tôle percée, arêtes chanfreinées ; haut=True pour la forme haute
biseaute(o, .5); ponderees(o)                                      # chanfrein (mm) puis normales pondérées
deplie(o)                                                          # textures d'une pièce qui n'en a pas (1 unité = 1 mm)
decoupe(o, [outils])                                               # différence booléenne, forme haute
pivote(o, pivot=(x, y, a), z=axe)                                  # origine du nœud sur son axe
o["densite"] = .5                                                  # moitié moins de pixels par mm (faces peu vues)
```

Une forme basse sans forme haute se cuit sur elle-même : pas besoin de doubler les pièces simples.

## 4. Matières : `matieres`

Pendant le travail, chaque face porte une **finition** (`fin="planche"`). `MA.F` les liste toutes : `planche`, `planche_satin`, `fond_joint`, `plastique_anthracite`, `console_grain`, `peinture_satinee`, `noir_satin`, `noir_mat`, `noir_brillant`, `alu_anodise_noir`, `cadre_garmin`, `touche_garmin`, `dalle_eteinte`, `tete_disj`, `alu_satine`, `alu_peint_gris`, `chrome`, `acier`, `acier_zingue`, `laiton`, `bronze_noirci`, `caoutchouc`, `blanc_poussoir`, `anneau_blanc`, `serigraphie`, `rouge_garde`, `rouge_dump`, `orange_barre`, `orange_rouge`, `rouge_poussoir`, `rouge_vif`, `*_collerette`, `verre_*`, `similicuir_noir`, `cuir_noir`, `cuir_beige`, `garniture_beige`, `garniture_creme`, `couture`, `couture_noire`, `moquette`, `sangle`, `encre_noire`, `etiquette_jaune`.

```python
MA.ajoute("cuir_brun", (96, 70, 52), rug=.5, grain_=("cuir", 1.6, .12))   # une finition à vous
MA.habille()                                                              # donne leurs nœuds à toutes les finitions, à faire avant une image
```

Matières communes à poser telles quelles : `CKP_VERRE` (vitres), `CKP_VOYANTS` et `CKP_GRAVURES` (posées par le socle).

## 5. Textes et filets : `gravures`

Ne gravez aucun texte dans vos textures. Remplissez un lot :

```python
g = G.Lot("planche_centre"); pl = R.PLANS["bas"]
g.texte(pl, u, v, "IGNITION", 3.2)                                  # 3,2 = hauteur des capitales en mm ; milieu des capitales en (u, v)
g.texte(pl, u, v, "AUX\nBP", 3.2, align="gauche", style="gras", couleur="blanc", nuit=True, tourne=0)
g.cadre(pl, u, v, 135, 51, r=3, ep=.7, titre="ENGINE / FUEL", cote="bas")
g.trait(pl, [(u0, v0), (u1, v1)], .7); g.arc(pl, u, v, 10.6, -130, 60, .8)      # angles : 0 en haut, horaire
g.texte(pl, u, v, "5", 2.6, noeud="DIS_009", n=9.05)                # suit une pièce mobile ; n = hauteur au-dessus de la tôle (mm)
g.symbole(pl, u, v, "triangle", 3, noeud="PFD_001", n=2.05)         # triangle, tiret, fleche, pare_brise
g.dessin(pl, u, v, [dict(poly=[...], couleur="rouge"), dict(ligne=[...], ep=.3), dict(cercle=(0, 0, 4), ep=.4), dict(texte="N", x=0, y=6, h=2)])
g.cellule("TRAIN_L", 10, 10, fond="VERT", texte="L", couleur="NOIR", rond=True)   # face lumineuse avec un mot
g.ecrit(); g.pose()                                                 # gravures.json, voyants.json, puis les mailles (à faire après range_textures)
```

`pl` peut aussi être une matrice de pose (moyeu de volant, palonnier) : `g.texte(M, 0, 0, "PUSH", 2)`.

## 6. Images : `rendu`

```python
MA.habille(); RE.prepare("studio")           # "studio", "jour" ou "nuit" ; 1 280 x 720, 64 échantillons
RE.montre(haut=True)                          # forme haute ; False : forme basse
RE.oeil("oeil.png"); RE.oeil("bas.png", cap=20, site=-35)
RE.face(pl, u, v, largeur=400, f="face.png")  # sans perspective
RE.vise(pl.p(u, v), "pres.png", d=250, cap=20, site=25, champ=32, plan=pl)
```

`MA.habille(fin=True)` ajoute les arêtes adoucies : très lent au processeur, à garder pour un seul gros plan.

## 7. Contrôle : `controle`

```python
range_textures(marge=8, taille=4096)          # range tous les îlots de la forme basse, densité égale (o["densite"] pour en changer)
controle.tout("planche_centre")               # triangles, trous, faces retournées, confondues, recouvrements, densité, collisions ; écrit sortie/controle.json
sauve(os.path.join(dossier("planche_centre", "sortie"), "planche_centre_bas.blend"))
```

## 8. Cuisson 4K : `cuire`

```python
# HAUT et BAS dans le même fichier, après range_textures(), avant finalise()
import cuire
cuire.zone("planche_centre")                  # essai rapide : taille=2048
finalise("planche_centre")                    # une seule matière, CKP_PLANCHE_A
MA.texturee("CKP_PLANCHE_A", dossier("planche_centre", "sortie", "texture"))      # voir la forme basse comme dans le jeu
RE.montre(haut=False); RE.oeil("bas.png")
```

- Compter 1 min 30 en 2048 et 4 à 5 min en 4096 : lancez avec `DUREE=1800`. **Rangez les textures une fois pour toutes avant** : une cuisson arrêtée reprend où elle en était si la forme n'a pas changé.
- Chaque paire (nœud bas, ses formes `<nœud>__…`) est cuite à l'écart des autres. `cage` et `portee` (mm) : distance d'où partent les rayons et leur longueur ; 0,8 et 4 par défaut, 5 et 15 pour des coussins.
- Ne patinez pas à la main : usure des arêtes, saleté des creux et occlusion sont déjà composées. Pour changer une couleur, un grain ou une rugosité : modifiez la finition et relancez `cuire.zone(...)` tel quel, seules les passes touchées sont refaites (les autres sont relues dans `travail/cuisson`).
- « pixels sans forme haute en face » doit rester sous 0,1 % ; sinon augmentez `cage`.

## 9. Livrer pour l'assemblage

Enregistrez votre forme basse dans `sortie/<zone>_bas.blend` **dès les volumes**, et à chaque progrès : l'assemblage prend toujours la dernière, texturée ou non. Gardez les objets dans la collection `BAS`. Les défauts de frontière que je trouve arrivent dans votre `A_LIRE.md`.

```python
sauve(os.path.join(dossier(zone, "sortie"), zone + "_bas.blend"))
```

Peu de mémoire et une seule place de calcul pour tous : gardez vos scripts courts, une image à la fois, et ne laissez pas un Blender ouvert sans rien faire.

## Ajouts après la publication
- `atelier.ecran(nom, matiere, M, largeur, hauteur)` : surface d'affichage d'un écran (rectangle plat, coordonnées 0 à 1). Matières : `TBM960_ECRAN_G`, `_C`, `_D` (planche), `_TAC_G`, `_TAC_D` (console). Les captures de `g3000/captures/` y sont montrées dans les rendus.
- `cuire.zone` compare la forme, la mise à plat et les finitions avec la fois d'avant : seules les passes touchées sont refaites.
- `livraison.py -- <zone>` (dans Blender) : vérifie d'un coup ce que la zone doit rendre (noms, matières, budget, cartes, mouvements, voyants). Une ligne par défaut, rien n'est corrigé.
- `atelier.finalise` note dans chaque maille la finition d'origine des faces : l'assemblage retrouve les couleurs tant que les cartes 4K manquent.
- Nœud à deux rotations (pare-soleil, volant…) : écrire d'abord le mouvement le plus proche de la pièce, puis celui qui le porte. Chaque mouvement garde son `pivot`.
- Pièce en miroir qui reprend les pixels de l'original : vraie maille retournée, `o["miroir"] = "<nœud d'origine>"` ; cuisson et contrôles l'ignorent.
- **Grains communs avec la cabine** (25/12) : après `finalise`, `import grains; grains.pose(zone, {"CUIR": ["nom de finition"]})`. Matière `<matière de zone>__<GRAIN>`, mêmes trois cartes. Ne pas cuire ce grain en plus dans la carte de relief.

## Contrôles sans Blender (25/12)
Ils lisent un export glTF (par défaut `integration/travail/jeu`, le dernier complet) avec `T/venv/Scripts/python.exe -X utf8`.
- `regard.py [dossier] [n=1024]` : part visible de chaque commande, voyant et écran depuis l'œil du pilote, l'œil du jeu et la tête penchée ; résultat dans `assemblage/caches_pilote.json`.
- `facettes_jeu.py [dossier] zones=coque [n=16]` : arêtes où l'éclairage saute de plus de 3°. `coque=travail` mesure les nappes en cours de `coque`.
- `croquis.py <image.png> [cap=] [site=] [champ=] [mode=gris|jour|zones|dos] [montre=facettes]` : image rapide.
- `verifie_vert.py <cartes _NORM.png>` : sens du vert (DirectX attendu).
- `etat.py` : dernier dépôt de chaque zone, en un tableau.

## Assemblage (dans Blender, réservé au socle)
- `passe.py -- livraison controle export images ensemble …` : tout en un seul passage. `ensemble.py` calcule l'ombre que la cabine entière porte sur chaque zone et ne l'ajoute qu'aux cartes exportées. `voir_jeu.py` relit les glTF écrits.
