# Journal condensé de la session coupée, module « reunion »

Heures en temps universel (ajouter 1 h). Les images vues ne sont pas reprises ici ; celles qui ont été fabriquées sont dans le dossier de travail du module.

## Début (résumé)
**10:35** Je commence par lire les documents dans l'ordre demandé.
- 10:35 lit `CONTRAT.md`
- 10:35 lit `CAHIER.md`
- 10:35 lit `cotes_gpu.py`
- 10:35 lit `famille.py`
- 10:35 **Lister les fiches et les dossiers de l'atelier**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/:
    total 124
    drwxr-xr-x 1 Rays 197121 0 Dec 23 10:16 .
    drwxr-xr-x 1 Rays 197121  […] c 23 10:02 marquages.md
    -rw-r--r-- 1 Rays 197121 3103 Dec 23 10:02 pupitre.md
- 10:35 **Lire les six fiches de modules**
  → =================== cable
    # Module `cable` (préfixe `CABLE_`, `FICHE_`, atlas `U`) : câble rangé, câble branché, fiche. Maximum 11 000 triangles
    
    Faits à […] groupe `SECTIONNEUR`, 90°).
    `FEUX` : écran (`ecran`), bouton vert (`voyant`).
- 10:35 **Lire l'environnement et lister les outils communs**
  → # a lire au debut de chaque commande bash : . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu (ou aile)
    export FAM […] 7121 0 Dec 23 11:13 marquages
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:07 pupitre
**10:35** Je lis maintenant les outils communs que je vais utiliser.
- 10:35 **Lire les outils de construction et de contrôle**
  → =================== chemin.py
    # -*- coding: utf-8 -*-
    """Chemins de l'atelier : le dossier de la famille de pieces (variable d'environnement FAMILLE : gp […]  :", "aucun contact" if not vus else "%d couple(s) en contact" % len(vus))
    
    4
- 10:35 **Lire les outils de rendu et de mouvement**
  → <persisted-output>
    Output too large (38.2KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] os.path.dirname(ICI); os.makedirs(OUT, exist_ok=True)
    ...
    </persisted-output>
- 10:35 lit `voir.py`
- 10:35 lit `mouvement.py`
- 10:35 lit `articulation.py`
- 10:35 lit `finitions.py`
**10:35** Je regarde maintenant les planches de référence.
- 10:35 lit `A_chariot.png`
- 10:35 lit `C_vues.png`
- 10:35 **Lister les planches de référence**
  → /h/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/groupe_de_parc/:
    total 29900
    drwxr-xr-x 1 Rays 197121 0 Dec 23 09:28 .
    drwxr-xr-x 1 Rays 197121 0 Dec […] _Roue.png
    -rw-r--r-- 1 Rays 197121 1373699 Dec 23 08:50 06_Logo_Raystudio.png
- 10:35 **Sauvegarder les fichiers des modules et mesurer les images de référence**
  → 01_Avant.png (3840, 2160) RGB
    02_Gauche.png (3840, 2160) RGB
    03_Droite.png (3840, 2160) RGB
    04_Arriere.png (3840, 2160) RGB
    05_Dessus.png (3840, 2160 […] N/A 2220 C+G ....0.4402.72\msedgewebview2.exe N/A |
    Wed Dec 23 11:35:43 2026
**10:35** La sauvegarde est faite. Je lance la construction de tout en parallèle pendant que je continue à lire les références.
- 10:35 **Construire les six modules puis l'ensemble brut**
  → Command running in background with ID: buclhu15n. Output is being written to: C:\Users\Rays\AppData\Local\Temp\claude\8a4345dc8b7c3e2e\ad593b84-57c0-4319 […] changes made by the backgrounded command do not apply to subsequent commands.
- 10:35 lit `planche_B_blanche_2060.png`
- 10:35 lit `planche_C_sombre_2050.png`
- 10:35 lit `planche_A_photo.png`
**10:35** Les planches sont claires. Je lis les faits mesurés, puis les sources des modules.
- 10:35 **Lire les faits A, B et C du groupe de parc**
  → <persisted-output>
    Output too large (42.3KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] n pixel measurement on sheet B | confidence: estimate
    ...
    </persisted-output>
- 10:35 lit `pieces_gpu_caisse.py`
- 10:35 lit `pieces_gpu_caisse.py` (323…)
- 10:35 lit `buypp12ml.txt`
- 10:35 **Voir l'avancement de la construction**
  → a construire : ['caisse', 'chassis', 'pupitre', 'interieur', 'cable', 'marquages'] ; repris : []
    caisse range en 5 s : module caisse 44 objets 21966 tri […]  0.5 s
    pupitre range en 5 s : module pupitre 36 objets 18816 triangles 0.2 s
- 10:35 lit `pieces_gpu_pupitre.py`
- 10:35 **Voir l'avancement de la construction**
  → a construire : ['caisse', 'chassis', 'pupitre', 'interieur', 'cable', 'marquages'] ; repris : []
    caisse range en 5 s : module caisse 44 objets 21966 tri […] ays 197121 0 Dec 23 11:35 rendus
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:35 vues
- 10:36 **Lire la source du module châssis**
  → <persisted-output>
    Output too large (53.9KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] es (s, h, lat) -> pouces dans le repère du chariot"""
    ...
    </persisted-output>
- 10:36 **Lire les mouvements des modules**
  → === mouv_gpu_caisse.py
    # -*- coding: utf-8 -*-
    """Mouvement du verrou de la porte gauche : la palette bascule, le haut vers l'extérieur, pendant que la c […] érin %.0f mm" % (v, 25.4 * np.linalg.norm(bout_porte(dict(porte=v)) - FIXE)))
- 10:36 lit `pieces_gpu_chassis.py`
- 10:36 **Voir l'avancement de la construction**
  → a construire : ['caisse', 'chassis', 'pupitre', 'interieur', 'cable', 'marquages'] ; repris : []
    caisse range en 5 s : module caisse 44 objets 21966 tri […] gles 0.0 s
    cable range en 9 s : module cable 21 objets 10916 triangles 4.5 s
- 10:36 lit `pieces_gpu_chassis.py` (260…)
- 10:36 **Voir l'avancement de la construction**
  → decor gpu_levage_avg relief 0.000 in hauteur 0.12
     decor gpu_levage_arg relief 0.151 in hauteur 0.01
     decor gpu_levage_avd relief 0.000 in hauteur 0.12
      […] ays 197121 0 Dec 23 11:35 rendus
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:35 vues
**10:36** L'ensemble est construit (96 780 triangles). Je lance le contrôle, les mouvements et les collisions.
- 10:36 **Contrôler le maillage, les mouvements et les collisions de l'ensemble**
  → 19 groupes ; tous a l'identite au repos
    chaine CABLE 20 os, ecart au repos 0.0000
    VERIN_TIGE pere PORTE porte
    VENTILO_G pere CHARIOT ventilo
    VENTILO_ […] e 0.20, porte 0.30, porte 0.40
    RESULTAT : 9 couple(s) en contact
    Blender quit
- 10:36 **Comparer les pièces fixes de modules différents**
  → CONTACT CAISSE_VIS INT_APPAREILLAGE 11.94 in a porte 0.00 en (6.2, 43.3, -47.8) dans 1 etat(s) : porte 0.00
    CONTACT CHASSIS_ESSIEU_AV ROUE_AV_G_PAVES 5.3 […] ) dans 1 etat(s) : porte 0.00
    RESULTAT : 25 couple(s) en contact
    Blender quit
- 10:36 **Rendre les vues droites de l'ensemble**
  → RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t0\G.png
    RENDU C:/Users/Rays/AppData/Local/Temp/ […] 26642/scratchpad/atelier/travail/gpu/reunion/vues/t0\DESSOUS.png
    Blender quit
- 10:37 lit `G.png`
- 10:37 lit `D.png`
- 10:37 lit `AV.png`
- 10:37 lit `AR.png`
- 10:37 lit `DESSUS.png`
- 10:37 lit `DESSOUS.png`
**10:37** La base est bonne. Avant de juger les écarts, je regarde les outils de comparaison laissés par les auteurs (caméra calée sur la planche A) et le reste des sources.
- 10:37 **Repérer les scripts et calages des auteurs**
  → === caisse
    caisse/atlas.txt
    caisse/cale_A.py
    caisse/coll1.txt
    caisse/coll2.txt
    caisse/compte.py
    caisse/debug.py
    caisse/decors.json
    caisse/face.py
    caisse/ […] perpose.py
    marquages/outils/superpose_vue.py
    marquages/outils/verifie_pose.py
- 10:37 **Lire le module câble**
  → <persisted-output>
    Output too large (46.1KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc […] e-câbles, en pouces (238,8 mm ; norme : 184 à 241 mm)
    ...
    </persisted-output>
- 10:37 lit `mouv_gpu_cable.py`
- 10:37 lit `pieces_gpu_cable.py`
- 10:37 **Lire les calages de caméra des auteurs**
  → == caisse/cale_A.py
    # -*- coding: utf-8 -*-
    """Calage d'une camera sur la planche A : points releves en pixels (planche 1536 x 1024) <-> points du chario […] , 45); rend(os.path.join(OUT, Q.get("nom", "A") + ".png"), W, int(W * h / w))
- 10:37 **Relancer le calage de caméra sur la planche A**
  → mode k rms 8.70 px f 4211 k 0.868
     camera (pouces H) [229.9 38.7 220.4]
     couture_marche_ext 4.8 -1.7
     couture_marche_int 3.5 -3.6
     grille_hg 13.3 -2. […] e.png
    planche1.png
    planche2.png
    planche_gris.png
    r_ar.png
    r_ar34.png
    r_av.png
- 10:37 lit `compare_A_ens.png`
- 10:38 lit `A_cote_a_cote.png`
- 10:38 lit `compare_A.png`
**10:39** Les outils des auteurs existent. Je vérifie le sens des faces sur tous les modules (seul le châssis l'avait été) et je rends une première série de vues générales et de détails.
- 10:39 **Lire les contrôles maison des auteurs**
  → """sens des faces des maillages ouverts (pavés, vis, nid d'abeilles, diodes) : chaque morceau doit tourner ses faces vers le dehors, vu du milieu de son  […] und(float(e), 2), round(float(v), 2), n) for n, (e, v) in pire.items()))[:8])
- 10:39 **Rendre les vues générales de l'ensemble initial**
  → RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t0\PHOTO.png
    RENDU C:/Users/Rays/AppData/Local/T […] 9026642/scratchpad/atelier/travail/gpu/reunion/vues/t0/b\AVG.png
    Blender quit
**10:41** Les vues générales sont rendues. Je les regarde une par une.
- 10:41 lit `PHOTO.png`
- 10:41 lit `PHOTO.png`
- 10:41 lit `PUPITRE.png`
- 10:41 lit `INTERIEUR.png`
- 10:41 lit `ARG.png`
- 10:41 lit `ARD.png`
**10:41** L'ensemble est déjà proche des planches. Je relis le contrat et le cahier pour garder leurs règles exactes sous les yeux avant de modifier quoi que ce soit.
- 10:41 **Relire le contrat de travail**
  → # Contrat commun des auteurs de pièces (atelier 2 : groupe de parc, puis ailes)
    
    But général : des modèles 3D pour Microsoft Flight Simulator 2024 et pou […] changer. Ne déclare « conforme » que ce que `controle.py` a vraiment accepté.
- 10:41 **Relire le cahier du groupe de parc**
  → # Groupe de parc « Raystudio GPU TBM SERIES » : cahier de la famille `gpu`
    
    La demande, mot pour mot : « modélise le Ground power unit qui sera relié a l […] ssis 30 000, pupitre 19 000, interieur 15 000, cable 11 000, marquages 1 500.
- 10:41 **Relire les cotes et la famille**
  → # -*- coding: utf-8 -*-
    """Cotes communes du groupe de parc Raystudio « GPU TBM SERIES » (projet de l'utilisateur, planches A, B, C). Mesures des planche […] gpu_carte": .01, "gpu_barre": .02, "gpu_tole_int": .025, "gpu_bobinage": .02}
**10:41** Je reprends la comparaison précise. D'abord les planches de référence elles-mêmes, en grand, pour juger avec l'œil frais.
- 10:41 lit `A_chariot.png`
- 10:41 lit `planche_B_blanche_2060.png`
- 10:41 lit `planche_C_sombre_2050.png`
- 10:42 **Relire l'outil de rendu et les outils de calage**
  → # -*- coding: utf-8 -*-
    """Images de controle d'une famille de pieces, dans n'importe quel etat, vues libres ou cameras calees sur des photos.
    blender -- […] 1.0.json
    camera_A_libre.json
    coupe.py
    coupe2.py
    coupe3.py
    coupe4.py
    mesure.py
- 10:42 **Vérifier la taille des vues 4K de la planche B**
  → 01_Avant (3840, 2160) RGB (0, 0, 3840, 2160)
    02_Gauche (3840, 2160) RGB (0, 0, 3840, 2160)
    03_Droite (3840, 2160) RGB (0, 0, 3840, 2160)
    04_Arriere (3 […] , 2160) RGB (0, 0, 3840, 2160)
    05_Dessus (3840, 2160) RGB (0, 0, 3840, 2160)
- 10:42 **Retrouver le cadrage des vues 4K dans la planche B**
  → 01_Avant correlation 0.542, 10.000 px par px, origine planche x 995.0 y 129.0
    02_Gauche correlation 0.629, 6.300 px par px, origine planche x 168.0 y 13 […] _Dessus correlation 0.395, 12.600 px par px, origine planche x 1031.0 y 777.0
- 10:42 lit `01_Avant.png`
- 10:42 lit `04_Arriere.png`
- 10:42 lit `02_Gauche.png`
- 10:45 **Recaler les vues 4K en ne gardant que la partie dessinée**
  → 01_Avant boite dessinee (np.int64(1265), np.int64(100), np.int64(2574), np.int64(2060)) correlation 0.988, 6.100 px par px, origine planche x 44.0 y 136. […] t64(2060)) correlation 0.999, 4.600 px par px, origine planche x 1292.0 y 9.0
- 10:48 **Relire les faits A et B (échelles et formes)**
  → == facts (144)
    topic: A01 Design / files and real resolution | fact: The person's own cart design. Three concept sheets of 1536x1024 px: A = photo-like s […] pliesTo: Raystudio GPU design | source: Sheets A and C | confidence: official
- 10:48 **Relire les faits C à G**
  → <persisted-output>
    Output too large (64KB). Full output saved to: C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\ […] erial tables of sheets B and C | confidence: official
    ...
    </persisted-output>
- 10:48 **Rendre les vues droites et les comparer à la planche B**
  → RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t0\G.png
    RENDU C:/Users/Rays/AppData/Local/Temp/ […] 1500, 3600)
    cmp AVX (1500, 3600)
    cmp ARX (1500, 3600)
    cmp DSX (2700, 1395)
- 10:49 lit `cmp_G.png`
- 10:49 lit `cmp_AVX.png`
- 10:49 lit `cmp_ARX.png`
- 10:49 lit `cmp_DSX.png`
- 10:49 lit `cmp_D.png`
- 10:50 **Rendre sous la caméra de la planche A et préparer les côte à côte**
  → cmp D (1500, 3600)
    RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t0\camA.png
    (3050, 1600)
- 10:50 lit `cA_tout.png`
- 10:50 lit `cmp_D.png`
**10:51** Les silhouettes tombent juste. Je zoome maintenant région par région sous la caméra de la planche A.
- 10:51 **Découper et agrandir des zones de la planche A**
  → a_pupitre (1386, 1056)
    a_sortie (1248, 1104)
    a_feu (1428, 966)
    a_coin (1364, 1012)
    a_bas (1407, 1008)
- 10:51 lit `a_pupitre.png`
- 10:51 lit `a_sortie.png`
- 10:51 lit `a_feu.png`
- 10:52 lit `a_coin.png`
- 10:52 lit `a_bas.png`
**10:52** Les détails de la planche A sont clairs. Je regarde les mêmes zones dans notre rendu, à la même échelle.
- 10:52 **Rendre les gros plans sous la caméra de A**
  → RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t0\z_pup.png
    RENDU C:/Users/Rays/AppData/Local/T […] aude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t0\z_coin.png
- 10:52 lit `z_pup.png`
- 10:52 lit `z_sor.png`
- 10:52 lit `z_feu.png`
- 10:52 lit `z_coin.png`
**10:53** Très bon niveau déjà. Je regarde maintenant les autres zones de près : flanc droit, pieds de montants, arrière, toit, dessous, roues, intérieur.
- 10:54 **Rendre sept gros plans de l'ensemble initial**
  → RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t0\d_trappe.png
    RENDU C:/Users/Rays/AppData/Loca […] e/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t0\d_roue_ar.png
- 10:54 lit `d_trappe.png`
- 10:54 lit `d_pied_g.png`
- 10:54 lit `d_face.png`
- 10:54 lit `d_toit.png`
- 10:54 lit `d_ar.png`
- 10:54 lit `d_dessous.png`
- 10:54 lit `d_roue_ar.png`
**10:55** Le niveau de détail est bon ; je note les défauts réels. Je lis les deux sources que je n'ai pas encore vues avant de corriger.
- 10:55 lit `pieces_gpu_interieur.py`
- 10:55 lit `pieces_gpu_marquages.py`
- 10:55 lit `pieces_gpu_interieur.py` (327…)
- 10:55 **Contrôler le sens des faces de tous les modules**
  → CAISSE_COIN_ARD FERMEE coque de 235 faces, volume 2.71e+05, aretes incoherentes 28, centre s 1787 z 1436 lat -308
    CAISSE_COIN_ARG FERMEE coque de 235 fac […] 4 lat 286
    SENS : 697 coques fermees, 1546 ouvertes, 6 a regarder
    Blender quit
- 10:56 **Localiser les arêtes incohérentes des coins de levage**
  → CAISSE_COIN_AVG tel quel sommets 280 aretes incoherentes 14 bords 0 plus de 2 faces 0
     [ 323.68 476.73 1390.01] [ 323.68 444.8 1388.87] [[1.0, -0.0, 0.0] […] , 0.2800000011920929, 0.6499999761581421], [-1.0, -0.0, -0.0]] [75.37, 34.73]
**10:56** Le contrôle du sens des faces révèle un vrai petit défaut : au pied des quatre anneaux de levage, le trou descend plus bas que la base et des faces se replient. Je regarde le code correspondant.
- 10:56 lit `pieces_gpu_caisse.py`
- 10:56 lit `pieces_gpu_caisse.py` (322…)
**10:57** Je relis maintenant en entier le module du câble, qui demande la plus grosse correction.
- 10:57 lit `mouv_gpu_cable.py`
- 10:57 lit `pieces_gpu_cable.py`
- 10:57 **Relire l'outil qui trace le câble rangé**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/cable:
    total 12762
    drwxr-xr-x 1 Rays 197121 0 Dec 23 11:33 .
    drwxr- […] .array([0, 9.4, 0]), (0, 120, 0))], k=16, x=(-18, 20), a=(-3, 11), y=(0, 42))
**11:00** Je regarde d'abord les images de référence de la sortie de câble et l'état actuel des crochets, pour décider de la correction du câble.
- 11:00 lit `a_sortie.png`
- 11:00 lit `PUPITRE.png`
- 11:00 **Relire les cotes communes et lister les rendus du premier tour**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t0/: AR.png ARD.png ARG.png ARX.png AV.png AVD.png AVG […] , 896, DEMI)); print("bord bas de la porte ouverte (pouces)", np.round(P, 1))
- 11:02 **Relire les programmes qui calculent la forme du câble**
  → # -*- coding: utf-8 -*-
    """Equilibre d'un cable lourd et souple (tige elastique inextensible) pose sur le sol : flexion + poids + contact + frottement.  […] ([q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4], outline=col, width=2)
     im.save(f)
- 11:02 **Trouver qui se sert des cotes du câble et des crochets**
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/cotes_gpu.py:72:POIGNEES_AV = dict(l=83.0, h=(687.0, 971.0), lat=(205.0, 21 […] ctionneur principal", (0, 0, -9)); a("PUPITRE_SECTIONNEUR", m, "Manette rouge
- 11:03 **Relire le début du module du pupitre**
  → # -*- coding: utf-8 -*-
    """Module « pupitre » du groupe de parc : façade noire, poche et face des commandes, commandes, poignées encastrées, sortie du câ […] la plaque des commandes ; au-dessus, un replat plus profond (planches A et B)
- 11:03 **Relire la sortie de câble, l'arceau et les brides**
  → r = G.SELECTEUR["d"] / 2 - 1.5; c = lambda e, z, w=1.3: dans(M_SEL, [((r - e - (w if i % 3 == 0 else 0)) * math.cos(math.pi * i / 24), (r - e - (w if i % […]  37.2, 0)], 40, fins=[PLAST] * 3 + ["gpu_rouge"] * 3 + [PLAST] * 5, seuil=30)
- 11:03 lit `cmp_AVX.png`
- 11:03 **Comparer le modèle du module du câble à la version actuelle**
  → --- 
    +++ 
    @@ -24 +24 @@
    -SORTIE_SOL, CAP_SOL = np.array([@E0@]), np.array([@TE@]) # fiche au sol : sortie des serre-câbles, direction du nez
    +SORTIE_ […] min(h), max(h), "%.1f" % k.max() if len(k) else "-", sorted(pire)[:2], cont))
- 11:04 **Recalculer la forme du câble au sol avec des brins plus gros**
  → 4 1
    pas des os 4.144, longueur du cable 236.2 in (6.00 m) + fiche
    trace 230.6, voulu 236.2
    branche : fin 0.000, rayon mini 13.4, bas 0.846, au sol de  […] ut a 46 in, brin le plus bas 0.011
    
    real 0m7.567s
    user 0m0.031s
    sys 0m0.047s
- 11:05 **Calculer la forme du câble rangé sur deux crochets écartés**
  → tronçon tracé 51.0, voulu 52
    tronçon tracé 83.9, voulu 80
    tronçon tracé 83.9, voulu 80
    tronçon tracé 20.9, voulu 24
    total 236
    11.1 s, dernier déplac […] 2, 30.2, 4.3], [-6.6, 29.2, 3.5])
    
    real 0m13.178s
    user 0m0.015s
    sys 0m0.031s
- 11:05 **Essayer des crochets à 172 mm de l'axe, barre abaissée**
  → tronçon tracé 48.5, voulu 52
    tronçon tracé 76.2, voulu 80
    tronçon tracé 76.2, voulu 80
    tronçon tracé 18.8, voulu 24
    total 236
    3.4 s, dernier déplace […] ], [-6.9, 13.2, 4.2])
     (1.22, 100, 18, [-6.9, 13.2, 4.2], [-7.6, 13.6, 3.0])
- 11:06 lit `essai_a.png`
- 11:06 **Régler les longueurs et la position de la fiche**
  → === 50,72,72,24 7.5 11.4,24.0,6.05 840 172.5
    3.0 s, dernier déplacement 0.0000 fin [11.4 24. 6.05] bas 12.46 haut 37.56 x -12.73 12.21 a max 6.05
    rayons  […] .2], [-4.7, 14.0, 4.2])
     (1.16, 89, 15, [-4.7, 14.0, 4.2], [-5.5, 14.7, 3.2])
- 11:06 lit `essai_b.png`
- 11:07 **Affiner la profondeur des tours et le bout du câble rangé**
  → === 50,72,72,22 7.5 10.8,22.8,6.25 840 172.5
    2.9 s, dernier déplacement 0.0000 fin [10.8 22.8 6.25] bas 12.56 haut 36.65 x -12.74 10.89 a max 6.25
    rayons […] .7], [-3.4, 13.9, 3.8])
     (1.34, 89, 14, [-3.4, 13.9, 3.8], [-3.9, 14.5, 2.7])
- 11:07 **Séparer le départ du câble et la première boucle**
  → === 50,72,72,22 7.5 10.8,22.8,6.25 838 172.5
    2.9 s, dernier déplacement 0.0000 fin [10.8 22.8 6.25] bas 12.47 haut 36.59 x -12.73 10.93 a max 6.25
    rayons […] 5], [-3.4, 14.1, 4.2])
     (1.74, 41, 112, [-8.4, 34.3, 2.5], [-8.5, 34.2, 4.2])
- 11:08 **Écrire le nouveau module de mouvement du câble**
  → 9525 9665
    2.9 s, dernier déplacement 0.0000 fin [10.8 22.8 6.28] bas 12.47 haut 36.59 x -12.73 10.93 a max 6.28
    rayons mini [(4.6, [-8.4, 34.3, 6.0]), ( […] fiche au sol : face avant [-128.8 1. -79.4] ; branchée [-132.62 33.92 -51.8 ]
- 11:08 **Relire l'usage de la construction et des outils de tubes**
  → # -*- coding: utf-8 -*-
    """Construit le fichier maitre d'une famille de pieces (variable FAMILLE), toutes les pieces dans l'etat de repos.
    blender --back […] ); bloc_, deb = 0, 0.0
     for i in range(m - 1):
     if L[i + 1] - deb > lg and i:
- 11:10 **Réécrire l'habillage du câble et construire le module seul**
  → 2.8 s, dernier déplacement 0.0000 fin [10.8 22.8 6.28] bas 12.52 haut 36.59 x -12.75 10.92 a max 6.28
    rayons mini [(4.5, [-8.4, 34.3, 6.0]), (4.8, [-8.5, […] cratchpad/atelier/travail/gpu/reunion/essai\cable.blend en 4.7 s
    Blender quit
- 11:10 **Relire les outils du module de la caisse**
  → for f in v.link_faces: n += f.normal * f.calc_area() * (60.0 if max(f.normal.dot(q) for q in N0) > .9995 else 1.0)
     vn.append(np.array(n.normalized()))
      […]  (_p[4][0], Z(1498), 8), (S_CAR0 + 22, Z_CAR, 0), (S_CAR0 + 11, _p[3][1], 0),
- 11:10 **Relire la suite du module de la caisse**
  → PORTE0 = [(_p[0][0], _p[0][1], 8), (_p[6][0], _p[6][1], 25), (_p[5][0], _p[5][1], 25), (_p[4][0], _p[4][1], 14), (_p[4][0], Z(1498), 8), (S_CAR0 + 22, Z_ […] "gabarit", p=H(sf, zc, D + 5), dir=(1, 0, 0), piece="CAISSE_FEU_COTE_DIODE"))
- 11:11 **Lister les fonctions du châssis et relire le mouvement du verrou**
  → 22:def H(s, h, lat):
    27:def V(ds, dh, dlat): return np.array([dlat, dh, -ds], float)
    28:def pm(P): return [(a / G.IN, b / G.IN) for a, b in P]
    29:def rep […]  M["PORTE"] @ G.matrice(AVANT, ARRIERE, ANGLE * G.lisse(e["porte"], 0, .12))}
- 11:11 lit `a_feu.png`
- 11:11 lit `z_feu.png`
- 11:11 **Lister les vues 4K et relire les feux avant**
  → /h/TBM 980/TBM 960/TBM projet tempo/gpu/archive/GPU-Raystudio/:
    01_Vues_4K
    02_Textures_4K
    03_Planches_originales
    04_Details_4K
    LISEZ-MOI.txt
    
    /h/TBM 980/ […] ===================================== jupes, catadioptres, boucles d'arrimage
- 11:11 **Préparer les détails 4K de la planche et relire les roues**
  → 05_Roue (3840, 2160)
    02_Connecteur (3840, 2160)
    03_Anneau_levage (3840, 2160)
    04_Grille (3840, 2160)
    01_Panneau_commande (3840, 2160)
    TRAITS = {"1": […] ================================================================== assemblage
- 11:12 lit `d4k_05_Roue.jpg`
- 11:12 lit `d4k_02_Connecteur.jpg`
- 11:12 lit `d4k_03_Anneau_levage.jpg`
- 11:12 **Appliquer les corrections de la caisse, du châssis et du pupitre**
  → pieces_gpu_caisse.py ok 3
    pieces_gpu_chassis.py ok 7
    pieces_gpu_pupitre.py ok 5
    24:TOLE, INOX, CU, SOMBRE = "gpu_tole_int", "visserie", "gpu_barre", " […]  47), (13, 0)], 20, "anodise_noir", ax(s, z, l)); nb = 7
     for i in range(nb):
- 11:12 **Reconstruire les cinq modules modifiés**
  → a construire : ['caisse', 'chassis', 'pupitre', 'interieur', 'cable'] ; repris : ['marquages']
    caisse range en 5 s : module caisse 44 objets 21990 trian […] gles 0.3 s
    cable range en 9 s : module cable 21 objets 10804 triangles 4.7 s
- 11:12 **Assembler et contrôler l'ensemble après les premières corrections**
  → module cable 21 objets 10804 triangles repris en 0.0 s
    module marquages 0 objets 0 triangles repris en 0.0 s
    triangles {'CHARIOT': 64604, 'PORTE': 3488,  […] e 0.20, porte 0.30, porte 0.40
    RESULTAT : 7 couple(s) en contact
    Blender quit
- 11:13 **Décaler les boucles vers l'avant, reconstruire et rendre**
  → 2.8 s, dernier déplacement 0.0000 fin [10.8 22.8 6.4] bas 12.52 haut 36.59 x -12.75 10.92 a max 6.4
    rayons mini [(4.5, [-8.4, 34.3, 6.1]), (4.8, [-8.5, 3 […] pad/atelier/travail/gpu/reunion/vues/t1\PUPITRE.png
    Blender quit
    Blender quit
- 11:14 lit `PHOTO.png`
- 11:14 lit `AVX.png`
- 11:14 **Rendre sous la caméra de la planche A et comparer**
  → Blender quit
    (3050, 1600)
    (3050, 1600)
- 11:14 lit `cA_tout.png`
- 11:15 **Regarder le coin avant droit et la position de la caméra calée**
  → {"f": 2401.7320774390478, "pos": [74.58411555062743, 43.357048647669686, 63.55517923582243], "lacet": -5.804919156010302, "tangage": 0.0938973636230462,  […] UT, Q.get("nom", "A") + ".png"), W, int(W * h / w))
    (1520, 1600) (1520, 1600)
- 11:15 lit `feu_droit.png`
- 11:16 **Agrandir le pare-chocs avant de la planche B avec une échelle**
  → (3840, 2160)
    1233.457694725812 1245.3224065665386 2597.0623052741876 1799.2867796018163
    (1364, 554)
    (1500, 609)
- 11:16 lit `b_pc_avant.png`
- 11:17 **Relire comment le pare-chocs avant est construit**
  → 169:COIN, H_COIN, L_BAS, BIS = 135.0, 436.0, 362.0, 26.0 # pan coupé, bas des coins, demi-largeur de la partie basse, biseau du dessus : relevés, voir l' […] i % 2 else l), e), (3 + i + (h if i % 2 else l), 0)] for i in range(4)], fin)
- 11:17 **Regarder la caméra calée sur le pare-chocs**
  → # Cale une camera sans roulis (point principal au centre) sur la planche A, d'apres des points du bas du chariot. Rend centre, dir, large, focale pour vo […] 4 else .8; paire(r, ren, (0, 0, L, Hh), z, R + "vues/cmp_%s.png" % quoi, 1.6)
- 11:17 **Relancer le calage du pare-chocs sur la planche A**
  → az 50.1 el 6.9 dist 141897 f 1575059 px cout 454.8
    jupe bas av 0.9 4.9
    jupe chanfrein haut -4.7 8.3
    jupe biseau bas av -7.2 0.2
    jupe bas ar 31.3 3.5 […] c sous pare-chocs droit s -0 h 236 lat -648 s -0 h 191 lat -584
    (1482, 2672)
- 11:17 lit `cmp_A_avant.png`
- 11:18 **Recalculer le câble au sol avec une raideur plus faible**
  → pas des os 4.144, longueur du cable 236.2 in (6.00 m) + fiche
    trace 230.6, voulu 236.2
    branche : fin 0.001, rayon mini 10.5, bas 0.849, au sol de 36 a  […] 011
    v 1.00 torsion a la fiche -79 deg, debut a 47 in, brin le plus bas 0.011
- 11:18 lit `trace.png`
**11:19** Je reprends là où j'en étais. Je vérifie d'abord l'état exact des fichiers avant de poursuivre.
- 11:19 **Lister les fichiers et leurs dates pour reprendre le travail**
  → Wed Dec 23 12:19:32 2026
    
    total 1836
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:18 cable
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:16 ref
    drwxr-xr-x 1 Rays 197121 0 […] cal/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/rendus:
- 11:19 **Relire le calcul du câble au sol**
  → # -*- coding: utf-8 -*-
    """Calcule les formes du cable (branche, repos, trajectoire, range) et les ecrit en tables dans trace.npz ; ecrit.py en fait mouv […] F(V[i])[:3, 2]]), (0, 150, 0)) for i in range(0, 51, 5)], [(J, (0, 160, 0))])
- 11:19 **Agrandir le coin avant sur la vue gauche de la planche B**
  → ['01_Avant.png', '02_Gauche.png', '03_Droite.png', '04_Arriere.png', '05_Dessus.png']
    ['01_Panneau_commande.png', '02_Connecteur.png', '03_Anneau_levage […] 51, 1311.2513842746403) (1267.1805094130675, 1732.0708748615725)
    (1315, 926)
- 11:19 lit `b_pc_gauche.png`
- 11:19 lit `a_feu.png`
- 11:20 **Réduire la vue de dessus de B et la planche C**
  → (3840, 2160)
    (2000, 940)
- 11:20 lit `b_dessus.png`
- 11:20 lit `c_reduit.png`
- 11:21 **Relire le code complet du pare-chocs avant et de son feu**
  → # ================================================================== pare-chocs avant
    PA = G.PARECHOC_AV; LA, SA0, SA1, HA0, HA1 = PA["lat"], *PA["s"], * […] R(G.COIN_AR["h"][0]) + 12.0, "Consigne de levage du coin arrière %s" % mot, "
- 11:21 **Mesurer le coin du pare-chocs de la planche A avec la caméra calée**
  → camera [1894.43653499 1101.26903565 1614.30155259] azimut centre 47.83102986158095
    pli face/coin haut s -34 h 583 lat 483
    pli face/coin bas s -34 h 494 […] 30 px puis flanc 169 px ; droit visible 68 px (planche A : 152 puis 126 ; 50)
- 11:22 **Modifier le coin du pare-chocs et recalculer le câble posé**
  → pas des os 4.144, longueur du cable 236.2 in (6.00 m) + fiche
    trace 230.6, voulu 236.2
    branche : fin 0.001, rayon mini 10.5, bas 0.849, au sol de 36 a  […]  de la peau a la forme calculee : 0.199 in avant ajustement, 0.105 apres
    0
    0
- 11:22 **Reconstruire le châssis, le câble et l'ensemble**
  → 170:COIN, COIN_S, H_COIN, L_BAS, BIS = 180.0, 85.0, 436.0, 318.0, 26.0 # pan coupé (largeur, profondeur), bas des coins, demi-largeur de la partie basse, […] 26642/scratchpad/atelier/travail/gpu/reunion\ens0.blend en 0.8 s
    Blender quit
- 11:22 **Rendre sous l'angle de la planche A, vérifier collisions et contrôle**
  → RENDU C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t2\camA.png
    Blender quit
    CONTACT CHASSIS_ESSIEU_ […]  14940 triangles (budget 15000)
    RESULTAT : conforme
    Blender quit
    (3050, 1600)
- 11:22 lit `cA_tout.png`
- 11:23 **Relire le modèle de mouvement du câble et les crochets**
  → # -*- coding: utf-8 -*-
    """Mouvements du module « cable » du groupe de parc : câble rangé (suit le chariot), câble branché posé au sol, fiche, câble soup […] ts, en pouces (65 mm sur la planche A)
    231-def frettes(s0, s1, n, eviter=()):
- 11:23 **Relire famille.py et un module de mouvement simple**
  → # -*- coding: utf-8 -*-
    """Famille « groupe de parc » : noms, planches de texture, commandes et budgets lus par les outils communs."""
    NOM, TITRE, RACINE […]  M["PORTE"] @ G.matrice(AVANT, ARRIERE, ANGLE * G.lisse(e["porte"], 0, .12))}
- 11:24 **Lire la fin du module câble, la matrice de rotation et le test de collision**
  → # -*- coding: utf-8 -*-
    """Module « câble » du groupe de parc : câble 2 x 4/0 rangé sur deux crochets, câble déroulé jusqu'à l'avion (partie fixe et part […] TAT :", "aucun contact" if not vus else "%d couple(s) en contact" % len(vus))
- 11:25 **Rendre les crochets pivotants et reconstruire**
  → ecrit 22665 caracteres ; ecart de la peau a la forme calculee : 0.199 in avant ajustement, 0.105 apres
    21 groupes ; tous a l'identite au repos
    chaine C […] E_FIXE': 1944, 'CABLE': 1728, 'FICHE': 2102, 'CABLE_RANGE': 4350} total 11076
- 11:25 **Alléger, reconstruire, rendre et repasser les contrôles**
  → module cable 23 objets 10932 triangles repris en 0.0 s
    triangles {'CHARIOT': 64524, 'PORTE': 3488, 'LOQUET': 432, 'ROUE_AV_G': 3602, 'ROUE_AV_D': 3602, ' […] 1) dans 1 etat(s) : porte 0.0
    RESULTAT : 23 couple(s) en contact
    (3050, 1600)
- 11:25 lit `cA_tout.png`
- 11:25 lit `PHOTO.png`
- 11:27 **Relire les cotes du pupitre et réduire le détail 4K du panneau**
  → 44:JEU = 4.0 # fente visible autour d'une porte ou d'un panneau
    46:# porte du flanc : joint (s, h). Meme trace a droite, ou le panneau est fixe. Charnier […] Anneau_levage.jpg
    d4k_04_Grille.jpg
    d4k_05_Roue.jpg
    (3840, 2160)
    (1500, 844)
- 11:27 lit `d4k_panneau.jpg`
- 11:27 lit `a_pupitre.png`
- 11:27 **Alléger le câble, reconstruire et rendre le pupitre de près**
  → module cable 23 objets 10884 triangles repris en 0.0 s
    triangles {'CHARIOT': 64524, 'PORTE': 3488, 'LOQUET': 432, 'ROUE_AV_G': 3602, 'ROUE_AV_D': 3602, ' […] get 1500)
    module interieur 14940 triangles (budget 15000)
    RESULTAT : conforme
- 11:27 lit `PUPITRE.png`
- 11:28 **Rendre quatre gros plans sous la caméra de la planche A et les juxtaposer**
  → """compare_a.py <rendu sous la camera de A> <sortie> x0 y0 x1 y1 [zoom] : meme cadre dans la planche A et dans le rendu, cote a cote"""
    import sys
    from P […] ; S.save(s); print(S.size)
    (2000, 756)
    (2000, 878)
    (2000, 876)
    (2000, 737)
- 11:28 lit `cmp_z_pup.png`
- 11:28 lit `cmp_z_sor.png`
- 11:28 lit `cmp_z_feu.png`
- 11:28 lit `cmp_z_coin.png`
- 11:29 **Rendre les vues droites et les comparer à la planche B**
  → cmp G (1500, 3600)
    cmp D (1500, 3600)
    cmp AVX (1500, 3600)
    cmp ARX (1500, 3600)
    cmp DSX (2700, 1395)
    -rw-r--r-- 1 Rays 197121 3618685 Dec 23 12:29 c […] , 3600)
    D (1500, 3600)
    AVX (1500, 3600)
    ARX (1500, 3600)
    DSX (2700, 1395)
- 11:29 lit `cmp_AVX.png`
- 11:29 lit `cmp_G.png`
- 11:30 **Chercher la caisse sous le châssis et agrandir le bas de la vue avant**
  → 2:"""Châssis du groupe de parc Raystudio « GPU TBM SERIES » : plateau, jupes, pare-chocs avant et arrière avec leurs feux, catadioptres, garde-boue, dess […] e roue", "[E] ; hauteurs [M] planche B", (0, -14, 0), densite=.4)
    (2010, 640)
- 11:30 lit `bas_av.png`
- 11:30 lit `cmp_ARX.png`
- 11:30 lit `cmp_D.png`
- 11:30 lit `cmp_DSX.png`
- 11:31 **Mesurer sur la planche A la largeur du plateau à côté de la caisse**
  → bas de la bande de caisse, sur le flanc lat 372 : s 33 h 584 lat 372 | s 438 h 518 lat 372 | s 1278 h 397 lat 372
    haut du biseau de la jupe, a h 560 : s […] , 896, DEMI)); print("bord bas de la porte ouverte (pouces)", np.round(P, 1))
- 11:31 **Réduire la planche A entière pour la revoir**
  → (1536, 1024)
    (1500, 1000)
- 11:31 lit `A_entiere.jpg`
- 11:31 **Relire le cahier sur la largeur de caisse et les cotes communes**
  → # -*- coding: utf-8 -*-
    """Cotes communes du groupe de parc Raystudio « GPU TBM SERIES » (projet de l'utilisateur, planches A, B, C). Mesures des planche […]  1085), (1317, 593), (2058, 593)]
    
    # coins noirs du toit et anneaux de levage
- 11:31 **Chercher dans les faits les mesures de largeur de caisse**
  → total 396
    drwxr-xr-x 1 Rays 197121 0 Dec 23 12:29 .
    drwxr-xr-x 1 Rays 197121 0 Dec 23 10:16 ..
    -rw-r--r-- 1 Rays 197121 6855 Dec 23 10:02 CAHIER.md
    -rw-r […] ing tool, crops kept) | quality: best TBM 960 view | local: H:/TBM 980/TBM 96
- 11:31 **Relire le cahier du groupe de parc**
  → # Groupe de parc « Raystudio GPU TBM SERIES » : cahier de la famille `gpu`
    
    La demande, mot pour mot : « modélise le Ground power unit qui sera relié a l […] ssis 30 000, pupitre 19 000, interieur 15 000, cable 11 000, marquages 1 500.
- 11:32 **Préparer deux agrandissements gradués de la planche A**
  → # coins noirs du toit et anneaux de levage
    COIN_AV = dict(s=(212.0, 624.0), h=(1523.0, 1578.0), lat=(262.0, 372.0)); COIN_AR = dict(s=(1586.0, 2038.0), h […] pe2.py
    coupe3.py
    coupe4.py
    mesure.py
    A1.png (1352, 1378)
    A2.png (1380, 1517)
- 11:32 lit `A1.png`
- 11:32 lit `A2.png`
- 11:33 **Caler la planche A en laissant libre la largeur de la caisse**
  → k None D None -> cout 301.3 rms 7.6 px | k 1.097 D 1056 W 861 | az 59.0 el 4.5 f 2638 px, camera [7113. 1542. 2654.] mm
     porte bas av -4.9 -4.5
     porte  […] k 0.934 D 520 W 442 | az 47.0 el 3.9 f 3699 px, camera [6723. 1511. 4795.] mm
- 11:33 **Relire l'ossature et le dessous du châssis**
  → # ================================================================== crochets avant
    def crochets():
     """de chaque côté : étrier soudé sous le pare-chocs, […] d(fins[0 if i == 0 else -1]); dec += 100
     return Piece().ajoute(V_, F, UV, M)
- 11:33 **Lister les pièces qui descendent sous le châssis**
  → CHASSIS_ATTELAGE s 1972 2096 h 177 420 lat -188 188 CHARIOT
    CHASSIS_BOUCLES_D s 599 1296 h 237 291 lat -544 -514 CHARIOT
    CHASSIS_BOUCLES_G s 599 1296 h 2 […] t 350 565 CHARIOT
    CHASSIS_LAMES_AR s 1411 1995 h 241 395 lat -347 347 CHARIOT
- 11:34 **Juxtaposer les vues arrière des planches C et B et du modèle**
  → (1152, 1386)
    (1500, 1200)
    (1510, 2070)
    (2704, 1100)
    294:def attelage():
    295- """boîte à trou rond, coins du bas abattus, sur une traverse à coins ron […] ============================== plateau, ossature, dessous
    316-def ossature():

## Dernières étapes (en détail)
- 11:34 lit `arrieres.png`
- 11:34 **Relire le verrou de la porte**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
grep -n "def verrou" -A 34 "$FD/pieces_gpu_caisse.py" | cut -c1-700; cd "/h/TBM 980/TBM 960"
  ```
  → (Bash completed with no output)
- 11:34 **Trouver la construction du verrou dans la caisse**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
grep -n -i "verrou\|palette\|pal =\|K.AXE_Z\|za\b" "$FD/pieces_gpu_caisse.py" | cut -c1-420; cd "/h/TBM 980/TBM 960"
  ```
  → 150:# verrou : cadre, cuvette
    257: # ------------------------------------------------------------------ encadrement de la porte : tôle rentrante et joint en caoutchouc, interrompus devant le verrou
    258: def ouvert(C): # tour de l'ouverture dans le sens direct, de l'arrière du verrou à l'avant du verrou
    280: # ------------------------------------------------------------------ verrou
    281: za = K.AXE_Z; cad = [dalle(CG, contour(rect(VS[0], VS[1], VZ[0], VZ[1], 11), pas=.11), .012, .22, .085, NOIR, trous=[contour(rect(*VC, 7), pas=.11)]), T.moulure(CG, contour(rect(*VC, 7), pas=.11), [(-.014, .10), (.055, .10), (.055, -.47), (-.014, -.47)], fin=FOND)]
    282: cad.append(dalle(CG, contour(rect(VC[0] - 1, VC[1] + 1, VC[2] - 1, VC[3] […] .LOQUET, œillet", "PORTE", (19, 5, 3), 1.6)
    381: vv = [(a, b, d) for a in (VS[0] + 12, VS[1] - 12) for b, d in ((VZ[1] - 12, 8.5), (VZ[0] + 6.6, 7.5))]; ajoute(somme([fraisee(d, "torx", "inox_poli", 14).T(reps(CG, [(s * m, z * m)], .22)[0]) for s, z, d in vv]), "CAISSE_VIS_VERROU", "Quatre vis du cadre du verrou", "Planche C", "PORTE", (22, 5, 3), 1.6, 1, ouvert=1)
- 11:34 **Corriger le verrou et l'attelage puis rendre l'arrière, l'intérieur et la porte ouverte**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
"$PY" - <<'EOF'
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/"
def r(f,a,b,n=1):
 t=open(D+f,encoding="utf-8").read(); assert t.count(a)==n,(t.count(a),a[:90]); open(D+f,"w",encoding="utf-8",newline="\n").write(t.replace(a,b))
r("pieces_gpu_caisse.py","VC[1] - 2.5, za - 7, VC[3] - 4, 5)), -.33, -.20, .05, NOIR)]","VC[1] - 2.5, za - 4, VC[3] - 4, 5)), -.33, -.20, .05, NOIR)] # bas à 4 mm de l'axe : la palette bascule sans toucher le fond de la cuvette")
r("pieces_gpu_chassis.py","X, Y0, Y1 = 188, H_ATT - 50, H_ATT + 55; p = p + ex_s([(-X, Y0 + 26), (-X + 8, Y0 + 8), (-X + 26, Y0), (X - 26, Y0), (X - 8, Y0 + 8), (X, Y0 + 26), (X, Y1), (-X, Y1)]","X, Y0, Y1 = 172, H_ATT - 4, H_ATT + 55; p = p + ex_s([(-X, Y0 + 20), (-X + 6, Y0 + 6), (-X + 20, Y0), (X - 20, Y0), (X - 6, Y0 + 6), (X, Y0 + 20), (X, Y1), (-X, Y1)]")
EOF
V="$TR/reunion/vues/t2"
( "$PY" "$CO/construire_to […] s=ARG taille=1500 ech=48 $H > "$V/log4.txt" 2>&1; bl "$CO/voir.py" "$TR/reunion/ens0.blend" "$V" vues=INTERIEUR etat=porte:1 taille=1500 ech=48 $H > "$V/log5.txt" 2>&1 ) &
( bl "$CO/voir.py" "$TR/reunion/ens0.blend" "$V" vues=AVG etat=porte:1 taille=1500 ech=48 $H > "$V/log6.txt" 2>&1; bl "$CO/voir.py" "$TR/reunion/ens0.blend" "$V" vues=DESSOUS taille=1200 ech=32 $H > "$V/log7.txt" 2>&1 ) & wait
tail -2 "$V/log4.txt" "$V/log5.txt" "$V/log6.txt" "$V/log7.txt" | grep RENDU; cd "/h/TBM 980/TBM 960"
  ```
  → module caisse 44 objets 21990 triangles repris en 0.0 s
    module chassis 65 objets 29934 triangles repris en 0.0 s
    module pupitre 36 objets 18816 triangles repris en 0.1 s
    module interieur 45 objets 14940 triangles repris en 0.1 s
    module cable 23 objets 10884 triangles repris en 0.0 s
    module marquages 0 objets 0 triangles repris en 0.1 s
    triangles {'CHARIOT': 64524, 'PORTE': 3488, 'LOQUET': 432, 'ROUE_AV_G': 3602, 'ROUE_AV_D': 3602, 'ROUE_AR_G': 4086, 'ROU
    tail: option used in invalid context -- 2
- 11:34 lit `ARG.png`
- 11:34 lit `AVG.png`
- 11:34 lit `INTERIEUR.png`
- 11:35 **Rendre le chariot branché à l'avion et repasser collisions et sens des faces**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
V="$TR/reunion/vues/t2"
grep -n "avec\|masque\|cache" "$CO/voir.py" | cut -c1-300 | head -30
( bl "$CO/voir.py" "$TR/reunion/ens0.blend" "$V" vues=AVION etat=cable:1 avec="$FD/references/avion.blend" taille=1700 ech=40 cache=ETIQUETTE_GPU_ECRAN_SERVICE,ETIQUETTE_GPU_ECRAN_REPOS > "$V/log8.txt" 2>&1 ) &
( bl "$CO/collisions.py" "$TR/reunion/ens0.blend" etats=tout > "$V/coll.txt" 2>&1; bl "$CO/collisions.py" "$TR/reunion/ens0.blend" etats=porte fixes=1 min=.02 > "$V/fixes.txt" 2>&1 ) &
( bl "$TR/interieur/sens.py" "$TR/reunion/ens0.blend" > "$V/sens.txt" 2>&1 ) &
wait
grep -a RENDU "$V/log8.txt"; grep -a "CONTACT\|RESULTAT" "$V/coll.txt" | cut -c1-120; grep -a "CONTACT\|RESULTAT" "$V/fixes.txt" | cut -c1-120; tail -n 14 "$V/sens.txt"; cd "/h/TBM 980/TBM 960"
  ```
  → 5: photos=nom,nom cameras des photos (liste dans photos_<famille>.json, avec l'etat des commandes de la photo) ; image r_<nom>.png, a comparer avec superpose.py
    7: ortho=1 projection droite, sans perspective (a comparer avec un dessin) ; ratio=.8 : hauteur / largeur de l'image ; focale=85
    9: seul=NOM,NOM cache=NOM,NOM debuts de noms, groupes (os) ou modules a garder seuls / a cacher
    10: avec=<fichier.blend>[,<fichier>] pieces de contexte ajoutees telles quelles (autre famille, avion)
    11: cote=g|d famille a deux cotes : montre les pieces communes et celles de ce cote (g par defaut) ; avec cote=d, l'image d'une vue nommee s'appelle <vue>_aile_droite.png
    25:for f in [f for f in Q.get("avec", "").split(",") if f]: # pieces de c […] n (-6.0, 35.6, -0.1) dans 1
    RESULTAT : 22 couple(s) en contact
    INT_VENTIL_PLATINE_D ouverte coque de 108 faces, volume -1.5e+06, aretes incoherentes 0, centre s 1787 z 1104 lat -286
    INT_VENTIL_PLATINE_G ouverte coque de 108 faces, volume -1.5e+06, aretes incoherentes 0, centre s 1787 z 1104 lat 286
    SENS : 703 coques fermees, 1586 ouvertes, 2 a regarder
    Blender quit
- 11:35 lit `DESSOUS.png`
- 11:35 lit `AVION.png`
- 11:36 **Mesurer des écarts et regarder de près le coin arrière du toit**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
V="$TR/reunion/vues/t2"
cat > "$TR/reunion/outils/ecart.py" <<'EOF'
# plus petite distance (pouces) entre deux pieces dans un etat : ecart.py -- <blend> pieceA pieceB cle=val ... (surfaces echantillonnees, sommets contre faces dans les deux sens)
import bpy, sys, os, numpy as np
sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu"]
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); et = {a.split("=")[0]: float(a.split("=")[1]) for a in A[3:]}; M = K.etat(**et)
def pr(n):
 o = bpy.data.objects[n]; me = o.data; B = np.array(o.matrix_world); c = np.array([v.co[:] for v in me.vertices]) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1)  […] .6 dir=.1,.05,-1 large=5 nom=coin_ar2 taille=1100 ech=32 > "$V/log9.txt" 2>&1
"$PY" - <<'EOF'
from PIL import Image
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t2/"
a,b=(Image.open(D+n).convert("RGB") for n in ("coin_ar.png","coin_ar2.png")); o=Image.new("RGB",(a.size[0]*2+20,a.size[1]),(255,0,255)); o.paste(a,(0,0)); o.paste(b,(a.size[0]+20,0)); o.thumbnail((1900,1900)); o.save(D+"coins_ar.png"); print(o.size)
EOF
cd "/h/TBM 980/TBM 960"
  ```
  → ECART CABLE_DEROULE / CHASSIS_PARECHOC_AV : 1.593 in (40.5 mm) en (0.7, 22.5, 2.8)
    ECART CABLE_ENROULE / CABLE_CROCHETS : 0.270 in (6.9 mm) en (-6.8, 35.9, 1.5)
    ECART CABLE_ENROULE / CHASSIS_VIS_PARECHOC_AV : 0.052 in (1.3 mm) en (8.6, 20.6, 1.7)
    (1900, 753)
- 11:36 lit `coins_ar.png`
- 11:38 **Corriger l'angle du panneau arrière et regarder la fiche dans la prise**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
"$PY" - <<'EOF'
import sys; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
import cotes_gpu as G, numpy as np; print("prise", np.round(G.PRISE,2), "axe sortant", np.round(G.Z_PRISE,3))
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_pupitre.py"; t=open(D,encoding="utf-8").read()
a="np.array([(-b, G.FACE_AV[\"bas\"]), (b, G.FACE_AV[\"bas\"]), (b, Y_AR), (-b, Y_AR)])"; assert t.count(a)==1
t=t.replace(a,"np.array([(-b, G.FACE_AV[\"bas\"]), (b, G.FACE_AV[\"bas\"]), (b, Y_AR - 16), (b - 10, Y_AR), (10 - b, Y_AR), (-b, Y_AR - 16)])"); open(D,"w",encoding="utf-8",newline="\n").write(t)
EOF
sed -n '294,303p' "$FD/pieces_gpu_pupitre.py" | cut -c1-420
( "$PY" "$CO/construire_tout.py" "$TR/reunion" places=3 seulement=1 modules=pupitre & […] =1100 ech=40 > "$V/logp4.txt" 2>&1 ) & wait
"$PY" - <<'EOF'
from PIL import Image
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t2/"
L=[Image.open(D+n+".png").convert("RGB") for n in ("prise1","prise2","prise3","fiche_sol")]; w,h=L[0].size; o=Image.new("RGB",(2*w+20,2*h+20),(255,0,255))
for i,q in enumerate(L): o.paste(q,((i%2)*(w+20),(i//2)*(h+20)))
o.thumbnail((1950,1950)); o.save(D+"prises.png"); print(o.size)
EOF
cd "/h/TBM 980/TBM 960"
  ```
  → prise [-131.65 32.66 -51.62] axe sortant [ 0.607 -0.787 0.113]
    _l = G.LOQUET_AR; LOQ = dict(lat=sum(_l["lat"]) / 2, l=_l["lat"][1] - _l["lat"][0], y=(R(_l["h"][0]) + R(_l["h"][1])) / 2, h=R(_l["h"][1]) - R(_l["h"][0]))
    _a = G.ARRIVEE; _y0 = max(R(_a["h"][0]), G.FACE_AV["bas"] + 7.0); _y1 = min(R(_a["h"][1]) + _y0 - R(_a["h"][0]), R(G.TRIANGLE["h"][0]) - 28.0) # remonté d'un bloc au-dessus du bord bas du panneau (598), sans toucher au triangle [E]
    NICHE = dict(l=2 * _a["lat"], y=(_y0 + _y1) / 2, h=_y1 - _y0, prof=34.0); Y_PRISES = (_y0 + _y1) / 2 - 1.0
    
    
    def dos():
     b = G.FACE_AR["lat"] + 10; r = lambda lat, y, l, h, q: cadre(-lat - l / 2 + 1, -lat + l / 2 - 1, y - h / 2 + 1, y + h / 2 - 1, q - 1)
     trous = [r(0, (GR["y0"] + […] en 0.1 s
    module pupitre 36 objets 18832 triangles repris en 0.0 s
    module interieur 45 objets 14940 triangles repris en 0.2 s
    module cable 23 objets 10884 triangles repris en 0.0 s
    module marquages 0 objets 0 triangles repris en 0.0 s
    triangles {'CHARIOT': 64540, 'PORTE': 3488, 'LOQUET': 432, 'ROUE_AV_G': 3602, 'ROUE_AV_D': 3602, 'ROUE_AR_G': 4086, 'ROU
    (1950, 1564)
- 11:38 lit `prises.png`
- 11:39 **Regarder de près le manchon conique du câble**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
V="$TR/reunion/vues/t2"
( bl "$CO/voir.py" "$TR/reunion/ens0.blend" "$V" etat=cable:1 centre=-123.4,18.6,-50.3 dir=.55,-.25,-.75 large=11 nom=manchon1 taille=1000 ech=32 > "$V/logm1.txt" 2>&1 ) &
( bl "$CO/voir.py" "$TR/reunion/ens0.blend" "$V" etat=cable:1 centre=-123.4,18.6,-50.3 dir=-.55,.25,-.75 large=11 nom=manchon2 taille=1000 ech=32 > "$V/logm2.txt" 2>&1 ) & wait
"$PY" - <<'EOF'
from PIL import Image
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/vues/t2/"
L=[Image.open(D+n+".png").convert("RGB") for n in ("manchon1","manchon2")]; w,h=L[0].size; o=Image.new("RGB",(2*w+20,h),(255,0,255))
for i,q in enumerate(L): o.paste(q,(i*(w+20),0))
o.save(D+"manchons.png"); print(o.size)
EOF
grep -n "def frette" -A 16 "$FD/pieces_gpu_cable.py" | cut -c1-700; cd "/h/TBM 980/TBM 960"
  ```
  → (2020, 800)
    97:def frette(tr, s, ec, sol=False, l=L_FRETTE, cone=False, fin="caoutchouc_noir"):
    98- """manchette thermorétractable qui lie les deux brins : contour en stade, bords tombants ; sol : dessous écrasé sur le sol ; cone : la même, longue, qui passe de la grosse gaine aux brins nus"""
    99- X, T, N = tr.rep([s]); e = float(ec(np.array([s]))[0]); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = N[0], np.cross(T[0], N[0]), T[0], X[0]
    100- C_ = [(math.cos(a), math.sin(a)) for a in np.radians([-90, -60, 0, 60, 90])] # mêmes arêtes que les brins à six pans : épaisseur constante
    101- def stade(r_): return [(e + r_ * x, r_ * y) for x, y in C_] + [(-e - r_ * x, -r_ * y) for x, y in C_]
    102- r = RP + .055; Z = [(-l /  […] _RANGE - D_CONE, 9, CONTACTS)
    246-DECORS = []
    247-
    248-
    249-def etiquette(nom, sur, M, x, z, l, h, libelle, ref, s=1, image=None, sens=-1):
    250- """dessin posé sur une grande face de la fiche ; M : matrice de la fiche ; s : côté de l'épaisseur ; sens : -1, haut du dessin vers les douilles (lisible une fois la fiche branchée), 1, haut vers le câble (fiche pendue)"""
- 11:39 lit `manchons.png`
- 11:39 **Épaissir le manchon et vérifier que le câble ne perce plus ses frettes**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
"$PY" - <<'EOF'
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_cable.py"; t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
 global t
 assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r("r = RP + .055; Z = [(-l / 2, RP + .012), (-l / 2 + .16, r)] + ([(-.15, r), (l / 2 - .14, RC + .065), (l / 2, RC + .012)] if cone","r = RP + (.115 if cone else .055); Z = [(-l / 2, RP + .012), (-l / 2 + .16, r)] + ([(-.15, r), (l / 2 - .14, RC + .085), (l / 2, RC + .012)] if cone")
open(F,"w",encoding="utf-8",newline="\n").write(t)
EOF
( "$PY" "$CO/construire_tout.py" "$TR/reunion" places=3 seulement=1 modules=cable && bl "$CO/construire.py" "$TR/reunion" brut pieces="$TR/reunion/modules" nom=ens0.blend ) 2>&1 | grep -a "^module cable\|total\|rror" | cut -c1-120
cat > "$TR/reunion/outils/perce.py" <<'EOF'
# le cable traverse-t-il ses frettes ? evalue la partie s […]  & (z < L - .10) & (np.linalg.norm(P - (bouts[0] + bouts[1]) / 2, axis=1) < 3.2); arb = BVHTree.FromPolygons(p1.tolist(), T.tolist()); pire = 0
 for x in P[m]:
 h = arb.find_nearest(Vector(x)); d = (Vector(x) - h[0]).dot(h[1])
 if d > 0 and h[3] < .3: pire = max(pire, d)
 s.append("%.3f" % pire)
 print("PERCE cable %.2f : depassement par frette (in) %s" % (v, " ".join(s)))
EOF
bl "$TR/reunion/outils/perce.py" "$TR/reunion/ens0.blend" 2>&1 | grep -a "PERCE\|groupes\|rror"; cd "/h/TBM 980/TBM 960"
  ```
  → module cable 23 objets 10884 triangles repris en 0.0 s
    triangles {'CHARIOT': 64540, 'PORTE': 3488, 'LOQUET': 432, 'ROUE_AV_G': 3602, 'ROUE_AV_D': 3602, 'ROUE_AR_G': 4086, 'ROU
     c0, t0, W0, G0 = pr("CABLE_SOUPLE"); c1, t1, W1, G1 = pr("CABLE_SOUPLE_FRETTES"); print("groupes", G0[:3], G0[-1], "poids", W0.sum(1).min(), W0.sum(1).max())
    IndexError: list index out of range
    Error: script failed, file: 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/outils/perce.py', exiting.
- 11:40 **Voir comment les pièces à plusieurs os sont déformées**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
grep -n -i "chaines\|poids\|weight\|skin" "$CO/voir.py" "$CO/mouvement.py" "$CO/construire.py" "$CO/geo.py" 2>/dev/null | cut -c1-420 | head -30; cd "/h/TBM 980/TBM 960"
  ```
  → C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/voir.py:38: if o["os"] in K.CHAINES: # cable souple a plusieurs os
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/voir.py:41: H = K.deforme(o["os"], e[K.CHAINES[o["os"]]["cle"]], np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN, M); o.data.vertices.foreach_set("co", (np.stack([H[:, 0], -H[:, 2], H[:, 1]], 1) * IN).ravel()); o.data.update(); continue
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/mouvement.py:8:CHAINES (facultatif) : cables souples a plusieurs os, voir articulation.py. Avec parent="GROUPE", les poses sont donnees PAR RAPPORT a ce groupe (comme s'il etait au repos) […] repos %.4f" % d)
    C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/construire.py:36: p = d["p"]; o = p if hasattr(p, "data") else objet(p, d["nom"], angle=getattr(p, "angle", 35.0)); assert d["os_"] in K.GROUPES or d["os_"] in K.CHAINES, (d["nom"], d["os_"]); assert d["nom"] not in {x.name for x in PIECES}, "nom en double " + d["nom"]
- 11:40 **Relancer la vérification du câble dans ses frettes**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
"$PY" - <<'EOF'
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/reunion/outils/perce.py"; t=open(F,encoding="utf-8").read()
i=t.index(" G = [g.name"); j=t.index(" return c, t, W, G"); t=t[:i]+" return c, t\n"+t[j+len(" return c, t, W, G\n"):]
i=t.index("c0, t0, W0, G0"); j=t.index("# coques des frettes"); t=t[:i]+'''import mouvement as K
c0, t0 = pr("CABLE_SOUPLE"); c1, t1 = pr("CABLE_SOUPLE_FRETTES")
def pose(c, v): return K.deforme("CABLE", v, c, K.etat(cable=v))
'''+t[j:]
t=t.replace("p0, p1 = pose(c0, W0, v), pose(c1, W1, v)","p0, p1 = pose(c0, v), pose(c1, v)")
open(F,"w",encoding="utf-8",newline="\n").write(t)
EOF
bl "$TR/reunion/outils/perce.py" "$TR/reunion/ens0.blend" 2>&1 | grep -a "PERCE\|groupes\|rror"; cd "/h/TBM 980/TBM 960"
  ```
  → PERCE cable 0.00 : depassement par frette (in) 0.000 0.000 0.000
    PERCE cable 0.15 : depassement par frette (in) 0.004 0.000 0.000
    PERCE cable 0.30 : depassement par frette (in) 0.015 0.000 0.020
    PERCE cable 0.45 : depassement par frette (in) 0.024 0.000 0.052
    PERCE cable 0.60 : depassement par frette (in) 0.032 0.000 0.038
    PERCE cable 0.80 : depassement par frette (in) 0.000 0.000 0.021
    PERCE cable 1.00 : depassement par frette (in) 0.000 0.000 0.016
- 11:41 **Lister les anneaux du câble autour du manchon**
  ```
  . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
grep -n "def anneaux" -A 16 "$FD/pieces_gpu_cable.py" | cut -c1-600
cat > "$TR/reunion/outils/liste_s.py" <<'EOF'
import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W+"commun",W+"gpu"]
import numpy as np, pieces_gpu_cable as P
ab = [P.abscisses(2.3, P.L_TOT - P.D_CONE - 2.2, P.FRETTES, z) for z in (0, .5)]; ab = [q[q > P.S_J + .6] for q in ab]
S = P.anneaux(P.SOL, P.S_J, P.L_TOT + 1.0, 17.5, 5.0, etats=(.3, .55, .8, 1.0), forces=[s + k * P.L_TIRET / 2 for i, s in enumerate(ab[0]) if i not in (3, 8, 12, 17) for k in (-1, 1)] + P.FRETTES[8:] + P.CONE(P.L_TOT))
print("LISTE frettes", np.round(np.array(P.FRETTES[7:]), 2)); print("LISTE anneaux rapportes au manchon", np.round(S - P.FRETTES[-1], 2)[-16:]); print("LISTE n", len(S))
for f in P.FRETTES[7:-1]: print("LISTE autour de", round(f,1), np.round(S[abs(S-f)<3]-f,2))
EOF
bl "$TR/reunion/outils/liste_s.py" 2>&1 | grep -a "LISTE\|rror"; cd "/h/TBM 980/TBM 960"
  ```
  → 59:def anneaux(tr, s0, s1, ang, lmax, forces=(), etats=()):
    60- """abscisses des anneaux entre s0 et s1 : un pas court là où le câble tourne (ang degrés au plus), long en ligne droite ; forces : abscisses imposées ; etats : états de la chaîne souple dont la pliure compte aussi"""
    61- F = sorted({s0, s1, *[q for q in forces if s0 < q < s1]}); S = [s0]
    62- for a, b in zip(F[:-1], F[1:]):
    63- u = np.linspace(a, b, max(9, int((b - a) * 8))); T = tr.rep(u)[1]; k = np.max([plie(T)] + [plie(np.gradient(K.deforme("CABLE", v, tr.point(u)), axis=0)) for v in etats], 0); w = np.r_[0, np.cumsum(np.maximum(k / ang, np.diff(u) / lmax))]; n = max(1, math.ceil(w[-1] - .15)); S += list(np.interp(np.linspace(0, w[-1], n + 1)[1:], w, u))
    64-  […] q = [i * n + j for j in range(n)][::sg]; F.append(tuple(q)); UV.append([(9000 + 50 * sg + r * math.cos(a[z % n]), r * math.sin(a[z % n])) for z in q])
    LISTE frettes [180.73 203.97 227.22]
    LISTE anneaux rapportes au manchon [-10.63 -9.53 -8.01 -6.91 -5.39 -4.29 -2.77 -1.67 -0.3 0.
    LISTE n 54
    LISTE autour de 180.7 [-2.34 0.8 ]
    LISTE autour de 204.0 [-2. 0. 1.51 2.14]
