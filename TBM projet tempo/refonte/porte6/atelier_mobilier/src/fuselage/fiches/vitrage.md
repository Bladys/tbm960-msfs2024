# Module `vitrage` : pare-brise, glaces latérales, hublots, issue de secours. Cible 26 000 triangles, maximum 30 000

Atlas : glaces `V` (objets séparés, finition `vitre` pour le poste, `vitre_cabine` pour les hublots) ; joints, cadres et vis dans l'atlas de la zone (`A` devant a −170, `B` derrière, `D` pour ce qui bouge avec une porte ou l'issue) ; habillage intérieur `C`.
Rapports : `faits_photos.txt`, `faits_structure.txt` (pare-brise, glaces, hublots, issue : cherche « window », « windshield », « exit »), `faits_trappes.txt` (issue de secours : « Emergency exit »), `faits_videos.txt`, `faits_manuel.txt` (placards 24 et 25), `faits_simulateur.txt` (règles des vitres).

## 1. Pare-brise (groupe FUSELAGE)
- Deux glaces **galbées, qui suivent la surface de référence S** (vérifié : écart médian 0,1 in ; elles ne sont PAS planes). Contour `F.contour("pare_brise_g")` et `_d` ; trou de la peau `F.trou(...)`. Glace : un verre fermé de 0,45 in d'épaisseur, face extérieure à d = −0,02, bord à `F.contour(nom, −0,12)`.
- **Joint noir** affleurant tout autour entre la peau et le verre (0,15 in visible), puis liseré intérieur.
- Montant central : la peau existe entre les deux glaces (|x| < 3,3) ; vérifie sur `aopa960_02`, `kt_av` et `hf_av` son aspect (rangées de vis, couvre-joint) et ajoute ce qui manque, dehors et dedans (habillage intérieur du montant).
- **Cadre vissé** : une rangée de vis affleurantes juste au-dessus du joint de tôle inférieur, du milieu jusqu'au V (pas 1,3 à 1,4 in) ; d'autres vis dans le triangle près du V ; une rangée au-dessus des glaces, de (−0,7 ; 33,2 ; −125,4) à (12,8 ; 31,9 ; −127,3). Relève-les sur `kt_av`, `kt_pilote`, `hf_av`, `pg_vitre` (dossier `W/fuselage/pointage/vues/pb1.png` : agrandissement). Symétriques à droite.
- Joints de tôle du cadre (à mettre dans `LIGNES`, x > 0 puis symétrique) : V bas en (25,1 ; 9,3 ; −106,7) ; branche vers la porte (25,53 ; 13,46 ; −111,89) → (25,81 ; 11,64 ; −109,03) → V ; joint secondaire (24,91 ; 15,31 ; −107,83) → (25,58 ; 13,0 ; −108,11) → (25,81 ; 11,64 ; −109,03) ; joint haut (13,8 ; 31,8 ; −128,3) → (17,7 ; 30,3 ; −131,5) → (19,0 ; 29,6 ; −133,5) → (20,1 ; 28,4 ; −133,4) ; coin (17,7 ; 30,3 ; −131,5) → (18,7 ; 29,0 ; −129,5) → (18,6 ; 28,9 ; −128,9). La couture basse suit `S.a_couture(th)`. Un filet de mastic crème la borde.
- Dégivrage électrique : bande pâle droite sur les 40 % intérieurs du bord bas du verre gauche et droit, petit bornier pâle près du montant, fils.
- Dedans : encadrement crème des glaces et du montant (d −0,5 à −1,6), haut de casquette laissé au module `cabine`.

## 2. Glace latérale droite `vitre_droite` (groupe FUSELAGE)
- Même construction. **Cadre vissé** très visible : double rangée de vis en haut et à l'arrière ; joint arrière à a −146,3 (y 13,5) … −146,9 (y 28,9), joint transversal haut à a −135,8, joint du coin avant bas (−25,53 ; 13,41 ; −112,38) → (−26,07 ; 8,06 ; −116,07). Photos : `pg_vitre`, `W/fuselage/pointage/vues/r2.png`. Bord noir peint autour du verre sur certains avions : c'est la peinture, ne le modélise pas.

## 3. Glace de la porte pilote `vitre_pilote` (groupe PORTE_PILOTE, atlas V et D)
- La tôle de porte a le trou `F.trou("vitre_pilote")`. Toi : verre, joint noir, bordure noire extérieure avec petites fixations affleurantes tout autour au pas régulier (`hf_pilote`, `kt_pilote`), encadrement intérieur avec collerette. Le rail et les volets éventuels : voir photos intérieures.

## 4. Hublots F1 F2 (FUSELAGE), F3 (PORTE_CABINE), R1 R3 R4 (FUSELAGE), R2 (ISSUE)
- Même forme partout (`F.contour`), 10,7 × 12,6 in, inclinée de 1,2°. Vitre extérieure bombée (d −0,03), joint noir, vitre intérieure à d ≈ −2,2, embrasure évasée claire, encadrement intérieur avec collerette (contrat, section 7), petit pavé tactile noir au bas (vitres à opacité réglable). Vue extérieure : `hf_hublots`, `kt_hublots`, `pg_hublots` ; vue intérieure : `W/fuselage/recherche/photos/vues/guide_cabine.jpg`, `guide_interieur_*.png`.
- La garniture des portes et de la cabine est coupée à `F.contour(nom, +0,8)` : ta collerette la recouvre.

## 5. Issue de secours (groupe ISSUE, plus ISSUE_POIGNEE_…), côté droit
- Panneau bouchon : tôle `F.panneau("issue")` avec la vitre R2, structure (raidisseurs, bord noir), garniture intérieure claire, joint, cadre fixe avec feuillure et collerette, deux ferrures à axe en haut du cadre intérieur, deux petits crochets en bas.
- Dehors : poignée à bande rouge en haut, a −181,4 à −184,4, y 30,7, x −17,7 ; trou pour le doigt en (−19,38 ; 29,11 ; −182,89) ; placard 25. Dedans : poignée sous capot, placard 24. Textes : manuel pages pdf 82 à 92 et `faits_manuel.txt`.
- Manœuvre officielle : lever la poignée, tirer le panneau vers l'intérieur (il bascule par le haut), puis le jeter dehors. Mouvement `issue` : `F.ETAPES["issue"]` : poignée ; bascule vers l'intérieur d'environ 25° autour de la ligne des crochets du bas ; puis le panneau entre dans la cabine (translation de 14 in environ vers l'intérieur) sans traverser la peau ni le cadre.

## Photos à ouvrir
`W/fuselage/vues_fus/` : hf_av, kt_av, kt_pilote, hf_pilote, hf_hublots, kt_hublots, pg_vitre, pg_hublots, oe_toit. `W/fuselage/recherche/structure/img/` : aopa_960_01.jpg, aopa_960_02.jpg, aopa_980_3.jpg, z980_vitre.png, hls_planche.png, alamy_planche.png, usine_fuselage.png, ab_issue.png. `W/fuselage/recherche/photos/vues/` : a960_roof.jpg, a980_nez.jpg, guide_cabine.jpg, guide_interieur_1.png à _51.png (planche `guide_planche.jpg`). `W/fuselage/recherche/trappes/ph/` : lc_pg_exit.png, lc_hf_exit.png, hahf_exit.jpg, hahf_exit_handle.jpg, eb653_exit.jpg, bas11_exit.jpg, bas18_exit.jpg, g_pg_top.jpg.
Comparer avec : `photos=hf_av,kt_av,kt_pilote,pg_vitre,pg_hublots,hf_hublots`.
