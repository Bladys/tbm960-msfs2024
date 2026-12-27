# Fuselage : a appliquer quand les neuf auteurs auront fini (fichiers communs)
- cotes_fuselage.GOUVERNES tab_prof : + = bord de fuite vers le haut (meme sens que la gouverne a cabrer). Officiel : 15 deg pour cabrer (tab vers le bas = -15), 20 pour piquer (tab vers le haut = +20) -> (-15, 20) au lieu de (-20, 15).

- 15:03 : `surface_fuselage.py` corrigee (marche de 0,12 po a theta 74 deg derriere la couture du pare-brise, supprimee : passage doux entre 74 et 90 deg). `developpement.npz` refait. Les modules construits avant cette heure suivent l'ancienne surface (ecart 0,12 po au plus, y 3 a 10,4, a -105 a -156) : tout se recale a la construction suivante.

## (3) COFFRE (index 0 de wf_de9beb3a-37e ; 42 objets + 5 etiquettes, 49 893 triangles / 50 000, conforme)
- cotes_fuselage : contour "soute" -> [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)] (haut de la porte 1 a 1,4 in trop en arriere) et AXES PORTE_SOUTE -> ((24.763, 8.283, -79.0), (25.326, 7.805, -90.6), -112). Essaye jusqu'au bout par l'atelier (49 749 triangles, conforme ; contact charniere / caisse .04 in de soute .70 a 1).
- A_PAREFEU -75.8 semble .5 a .7 trop en arriere (rotule basse du verin a -75.6, etrier de la barre de remorquage a -76.7).
- surface_fuselage : peau ~2 in trop etroite en haut a la hauteur de la porte ; joint capot / fuselage incline (+.65 en haut) : voir (5).
- Decouper CAPOT_INF avec pieces_fus_coffre.GPU_TROU (50 points (x, y, a), x 17.15-22.32, y -23.15..-18.14, a -71.54..-67.06), puis construire coffre avec CAPOT_INF dans la scene (sinon le placard GPU n'est pas pose) ; peau avant coffre (hauteur des vis lue sur PEAU_AV_V). Vis du capot lues a y -9.2, -17.3, -23.1.
- decors.py du capot : supprimer placard_externe (remplace par gpu_placard) et la plaque collee du modele.
- comportements_fus : ZONE_GPU "GPU_PORTE_MESH" -> "GPU_TRAPPE_MESH" (groupes GPU_TRAPPE, GPU_LOQUET, GPU_GACHETTE).
- exporter_fus : GPU_CABLE_PARC (groupe FUSELAGE) visible seulement parc branche et trappe ouverte (gpu >= .70) ; SOUTE_TABLETTE double face.
- Train : purge du ventre x 9.6, a -88.05 sur la photo (chez nous 11.0, -89.4) ; panneau du filtre 1,5 a 2,5 in plus en avant.
- Estime : interieur des loquets, forme des boites, role de la boite creme, pinces de barre, housses, "purgeur" (deux clips inventes), profondeur du logement GPU et prise du chargeur, trois etiquettes illisibles en tirets.

## (4) MONTANT CENTRAL DU PARE-BRISE deux fois trop large
- cotes_fuselage.PARE_BRISE : bord interieur a x 3.3 (bas) .. 3.6 (haut) -> x 1.55 (bas, y 19.5, a -96.2) .. 1.40 (haut, y 32.2, a -121.9). Garder bords exterieur, bas et haut. Mesures : video 3.2 in en bas, 2.7 en haut ; vue de dessus officielle 2.7-2.8 ; N90KJ 2.75.
- pieces_fus_vitrage suit par _pb() -> xm(a) ; fiche vitrage.md ligne 9 dit |x| < 3.3. Joint noir fin de chaque cote, bloc de raccordement pale avec une boucle de fil au pied de chaque cote, bande pale le long du bas de la vitre.
- Refaire vitrage + peau. Verifier la peau au pied du montant (triangles sur x = 0, a -92.62, -94.62, -95.4).

## (5) JOINT CAPOT / FUSELAGE INCLINE
- pieces_capot.sar(y) = max(69.40, 69.65 + .039 y) : bord avant de la peau a = -3.85 - sar(y) - jeu (a -73.25 sous y -6.4 ... -74.15 en haut). bord_transversal(a0) dans contour_panneau (pieces_fus_peau.py l. 51), F.STATIONS.
- Petite fleche jaune sur la peau du fuselage juste derriere le joint, des DEUX cotes (gauche x 25.46, y 3.7-4.18, a -73.65 ; droite y 3.7) puis la retirer de la peinture du capot.
- Rangee de vis autour du panneau derriere le joint (N961PG, F-HAHF, N90KJ) : panneau arrondi, ~7 vis par cote, s 71.5 a 85.

## (6) PETITS DEFAUTS VUS SUR L'ASSEMBLAGE DE 16 h
- bande blanche verticale parasite sur l'arete dorsale entre a -270 et -273 (decoration.py, zone "der") ; dents noires le long du joint capot / fuselage en haut ; coins de vitres polygonaux (vitrage) ; disque bleute translucide au bas de la vitre gauche ; ligne creme du pied du montant vers le flanc gauche ; degivreur du stabilisateur invisible de dessus ; logos TBM / 960 de la derive a dessiner.

## Escalier (rapport : journal wf_de9beb3a-37e, index 1, `pour_voisins`)
- Plancher en biais, à appliquer par `integre_fus.py` quand porte_cabine et cabine auront fini : `XB(a)` dans pieces_fus_porte_cabine.py (seuil, l.340-345) et plancher de pieces_fus_cabine.py l.547 (textes exacts dans le rapport ; essai : travail/escalier/essai_plancher.py).
- PP_GARNITURE_BAS : relever le bord bas de .08 pour x 23,0 à 23,6 et a −119,2 à −123,2 (MP_PALETTE et MP_PLATINE_VIS la touchent).
- L'export doit échantillonner toute la course pilote pour MP_HAUT et MP_BAS (ils bougent aussi pendant l'étape « porte ») : vérifier `cles()` dans articulation_fus / exporter_fus.
- Ne jamais relancer poser_mouv.py ni poser_pieces.py.

## Immatriculation dynamique (mesurée le 22/12 sur F-HAHF et N330KT, écart < .5 in entre les deux avions)
- Flanc arrière, derrière la porte de cabine, sur le noir : lettres de 12,0 in de haut (y 0,1 à 12,3), italiques, de a −250,0 (haut avant) / −247,5 (bas avant) à −307 / −299 (57 in de long). F-HAHF : rouge à liseré blanc ; N330KT, N960DH, N961PG : clair sur foncé.
- Pièce : IMMAT_G / IMMAT_D, une couche à .03 in au-dessus de la peau, a −246 à −308, y −1,55 à 13,95 (rapport 4:1), UV 0–1 pleine, sens de lecture de gauche à droite de chaque côté. Matière décal « Registration_Number », blanc, rugosité .1. panel.cfg : [VPainting01] size_mm = 2048,512 / texture = Registration_Number / location = exterior / painting00 = Registration/Registration.html?font_color=white, 0, 0, 2048, 512.
- Ne pas recopier l'immatriculation d'un avion réel dans les aperçus.

## Équipements (rapport : journal wf_de9beb3a-37e, index 2, `pour_voisins`)
- Reprendre ENSEMBLE pieces_, trous_ et dessins_fus_equipements.py (trou RAM AIR déplacé en -7,15 ; -90,6) et régénérer les 13 étiquettes.
- Peau : `contour_panneau`, h = _pas_a(a1, a0, [float(S.a_couture(0.0))] if troncon == "AV" else [], 2.8) → supprime la lame verticale (dents noires) au pli a -94,60.
- Surface S : toit trop bas (à ajouter à S.toit(0,a)) : 0 à a -150 ; 0 à .1 à -162 ; .3 à .45 à -188 ; .4 à -213 ; .35 à -227. Ventre : à x ±11,6 et a -112, S -25,79 contre -25,35 mesuré.
- Joint du cône de queue mesuré -365,1 à -367,9 contre A_QUEUE -363,6. Hublot R3 plutôt vers -207,3.
- Capot : bande centrale 8,3 à 8,6 po au joint arrière contre 6,7 (X_BANDE 3,35) sur N330KT et F-HAHF : à vérifier.
- Finition « mastic gris » absente (126 finitions déjà : pas de place).
- 00:11 : surface du pare-brise adoucie autour de ses coins mesures (lisser_verriere.py, integree) ; verre des rendus corrige (Fresnel sur la face exterieure seulement).

## Retouches vues sur le premier fuselage texture (a verifier sur la construction finale)
- filet vert pale au bord bas de la porte de cabine, au-dessus du raccord d'aile (f14) : tranche d'une piece en primaire vert ; la peindre comme l'exterieur.
- lignes de livree en escalier : seulement a cause des textures d'essai a 2048.
- images finales : rendre_fus.py ... ciel=uni (pas d'immeubles dans les reflets).
- controler : boudin degivreur de derive (pointille de loin), harnais sur la banquette (f07), antenne sous le ventre.

## Karman (index 3), rendu a 00 h 14
- conforme, 44 646 triangles ; repasser collisions_fus.py etats=cabine module=karman avec la version finale de porte_cabine.
- verifier que ses normales propres (carenages) restent intactes dans la construction complete et aux niveaux de detail.
- a dire : interieur de la nervure, tuyaux et baie a oxygene en grande partie estimes ; hauteur du pli arriere a .3-.5 po pres ; trappe rectangulaire TBM 700 volontairement absente (remplacee par le coin de porte sur le 960).
- remarque R1/R2 : sur N961PG, les hublots droits paraissent .8 a 1.1 po plus en avant que les gauches (calage ?), non applique.
