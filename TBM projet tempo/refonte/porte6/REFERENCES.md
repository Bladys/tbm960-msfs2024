# Références pour la porte pilote, le montant, le plafond et la cabine (26/12/2026)

À lire avec `CAHIER.md`, qui l'emporte pour les exigences. Images dans `refs/` (noms courts ci-dessous : [01] à [15]).

## 0. Mode d'emploi

**Certitude** : **960** = vu sur photo d'un vrai TBM 960 ; **940/900** = vrai avion de la même famille, même pièce ; **980** = dessin officiel du TBM 980 ; **SIM** = TBM 930 du jeu seulement (construction à comprendre, rien à copier) ; **[E]** = estimé.

**Échelles** (toutes sur photo oblique ; les tailles sont des ordres de grandeur, les places viennent de NOTRE peau) :
- **E1** photo [02] : axe du bouton à axe de la bouche ronde = 163 mm (figure officielle du 980, a 0,262 / 0,10) → 1,77 px/mm. Précision ±15 %.
- **E2** photo [01], porte (premier plan) : hauteur de porte 0,99 m (relevé `faits_portes.txt` n° 73) → 3,7 px/mm de l'image d'origine. ±25 %.
- **E3** photo [01], cadre (au fond) : même base → 2,2 px/mm. ±25 %.
- **E4** photo [03] : arc « HOLD TO UNLOCK » = 80 mm (mesuré avec E1) → 2,0 px/mm. ±25 %.
- **E5** photo [11] : largeur visible du hublot 278 mm (`cockpit_d/cabine/faits_cabine.md`). ±30 %.

Repère H : pouces, x à gauche, y en haut, a vers le nez.

**Déjà relevé, ne pas refaire** : contour et vitre de la porte (`fuselage/faits_portes.txt` n° 73-74), porte pilote (n° 76-85), fiche `fuselage/final/src/fiches/porte_pilote.md`, cabine cotée `cockpit_d/cabine/faits_cabine.md`, poste `cockpit_d/zones/coque/A_LIRE.md`.

## 1. Garniture de porte pilote

Photos : [02] [03] [04] [01] [08] ; [15] (900) pour l'accoudoir et la poche.

- **Deux tons** (960) : haut clair d'une pièce, qui fait tout le tour de la vitre ; bas plus foncé (beige-gris sur [02], bleu-gris sombre sur [01] et [04]). La limite est une **courbe franche** : elle part bas à l'arrière, passe sous les arcs rouges et remonte vers la bouche ronde. C'est un vrai changement de pièce, avec un petit ressaut, pas un trait peint.
- **Haut** : surface lisse et tendue, grands arrondis, aucun bourrelet. Elle remonte en « cheminée » autour de la vitre : le retour vers la vitre est profond sur le montant oblique avant.
- **Accoudoir** (960) : bourrelet de cuir ondulé sur environ 2/3 de la largeur (figure 980 : h 0,60-0,73, a 0,12-0,67). Une **seule surpiqûre** continue suit son arête haute (rouge sur [01], ton sur ton sur [02] ; point d'environ 6 mm [E]). Hauteur de la joue sous la couture : environ 70 mm (E1). L'avant remonte et porte la bouche d'air.
- **Poche** ouverte sous l'accoudoir (jusqu'à h 0,80) ; panneau bas avec plaque (a 0,10-0,28, h 0,73-0,84, 980).
- **Bouche d'air** ronde orientable, noire à collerette : Ø ext. environ 66 mm (E1), dans un bossage moulé.
- **Tirette chromée** dans un creux au-dessus de l'accoudoir : environ 100 × 17 mm (E1), inclinée.
- **Raccord d'air à grille** au coin bas arrière : Ø environ 70 mm (E2), bague noire et métal, grille en nid d'abeille. Son vis-à-vis est sur le cadre. Ce n'est pas un haut-parleur (fonction déduite, n° 83).
- **Fente courbe** au coin avant de la vitre, moulée dans le haut clair : environ 55-75 × 10 mm (E4, E1). Probablement un soufflage de désembuage [E]. 960, visible sur [03] et [04].
- **Plaque de limitations** le long du bas de la vitre : bande sombre d'environ 300 × 30 mm (E4) et une seconde, plus petite, en avant. Place inchangée (cahier §8).
- **Matière** : cuir ou composite peint à grain très fin, mat satiné. Voir §11.

## 2. Joint, affleurement, joint de vitre

- **Porte** (960, [01] [07]) : **joint tubulaire gris clair** continu, collé sur le pourtour de la porte, rond, lisse, avec un marquage imprimé par endroits. Largeur vue environ 18 mm (E2). Entre lui et le chant clair, une **ligne noire** d'environ 4 mm.
- **Cadre** (960, [05] [06] [07]) : **joint noir à lèvres** continu juste derrière la tôle, environ 10 mm (E3).
- **Porte fermée** : la garniture de porte prolonge l'entourage sans marche ni jour (960, [04] ; SIM 930 même lecture). Aucune photo ne permet de mesurer le jeu : prendre le cahier (4 ± 0,5 mm, fond noir à 3 mm au plus).
- **Joint de vitre** (960, [01] [03] [04]) : cordon **noir d'épaisseur constante**, environ 6-7 mm (E2 et E4 concordent), coins en arrondis réguliers. La garniture vient mourir dessus en arrondi.

## 3. Tranche de porte et crochets (bord libre : arrière et haut)

Photo [01], vrai 960 F-HAHF, la meilleure. La tranche est **plate, peinte en blanc cassé**, entre le joint gris et le retour de garniture ; largeur visible environ 50-70 mm (E2 ; la fiche porte donne 1,6 à 2,4 in). Elle porte, de haut en bas (hauteurs lues sur [01], converties avec n° 80) :

| élément | forme, taille | place approx. |
|---|---|---|
| vis laiton à tête hexagonale | Ø environ 12 mm, une dizaine en tout (n° 82) | haut, puis réparties |
| logement de mécanisme | découpe noire oblongue d'environ 40 × 70 mm, doigt de verrou noir et vis dedans | Z −0,30 m, y ≈ 23 |
| **ferrure à 4 vis** (crochet) | platine noire d'environ 58 × 70 mm, coins arrondis, 4 vis dorées, au centre une fourche en C | Z −0,59 m, y ≈ 12, a ≈ −146 |
| **pêne** supérieur | tige d'acier à bout conique, environ Ø 14 × 40 mm, bague laiton, embase ronde noire | Z ≈ −0,76 m, y ≈ 5 [E] |
| **pêne** inférieur | idem, entre deux petites vis, au coin bas | Z ≈ −1,10 m, y ≈ −8 [E] |

Le bas de la tranche est gris foncé comme la garniture basse : la tranche **suit les deux tons**. Le bord avant porte les bras en col de cygne (n° 76, ne pas changer). Cordon vert tressé de retenue entre la fente du montant avant et le chant (960, [07]).

## 4. Gâches et cadre (la baie)

- **Deux gâches sur le haut oblique du cadre** (960, [05] [06]) : platine **dorée** trapézoïdale à coins ronds, environ 55 × 35-40 mm (±25 %, deux estimations concordantes), **4 vis** (deux par aile), au centre un **bec en relief** fendu avec une tige réglable et son écrou. Elle est posée à fond dans une **découpe franche de la garniture claire** (bords droits, coins nets), fond noir.
- **Places des deux gâches** (x ; y ; a) : (22,1 ; 25,8 ; −129,3) et (24,0 ; 18,1 ; −118,6) (`porte_pilote.md`, d'après n° 80). Les pênes et le mécanisme de la porte du §3 doivent tomber en face de leurs réceptacles.
- **Réceptacle arrière** noir à 4 vis en haut du montant arrière ; doigt de centrage chromé à mi-hauteur ; douille laiton plus bas (960, [01]).
- **Montant arrière de la baie** ([01]) : bande noire d'environ 25 mm portant une **rangée régulière de petites vis**, pas d'environ 15 mm (E3).
- **Coin bas arrière** : bague blanche à grille, Ø environ 65 mm (E3), face au raccord de la porte.
- **Ordre de l'extérieur vers l'intérieur** : peau peinte → joint noir → bande noire à fixations → garniture claire moulée à arête arrondie → plafond et parois.
- **Pièce avant, en bas** ([07]) : rondelle grise à picots autour d'un trou, près du départ du cordon. Fonction inconnue.

## 5. Voyants et poignées

- **Voyants de verrouillage** : 4 pastilles rondes **affleurantes**, hublot clair sur un disque hachuré (vert verrouillé, rouge sinon). Places (a ; y) : (−144,9 ; 24,0), (−130,2 ; 24,9), (−116,6 ; 15,6) Ø 16 mm, et (−135,7 ; 4,8) Ø 25 mm (980, n° 79 ; marques vertes citées par le manuel 960 p. pdf 658). Pas de grosse collerette ni d'ombre autour.
- **Poignée intérieure** (960, [04] [01]) : lame plate à bouts ronds, **face polie miroir**, corps noir, pivot dans une embase noire ; fermée, elle est **couchée**, pointe vers l'avant près du bouton ; longueur environ 190 mm, largeur 30 mm [E].
- **Bouton de déverrouillage** : noir, rond, Ø 24-26 mm, dans une cuvette moulée Ø 52-57 mm (E1, concorde avec la figure).
- **Arcs rouge et blanc** « PULL & TURN » (avec pointe de flèche) et « HOLD TO UNLOCK » autour du bouton, 80-86 mm de large (E1) ([02] [03]). La version « TURN HANDLE TO OPEN / PRESS TO UNLOCK » de [15] est celle du 900 : ne pas la prendre.
- **Poignée de maintien** (montant oblique) : sur le 960, fente sombre allongée d'environ 20 × 65 mm dans un creux moulé du haut clair ([01], E2, raccourci par la perspective) ; emprise a 0,27-0,38, h 0,165-0,255 (980). **Forme retenue : la nôtre**, demandée par l'utilisateur (`pieces_fus_porte_pilote.py`, f_creux, qv). **Précision du 26/12, 14 h 15 : sur [01] le creux est sur l’ébrasement, tourné vers la glace (son ovale s’y reflète) ; voir DEMANDE_PRISE_DE_MAIN.md.**

## 6. Montants

- **Montant avant de la baie et montants de pare-brise** (960, [05] [06] [09]) : garniture claire, lisse, **continue** avec le haut du cadre ; les gâches s'y encastrent. Aucune bosse, aucun pli.
- **Montant central** ([09]) : pied clair ; en haut un **capot noir** fuselé qui porte les pare-soleil ; bouton champignon rouge au plafond à côté.
- **Pare-soleil** : plaques transparentes teintées sur rail et bras noirs. Position inchangée (cahier §8).

## 7. Plafond du poste

Photos [10] [01].

- Clair, même matière que les parois, une coque moulée avec de rares joints (joints longitudinaux à x ≈ ±12,5, a −148 à −142). Hauteur : `y = 32,65 − 0,0079 x² − 1,01 ((a + 135,8)/2,97)²` (dernier terme pour a > −135,8), voir `A_LIRE.md`.
- **Aérateurs** ronds à rotule, anneau clair chromé, Ø environ 65 mm (E3) ; **haut-parleur** ovale perforé 160 × 105 mm à fleur ; creux de projecteur et de molette moulés **dans la couleur du plafond**.
- **Masques d'équipage** : creux noirs ovales derrière le montant, sous le plafond, deux de chaque côté, masque et tuyau dedans. La découpe commence 18 mm derrière la bande qui borde la porte.

## 8. Montant arrière du poste et arche vers la cabine

- Vu à travers la porte ([01], côté DROIT ; gauche supposé symétrique) : panneau clair lisse avec **deux joncs moulés verticaux** d'environ 6 mm de large, écartés d'environ 40 mm (E3), qui montent jusqu'au plafond.
- L'**arche** entre poste et cabine est une bande claire arrondie continue paroi → plafond ([13]). À l'arrière de la cabine, coupelles de filet à x ±13,5, y 26,6, a −239,4.

## 9. Cabine : panneaux de hublot, stores, bas de paroi, tablettes

Photos [11] [12] [13] [14].

**Haut de paroi et hublots** (960)
- Cuir clair lisse, **une pièce par baie**, joints fins devant et derrière l'issue et la porte.
- 7 hublots : centres F1 (a −160,2 ; y 20,8), F2 (−184,5 ; 20,0), F3 (−215,0 ; 19,2), R1 (−159,4 ; 20,7), R2 (−183,4 ; 20,0), R3 (−208,2 ; 19,6), R4 (−232,5 ; 19,0). Vitre 290 × 317 mm, visible 278 × 305 mm.
- **Ébrasement lisse** d'un seul tenant, coins très ronds, environ 45 mm de large vu de face (E5), retrait environ 30 mm [E] ; cordon de vitre clair/noir fin au fond.
- **Patte de teinte** noire en bas, au milieu, dans l'ébrasement : 98 × 59 mm, haut arrondi, « − ● ● ● ● ● + » et une touche CABIN (dessiner nos propres marques).
- **Stores : il n'y en a pas.** Vitres à teinte électrique ; éteint = 50 %, bleu (#173D60 à l'ombre, #2A63B6 au soleil).
- Sous les hublots : bouton **CLOSE DOOR** (paroi gauche, devant la porte de cabine ; demi-anneau d'environ 110 mm, bouton environ 45 mm, E5) et pastille ronde « défense de fumer » environ 35 mm.

**Ceinture et bas de paroi** (960)
- **Jonc plat carbone** (trame sous vernis) sur toute la longueur, élargi en tablette fixe.
- **Bas plus foncé**, panneaux de cuir cousus, accoudoir en coin à chaque place, creux à prise dessous. Lisière haut/bas : la même ligne doit se lire d'une pièce à l'autre.
- Moquette rase, joints au droit des rails.

**Tablettes et équipements** (mesures N960MR, ±20 mm)
- Tablette fixe côté table : 655 mm de long, 25 mm de large, 80 mm au renflement du gobelet ; a −219,6 à −193,8 ; y 9,0 à 9,7 ; bord x −21,5.
- Anneau porte-gobelet Ø 80 mm (x −21,05 ; y 9,45 ; a −208,3).
- Table ouverte 465 × 350/320 mm, deux battants ; panneau fermé 295 × 409 mm, pastille PUSH Ø 34 mm ; écran de confort 138 × 94 mm (x −22,7 ; y 13,4-17,1 ; a −199,75 à −194,3).
- **Contradiction à trancher** : la fiche fuselage met la tablette latérale à y 11,6 (bord |x| 19,7), la mesure N960MR à y 9,0-9,7 (bord x 21,5). Proposition : la mesure N960MR.

**Plafond de cabine** : panneau central 478 mm devant (x ±9,4 de a −171 à −184, ±9,0 à −217, ±8,4 à −231), un ruban lumineux de chaque côté ; bouches à liseuse Ø 98 mm ; plafonniers Ø 102 mm ; trappes à masques à fleur ([13]).

**Sièges** ([14] [13]) : cotes dans `faits_cabine.md` §1.3. Appuie-tête intégré 228 × 160 mm, empiècement central perforé en sablier (185 / 260 / 175 × 312 mm), ruban de couleur et surpiqûres sur les bourrelets, bretelle. Coussins pleins à plis nets, pas des boîtes arrondies.

## 10. Couleurs (palette `faits_cabine.md` §4.4)

| pièce | teinte | sRVB | rugosité [E] |
|---|---|---|---|
| haut de porte, montants, plafond, parois hautes, ébrasements | LIGHT SAND | #CDC1AD | 0,55 |
| bas de porte, bas de paroi, accoudoirs | BEIGE GRAY | #A59786 | 0,55 |
| jonc, tablettes, table | CARBON | #302F31 | vernis brillant |
| moquette | LIGHT BROWN | #6B5B4D | mat |
| métal brossé | BRUSHED STAINLESS | #929491 | métal |

Autres avions réels : haut blanc cassé et bas noir ou bleu nuit (F-HAHF, N960MR). Notre montage actuel est blanc-gris (photos `retours_copie5/16` à `21`) : **la teinte est au choix du coordinateur**, la forme n'en dépend pas.

## 11. Grain

Sur [01] à 3,7 px/mm, la garniture peinte du vrai 960 ne montre **aucun motif lisible** : au plus un grain sous le millimètre. À distance de pilote elle est lisse, avec des reflets continus. Cahier : motif d'environ 1 mm, force au plus la moitié de l'actuelle, **le même partout**. Seuls les cuirs cousus (accoudoirs, sièges) montrent un grain de près.

## 12. Ce que le TBM 930 du jeu enseigne (SIM : construction seulement)

`refonte/retours_copie5/22` à `28`, `cockpit_d/references_930/photos_utilisateur_2512/`.
- Porte, montant et plafond se lisent comme **une seule surface** ; un seul joint fin et régulier ; joint de vitre d'épaisseur constante.
- Porte ouverte : tranche plate à **découpes franches**, chaque crochet dans son logement, vis en relief, joint blanc continu.
- Gâches : platine dans un logement, 4 écrous, bec central réglable. Le vrai 960 a le même principe ([05] [06]) en **doré** : prendre le 960.
- Les pastilles et plaques sont à fleur, sans halo.
- Son marquage « HANDLE HERE » : l’utilisateur en veut un (26/12, 11 h 30), dessiné par nous ; ses autres textes : ne pas reprendre.

## 13. Inconnu, et choix proposé

| inconnu | choix proposé |
|---|---|
| jeu réel porte/entourage, porte fermée | cahier : 4 ± 0,5 mm, joint noir à 3 mm au plus |
| profil exact de la tranche et épaisseur | tranche plate 50 mm, arêtes au rayon 3 mm, portée par la même courbe que la baie |
| coin haut porte/plafond/montant, porte fermée, vu de dedans (aucune photo) | une courbe unique, jeu constant, sans bourrelet |
| voyants sur le 960 (places relevées sur 980) | places de la fiche porte, pastilles à fleur |
| cotes exactes des gâches, pênes, ferrure | valeurs des §3-4 |
| cordon vert, rondelle à picots | cordon fixe simple (ou absent si la course le fait traverser), rondelle plate sans détail |
| côté gauche derrière le pilote (joncs, masques) | symétrique du côté droit |
| fond de la poche et dessous de l'accoudoir porte fermée | surfaces simples, sombres |
| pas réel du grain | 1 mm, force moitié |
| fonction de la fente courbe de vitre | la modéliser en creux peu profond (5 mm), fond sombre |

## 14. Photos

Toutes sont des références de travail : ne pas les redistribuer ni les utiliser comme textures. Elles étaient déjà sur le disque (copies) ; aucune nouvelle photo n'a été rangée ici.

| n° | fichier `refs/…` | avion | adresse |
|---|---|---|---|
| 01 | `01_fhahf_porte_ouverte_tranche_cadre.jpg` (3374 × 5997) | 960 F-HAHF | https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2022/2206/2206p_turbine/2206t_tbm_03.jpg |
| 02 | `02_v0xp_garniture_arcs_accoudoir.png` | 960 (2025) | https://www.youtube.com/watch?v=V0XP2xJzegQ&t=2520s |
| 03 | `03_v0xp_porte_fermee_vitre_plaque.png` | 960 (2025) | https://www.youtube.com/watch?v=V0XP2xJzegQ&t=1211s |
| 04 | `04_n964bl_face_interieure_entiere.jpg` (image agrandie, floue) | 960 N964BL | https://d1vz9u29ljbvc9.cloudfront.net/46/46df/46dfc7e5-d5aa-4248-8ef5-db0fb23941df.jpg |
| 05 | `05_v0xp_gache_cadre_montant.png` | 960 (2025) | https://www.youtube.com/watch?v=V0XP2xJzegQ&t=2590s |
| 06 | `06_n279sf_gaches_montant.png` | 960 N279SF | https://www.youtube.com/watch?v=tayZ7J5hvlQ&t=346s |
| 07 | `07_v0xp_feuillure_avant_joint_cordon.png` | 960 (2025) | https://www.youtube.com/watch?v=V0XP2xJzegQ&t=2320s |
| 08 | `08_n279sf_porte_entiere_baie.png` | 960 N279SF | https://www.youtube.com/watch?v=tayZ7J5hvlQ&t=326s |
| 09 | `09_v0xp_montant_central_pare_soleil.png` | 960 (2025) | https://www.youtube.com/watch?v=V0XP2xJzegQ&t=2384s |
| 10 | `10_n960z_plafond_poste.png` | 960 N960Z | https://www.youtube.com/watch?v=2SUY8ULXEl0&t=300s |
| 11 | `11_n960mr_hublot_bas_de_paroi.jpg` | 960 N960MR | https://aircraftexchange.com/jet-aircraft-for-sale/details/9047/2022-daher-socata-tbm-960 |
| 12 | `12_n960mr_paroi_tablettes_table.jpg` | 960 N960MR | même annonce |
| 13 | `13_daher_cabine_london.jpg` | 960, guide Daher p. 11 | https://www.tbm.aero/medias_front/pages/0920442024_tbm_960_interior_guide.pdf |
| 14 | `14_fhahf_siege_dossier.jpg` | 960 F-HAHF, Matti Blume, CC BY-SA 4.0 | https://commons.wikimedia.org/wiki/File:EBACE_2023,_Le_Grand-Saconnex_(EB237654).jpg |
| 15 | `15_tbm900_reel_accoudoir_poche.jpg` | **900** | https://www.flyingmag.com/photo-gallery-photos-daher-socata-tbm-900/ (adresse de la galerie, déduite du nom du fichier) |

Autres utiles, en ligne : https://www.tbm.aero/medias_front/pages/tbm960/PILOT-DOOR.jpg (petite, chant de porte, poignée, sièges avant) ; manuel 960, figure 7.3.13 (`refs/pim960/pim960.pdf`, page pdf 660) ; figure 980 avec l'intérieur de la porte : https://www.tbm.aero/medias_front/documents/110923PIM-980.pdf page pdf 648 (ne l'emporte jamais sur une photo 960).
