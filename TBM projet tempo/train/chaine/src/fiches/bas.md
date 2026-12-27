# Module `bas` : collier tournant, compas, amortisseur, demi-fourche, essieu (atlas T). Cible 26 000 triangles, maximum 32 000

Groupes : TOURNANT (tourne avec la direction), COMPAS_HAUT, COMPAS_BAS, COULISSANT (monte et descend avec la roue).

## Pièces à faire
1. **BAS_TUBE_TOURNANT** (TOURNANT, niv 2) : tube intérieur 22554, r 1,33, de Y 14,0 à 29,70 (`K.TUBE_TOURNANT`), gris clair, deux bandes de bronze ; caché dans le corps, visible dans la vue éclatée. Creux (alésage r 1,02).
2. **BAS_COLLIER** (TOURNANT, `fonte`, `train_blanc`) : collier 22554 sous la jupe, Y 12,30 à 14,05, r 1,44 à 1,47, joint à la jupe par une bride r ≤ 1,95 cachée dans l'alésage. **À l'avant, patte large du compas supérieur** : axe X en `K.COMPAS_HAUT_T` = (Y 13,25 ; Z 2,15), alésage bagué d'acier, bouts à X ±1,86 ; clé centrale (index) entre deux fentes. Petit trou de patte à (±1,84 ; 12,47 ; 2,32).
   **BAS_INDEX** : bloc blanc X ±0,315, Z 2,36 à 2,95, Y 13,95 à 15,25, qui monte devant la jupe entre deux fentes remplies de mastic noir, dessus et haut de la face avant peints en rouge ; pointeur gris dessous avec boulon noyé de mastic.
   **BAS_JOINT_NOIR** (TOURNANT) : bague noire épaisse Y 12,02 à 12,30 autour du tube chromé (joint racleur).
3. **BAS_PISTON** (COULISSANT, `chrome`) : tube chromé r 0,925 de Y 8,1 à 19,3, très poli ; environ 2 in visibles entre le collier et la fourche.
4. **BAS_COMPAS_HAUT** (COMPAS_HAUT, `fonte`, blanc) : forgeage court et large : deux barils de pivot (Ø 0,9 environ, largeur totale 3,7), nervures latérales, bras qui convergent vers le genou `K.COMPAS_GENOU_T` = (Y 11,55 ; Z 7,16) ; largeur extérieure au pivot 3,78 ; petite oreille percée sous chaque pivot ; à l'apex, une chape LONGUE côté gauche et trois joints scellés de mastic noir côté droit.
5. **BAS_COMPAS_BAS** (COMPAS_BAS, `fonte`, blanc) : forgeage triangulaire en A, section en I, bords relevés, âme évidée, pavé rectangulaire en relief portant « AR77 » à l'envers, un petit trou dans l'âme (collier translucide côté droit) ; pieds en `K.COMPAS_BAS_T` = (Y 8,875 ; Z 2,47), largeur 3,8 à 3,95, pastilles ovales plates sur les pieds, axes creux dans des bagues d'acier. Entraxes : supérieur 5,29, inférieur 5,40.
6. **BAS_BOULONS_COMPAS** : pivot haut (TOURNANT), genou (COMPAS_HAUT) : boulon horizontal de X +1,28 à −0,86, écrou côté GAUCHE sous un gros cône de mastic noir ; pivot bas (COULISSANT). Trois objets, un par groupe.
7. **BAS_FOURCHE** (COULISSANT, `fonte`, blanc, 7 000 à 9 000 triangles) : **demi-fourche d'un seul côté, à GAUCHE de l'avion** (22590-000-02). Tête cylindrique Y 7,8 à 9,95, r 1,45, gros bourrelet en bas (r 1,6), entre les pieds du compas ; évidement ovale à l'avant contenant un boulon noyé de mastic et un petit raccord ; derrière, boulon à tête hexagonale dans un creux, en T (−0,4 ; 10,2 ; −1,4) ; dessous ouvert avec un anneau de mastic noir r 1,03 autour d'un bouchon clair. Coude lisse : point extérieur haut lu à (3,47 ; 8,79) ; bras tubulaire vertical Ø 1,83, axe X 3,75, de X 2,84 à 4,67 entre Y 5,2 et 1,3 ; en bas **moyeu cylindrique horizontal** le long de X, Ø 2,05, de X 2,75 à 4,95, bout extérieur creux Ø 0,95 (essieu tubulaire), méplat rectangulaire en relief devant, et gros boulon sombre à tête bombée vers l'AVANT près du bout, en (4,47 ; 0,04 ; 1,53).
   Texte vertical noir « 22590-000-02 » sur l'avant du bras (décor).
8. **BAS_ESSIEU** (COULISSANT) : essieu fixe r 0,625 en acier nu, entretoise dorée X 2,24 à 2,75 (r 1,0), écrou crénelé en aluminium et vis de blocage côté droit, capuchon à trou central X −2,45 à −1,90.
9. **BAS_TRESSE** : tresse de masse plate étamée : cosse sous l'écrou de l'index, derrière le compas supérieur, en diagonale devant le piston sous l'apex, collier blanc à travers le trou du compas inférieur, seconde cosse à l'écrou de la fenêtre de la tête de fourche. Coupée au genou : une partie COMPAS_HAUT ou TOURNANT, une partie COMPAS_BAS ou COULISSANT.
10. **BAS_FREINAGE** (niv 1) : fils à freiner, goupilles, graisseurs dorés, colliers translucides.
Décor « TIRE PRESSURE » : étiquette blanche 2,09:1, texte « NOSE LANDING GEAR – TIRE PRESSURE : 6,5 bar / 94 psi », sur le collier tournant, côté droit avant de l'avion, juste sous le compas supérieur.

## Règles
- Compas : la compression va de −5,0 (détendu) à +2,3 in (écrasé). Angles des branches de −5,0 à +2,3 : haut +40° à −19°, bas −34° à +7°. Vérifie que rien ne se traverse sur toute la course et pendant le braquage (±28°).
- La tête de fourche et les pieds du compas laissent passer le piston et ne touchent pas le collier quand l'amortisseur est écrasé de 2,3 in (Y du haut de tête : 9,95 + 2,3 = 12,25, juste sous la bague noire à 12,02 : la bague se loge autour du piston dans un lamage r 1,3 du dessus de la tête, profond de 0,35).
- Le pneu (r 6,94, X ±2,46) passe sous le coude : garde au moins 0,35 in.

## Photos à ouvrir
`W/train/vues/6prd11.jpg`, `7b222a.jpg`, `q49cpv.jpg`, `ia07gt.jpg`, `W/train/aopa/` (cadrages des compas et de la fourche), `W/bas/war_mid.jpg`, `war_leg.jpg`, `W/train/g3.jpg` à `g6.jpg`, `W/train/photos/h39atp.jpg`, `bjjwz7.jpg`, `wkh0qb.jpg`, `ru9pla.jpg` (TBM 850 4K), `dkcvzd.jpg` (arrière), `lbttg3.jpg`, `206jn0.jpg`, `kwzap8.jpg`, `ndnrym.jpg`, `sr47p4.jpg`, `gyf0g3.jpg` (vidéo de référence), `W/bas/tubes.jpg`, `m_tube.jpg`, `m_tube2.jpg`, `m_piston.jpg`, `tube_z.jpg`, `axle.jpg` (pièces démontées), `W/bas/atti_links.jpg`, `W/bas/zhahf.jpg`, `W/bas/z850.jpg`.
Comparer avec : `photos=7b222a,6prd11,q49cpv,ia07gt,gar_bas,gar_jambe,lksn93,ydy4d3`.
