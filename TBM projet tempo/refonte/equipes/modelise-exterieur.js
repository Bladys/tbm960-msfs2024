export const meta = {
  name: 'modelise-exterieur-tbm960',
  description: 'Refaire en très détaillé et en PBR 4K l’extérieur du TBM 960 : peaux du fuselage, carénages, pare-brise et hublots, empennage et équipements, ailes, avec un juge indépendant par zone',
  phases: [
    { title: 'Modélisation', detail: 'trois auteurs : peaux, carénages et vitrages ; empennage et équipements ; ailes, volets et saumons' },
    { title: 'Jugement', detail: 'un juge neuf par zone, devant les photos du vrai avion' },
    { title: 'Corrections', detail: 'un correcteur par zone' },
  ],
}

const COMMUN = [
  'Tu travailles sur le TBM 960 du joueur pour Microsoft Flight Simulator 2024. T = H:/TBM 980/TBM 960/TBM projet tempo.',
  'AVANT TOUT, lis en entier : T/refonte/CONTRAT.md (consignes communes OBLIGATOIRES : dossiers, planches, bandes, géométrie, noms, niveaux, commandes, machine partagée, méthode, rendu), puis T/refonte/exterieur/CAHIER.md (examen de l’extérieur : dix-huit constats numérotés avec fichier, ligne et preuve, triangles visés, références du vrai avion, noms et animations à garder, outils de contrôle), la partie « Règles de fabrication » de T/refonte/budget/CAHIER.md. Deux contre-examens arrivent dans T/refonte/contre_examen_1/ et contre_examen_2/ : dès qu’un CAHIER.md y existe, lis ce qu’il dit de ta zone, il confirme ou réfute des constats.',
  'Mots du joueur : « il y a des bugs de fuselage et de porte » ; « en comparaison avec le 930 » ; « pense à refaire le fuselage et tous les modèles 3D adaptés MSFS 2024 en PBR 4K » ; « tous les objets 3D doivent atteindre un niveau très détaillé ». Ses photos : T/pause_2412/retour_2512/ (user_1.png, user_2.png : notre avion en jeu ; 930_*.png : le TBM 930 d’Asobo à côté duquel il le juge). Notre avion est un 960 : la forme vient du manuel et des photos du vrai avion, le 930 ne donne que le niveau de finition.',
  'Les FORMES sont déjà justes (8 mm d’écart moyen sur trois photos du vrai 960) : tu ne redessines pas, tu ne copies aucune cote du 930. Ce qui fait pauvre : relief invisible, reflets cassés, facettes sur les bords d’attaque, salissures fausses, petites pièces claires, triangles perdus. Tu corriges tous les constats de ta zone, puis tu montes d’un cran le détail là où l’œil d’un joueur debout s’approche.',
  'JOINTS, MASTIC, VIS ET RIVETS : ils ne se peignent plus sur la planche (un joint de 1 mm demande 6 pixels par mm, la planche en a 1). Ils se posent en BANDES et PASTILLES de la planche TBM960_TOLE (lettre H : relief et ombre seulement, la couleur reste celle de la peinture dessous, donc de n’importe quelle livrée ; lettre N : joint noir) avec rubans.py : joint_tole, mastic_peint, vis_peinte_4, vis_peinte_8, rivets_peau_16, _19, _28, joint_noir. Essai réussi à imiter : T/refonte/essais/tole/pose.py, pres.png, large.png. Il manque une bande ? Demande-la dans ton journal avec ses cotes, ou ajoute-la à refonte/commun/tole.py (32 lignes de pixels libres) sans déplacer les autres. Sur le vrai 960 la tôle est mastiquée et peinte sous huit couches : tout reste à peine marqué, visible de près dans un reflet, invisible à 5 m. Une bande suit la peau à moins de 0,1 mm, ne passe ni sur une ouverture ni sur une autre bande, et s’arrête proprement.',
  'MAILLE DES PEAUX : quadrangles en rangs réguliers tous les 25 à 35 mm là où la peau est courbe, plus larges où elle est plate ; angle entre faces voisines 4° au plus sur les peaux, 6° sur les bords d’attaque ; normales calculées sur la surface lisse (fonctions de surface du projet), pas tirées des facettes ; aucun triangle en aiguille. Preuve : rayures de reflet (T/refonte/exterieur/travail/vues.py … modes=jeu,zebre0,maille), continues d’un panneau à l’autre. Le dos d’une peau que personne ne voit disparaît, sauf 40 mm autour des ouvertures.',
  'Peinture : avion bien entretenu, brillant : rugosité du dehors actuelle gardée (la livrée la remplace), aucun nuage, saletés seulement près d’une vraie source, trois à quatre fois plus faibles qu’aujourd’hui. Boudins de dégivrage : noir uni, rugosité 0,15 à 0,25.',
  'Mouvements, noms de nœuds et d’os, durées, origines, axes, zones de clic, feux, films d’immatriculation : inchangés, liste d) du cahier.',
  'FICHIERS PARTAGÉS ENTRE AUTEURS QUI TRAVAILLENT EN MÊME TEMPS : n’y change que TES lignes, par un petit script Python « remplace ou s’arrête » (relire juste avant, l’ancien texte y est exactement une fois, écrire à côté, py_compile, os.replace). Jamais un fichier cassé, même une minute. Les fonctions communes (tolerie.py, geo.py, surface_*.py, atlas.py, rubans.py) : ajouts seulement, sans changer le résultat des autres pièces. Si une construction échoue à cause d’un autre auteur, attends deux minutes et recommence.',
  'Un autre agent découpe en ce moment le modèle FUSELAGE du jeu en quatre (FUSELAGE, EMPENNAGE, PORTES, CABINE) et refait les niveaux : ne touche pas à exporter_fus.py, comportements_fus.py, verifier_export_fus.py, au dossier refonte/avion/projet ni à refonte/decoupe. Tes pièces gardent leur nom et leur module ; règle leurs niveaux par niv, part1…part3 dans le dictionnaire de la pièce. À 13 m le jeu montre le niveau 1 : les bandes de joints y restent (niv=2), les peaux y gardent leurs bords et aucun trou.',
  'LE PC EST TRÈS CHARGÉ (dix Blender ou plus, disque H: lent) : un seul Blender à toi à la fois, 4 Go de mémoire libre avant d’en lancer un ; les commandes de plus d’une minute en arrière-plan avec un journal ; pendant ce temps, travaille sur la pièce suivante. Évite grep, find ou du sur de grands dossiers. Construis seulement les modules que tu changes. La forme en gris et en rayures avant la matière, 1024 avant 2048.',
  'ORDRE : d’abord les corrections de réglage qui sautent aux yeux (une ligne chacune), puis les bandes, puis la maille. Ainsi, si tu es interrompu, le plus visible est déjà fait.',
  'Ouvre chaque image avec Read et décris-la avant de corriger. Jamais l’outil advisor, jamais de sous-agent, jamais mcp__blender__*, jamais de téléchargement, jamais le jeu ni le dossier Community. N’arrête que tes propres programmes.',
  'Ton texte final est une donnée pour l’assembleur, pas un message au joueur : ce qui est fait et VÉRIFIÉ, ce qui reste faux ou estimé, les fichiers et fonctions changés, triangles avant et après par pièce, planches (tailles, remplissage, pixels par mm), étapes exactes que l’assembleur doit lancer, faces à repeindre dans les livrées (T/livree_rs pour Raystudio N530VX, et Noir intégral).',
].join('\n')

const ZONES = [
  {
    cle: 'peaux_vitrages',
    fichiers: 'dans T/refonte/avion/src/fuselage/ : pieces_fus_peau.py ; pieces_fus_karman.py SAUF les fonctions coin_interieur, vis_coin, cloison_g et vis_joint_mur (à l’auteur de la porte cabine) ; pieces_fus_vitrage.py SAUF les fonctions issue_* (à l’auteur de l’escalier et du coffre) ; dessins_fus_karman.py, dessins_fus_vitrage.py, mouv_fus_karman.py (sans changer le mouvement), pieces_fus_immat.py (films qui suivent la peau) ; dans patine_fus.py les fonctions _peinture et peau',
    essai: 'bash refonte/outils/essai_module.sh peaux_vitrages <modules : peau,vitrage,karman,immat> <lettres : A avant, F cabine, B arrière et karmans> 1024 dcupf (lis l’en-tête ; ajoute les voisins en contexte), puis regarde.py (vues libres et photos calées hf_av hf_pilote hf_hublots kt_av kt_pilote kt_hublots kt_karman pg_av pg_vitre pg_hublots pg_karman pg_arriere oe_toit us_avant us_arriere ; option contexte=$J/TBM960_FUSELAGE.blend remplace=peau,vitrage,karman)',
    budget: 'peau avant 47 010 → 32 000 triangles ; peaux de cabine et arrière 33 566 → 28 000 ; karmans 32 550 → 20 000 ; vitrages 2 266 → 6 000 ; bandes et pastilles 25 000 au plus',
    texte: [
      'TA ZONE : la peau du fuselage de la cloison moteur au cône de queue, les deux karmans (carénages d’emplanture), le tour du pare-brise, la glace latérale, les hublots. Dossier : T/refonte/peaux_vitrages/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md) ; essais : T/refonte/essais/peaux_vitrages*/.',
      '1. SALISSURES (constat 5) : traînées en veines de bois sous le ventre et la trappe avant, nuages bruns à l’avant : patine_fus.py l. 14 et 15. Trace douce derrière les échappements, purges et évents seulement.',
      '2. JOINTS ET RIVETS (constat 1) : les lignes existent déjà avec leurs vrais pas dans pieces_fus_peau.LIGNES() ; elles sont aujourd’hui gravées dans la planche, où elles se perdent. Pose-les en bandes H (joint_tole sur les joints, rangs de rivets à peine marqués), retire-les de la gravure de la planche pour ne pas les avoir deux fois, arrête-les aux ouvertures, aux trappes et aux bords de panneau. Les 32 vis du panneau droit du nez, les 8 du karman droit et les vis du pare-brise passent en vis_peinte ou vis_inox selon les photos.',
      '3. KARMANS (constat 3) : le pli de 10 cm à l’avant (x ±0,63, y −0,36, z −3,25) et le petit cran voisin disparaissent : une seule nappe de rangs réguliers à la place de l’éventail _NEZ et de la nappe du haut (pieces_fus_karman.py l. 67). Même silhouette (replis.py et vraie.py pour le prouver), même porte d’oxygène KARMAN_PORTE_OXY à la même place, même cloison derrière (fermeture_karman.py attend KARMAN_CARENAGE_NERVURE_G), joint net avec le fuselage et avec l’aile (l’aile ne bouge pas), rampe NACA, vis à leur place.',
      '4. PEAUX (constats 8 et 9) : rangs réguliers, normales de la surface lisse, tangence avec le capot à z −1,88 côté fuselage (la peau du capot ne se touche pas), plus de marche au-dessus de la porte du coffre ni au pied du pare-brise. Les ouvertures (portes, coffre, issue, puits de train, trappes) gardent exactement leur bord : les auteurs des portes s’y appuient. Constat 18 : toit 8 à 11 mm trop bas vers a −190 à −227 et trait blanc sur l’arête dorsale : corrige si la mesure le confirme sur les photos calées.',
      '5. PARE-BRISE (constat 10) : couronne de rangs parallèles au verre, vis de 4 à 5 mm couleur de la peau au pas de 38 mm (relief seul), filet de mastic de 2 à 3 mm, bande grise dans l’épaisseur du verre comme N961PG, pas de jour au pied du verre : bande noire mate jusqu’au verre. Les pièces VITRE_PB_DEGIVRAGE, VITRE_PB_CADRE_INT et VITRE_PB_MONTANT_INT restent et se voient de dehors (constat 7).',
      '6. HUBLOTS (constat 11) : deux filets de métal clair très fins, bord intérieur sombre, verre avec une vraie teinte et une vraie épaisseur ; places et contours inchangés. Le verre des hublots lit aujourd’hui une image de 64 pixels : vois si une image plus grande apporte quelque chose.',
      '7. Films d’immatriculation : toujours à la même distance de la peau, jamais dedans, à tous les niveaux.',
      'Contrôles : aucun trou entre peau, karmans, portes et vitres, portes ouvertes et fermées (controle_fus.py, et rendu à contre-jour depuis la cabine) ; collisions de la porte d’oxygène ; rayures de reflet avant et après ; écart de forme aux trois photos calées sous 2 cm (vraie.py).',
      'Vues obligatoires : mêmes cadrages que user_1.png et user_2.png ; un joueur debout à 2 m de l’avant gauche, de l’avant droit, du flanc arrière ; gros plans à 30 cm : joint de tôle, coin du pare-brise, hublot, nez du karman, dessous du ventre.',
    ].join('\n'),
  },
  {
    cle: 'empennage_equipements',
    fichiers: 'dans T/refonte/avion/src/fuselage/ : pieces_fus_empennage.py, pieces_fus_equipements.py, dessins_fus_equipements.py, trous_fus_equipements.py (sans changer les trous que lit la peau), etiquettes_fus.py (seulement le bord transparent du constat 15) ; dans patine_fus.py la fonction empennage ; dans msfs.py la seule ligne de la glace TBM960_GLACE_FEUX',
    essai: 'bash refonte/outils/essai_module.sh empennage_equipements <modules : empennage,equipements> Q 1024 dcupf (lis l’en-tête), puis regarde.py (vues libres et photos calées hf_queue kt_queue pg_queue dh_queue oe_toit us_arriere ; option contexte=$J/TBM960_FUSELAGE.blend remplace=empennage,equipements)',
    budget: 'dérive, direction, compensateur 20 132 → 17 000 triangles ; stabilisateur et profondeurs 32 487 → 22 000 ; cône de queue 8 748 → 4 500 ; quilles, ouïes, dessous arrière 15 214 → 6 500 ; antennes et petits équipements 49 141 → 15 000 ; bandes et pastilles 6 000 au plus',
    texte: [
      'TA ZONE : toute la queue (dérive, direction, stabilisateur, profondeurs, compensateurs, cône, quilles, ouïes, feu de queue) et les petits équipements du fuselage (antennes, prises, grilles, sondes, évents, feux, mèches). Dossier : T/refonte/empennage_equipements/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md) ; essais : T/refonte/essais/empennage_equipements*/.',
      '1. RÉGLAGES (constats 4, 6, 15) : glace des feux sombre et neutre (0,010 0,011 0,013), alpha 0,04 à 0,06 ; pied des antennes et embases des mèches à la couleur de la peau voisine dans les livrées sombres : dis à l’assembleur quelles faces repeindre et avec quoi ; carré visible autour de la marque jaune : bord transparent.',
      '2. BORDS D’ATTAQUE (constat 9) : stabilisateur 21°, dérive 16°, direction et profondeur 13° entre faces voisines : 6° au plus, sans changer le profil. Boudins de dégivrage de la dérive et du stabilisateur : noir uni brillant, embouts distincts aux deux bouts du boudin de dérive et vis cuivrées comme N14NX, joint sombre autour de l’emplanture du stabilisateur avec ses vis.',
      '3. VIS (constats 1 et 17) : les 209 vis de queue en volume (56 à 128 triangles pièce) passent en pastilles ou en bandes, au même endroit ; joints de tôle, rangs de rivets, trappes de visite en bandes H.',
      '4. CÔNE DE QUEUE : joint à a −363,6 (nous l’avons entre −365 et −368, constat 18), creux à bord dur près de (0,07 ; 0,43 ; −9,80) à vérifier sur photo puis adoucir.',
      '5. ÉQUIPEMENTS : 49 141 triangles pour 0,8 m² : garde les formes, allège : grille du condenseur (6 208) avec des lames justes, antennes (3 110 pièce) en profils lisses, un disque de 7 cm à 1 872. En échange, fais mieux ce qui se voit de près : pied d’antenne avec son joint de mastic et ses vis, lettrage d’antenne si une photo le montre, sondes et prises statiques avec leur plaque et leurs perçages, évents et purges, prise RAM AIR, feu anticollision et feux de queue avec leur vraie optique, mèches antistatiques avec embase, tresse et pointe.',
      '6. Planche Q : stabilisateur droit = miroir du gauche (mêmes UV, marquages à part) ; la dérive jamais en miroir (logo, immatriculation). Remplissage 75 % ou plus.',
      'Contrôles : gouvernes et compensateurs aux butées sans collision, jeux réguliers entre gouverne et plan fixe, films d’immatriculation de la dérive et de la gouverne à leur place, aucun trou, animations identiques (compare_modeles.py).',
      'Vues obligatoires : la queue vue de trois quarts arrière par un joueur debout à 3 m ; mêmes cadrages que les photos calées ; gros plans à 30 cm : emplanture du stabilisateur, articulation d’une gouverne, mèche, haut de dérive, une antenne et son pied, la grille du condenseur, une prise statique ; dessus du fuselage vu de haut.',
    ].join('\n'),
  },
  {
    cle: 'ailes',
    fichiers: 'dans T/refonte/atelier/aile/ : pieces_aile_peau.py, pieces_aile_saumon.py, pieces_aile_volet.py, pieces_aile_mecavolet.py, pieces_aile_gauchissement.py, pieces_aile_equipement.py, dessins_aile_saumon.py, dessins_aile_mecavolet.py, dessins_aile_equipement.py, cotes_aile.py (seulement BOUDINS et ce qui en dépend) ; dans patine_aile.py et famille.py tes seules lignes (l’auteur du train principal y ajoute au même moment la planche PUITS_PRINCIPAL et les matières du train)',
    essai: 'bash refonte/outils/essai_atelier.sh ailes aile <modules : peau,saumon,volet,mecavolet,gauchissement,equipement> <lettres : W peau, Y volets et gouvernes, X mécanisme> 1024 dcupef (lis l’en-tête ; change d’abord la matière seule avec les étapes pf), puis voir.py (vues DESSUS, DESSOUS, AV, AR, PHOTO, BOUT, FEUX, VOLET, RAIL_I, RAIL_C, RAIL_E, AILERON, photos calées, etat=volet:1) ; pour voir le relief des bandes H sur la vraie peinture : regarde.py sur TBM960_AILES.blend',
    budget: 'peau d’aile 32 000 → 29 000 triangles par aile ; volets, ailerons, aérofreins, ailerettes, radar, carénages 30 654 et 21 445 → 21 500 et 15 500 ; mécanisme 69 824 et 65 253 → 42 500 par aile ; bandes et pastilles 5 000 par aile au plus',
    texte: [
      'TA ZONE : les ailes sans le train : peaux, boudins de dégivrage, saumons et ailerettes, feux, radar, volets et leur mécanisme, ailerons, aérofreins, équipements. Dossier : T/refonte/ailes/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md) ; essais : T/refonte/essais/ailes*/. Tu travailles dans la copie T/refonte/atelier, jamais dans T/atelier. Le joueur a dit du mécanisme des volets : « c’est super important » : il reste complet et juste dans tous ses mouvements.',
      '1. RÉGLAGES (constats 2, 4, 6, 12, 13) : boudins noirs unis et brillants (patine_aile.py, lignes degivreur, bruits 413 et 414 retirés), leurs vis claires et leurs raccords à 2,80, 4,35 et 5,86 m de l’axe gardés lisibles ; bout intérieur du boudin à 29,7 pouces (cotes_aile.py l. 74), des deux côtés ; fond de la fente de volet presque noir ; glace des feux de bout d’aile sombre et neutre, alpha 0,04 à 0,06 (famille.py l. 62) ; petites pièces claires (embases des mèches, trait devant l’aérofrein, anneau du radar, coin du boudin, bande près du compensateur) sur une planche que la livrée repeint, ou listées pour l’assembleur.',
      '2. PEAU (constats 8, 9, 16) : joints de tôle, trappes de visite avec leur bord et leurs vis, rangs de rivets à peine marqués, en bandes H, dessus et dessous ; places d’après les photos et T/ailes (faits et relevés), jamais inventées. Boudins 12° entre faces → 6° au plus.',
      '3. BOUT D’AILE : baie des feux sombre, diodes et phares nets derrière une glace propre avec son joint et ses vis ; ailerette avec son bord d’attaque, sa mèche, sa peinture ; radar avec son anneau, son joint et ses vis.',
      '4. VOLETS ET AILERONS : bords, lèvres, brosses et joints, biellettes, rails et galets avec leurs vraies matières (acier poli par les galets, graisse aux articulations seulement), étiquettes lisibles ; triangles cachés retirés dans les carénages et derrière les longerons, volets rentrés, à moitié et sortis (faces jamais vues : refonte/outils/vus.exe, modèle d’emploi dans vues_moteur.py).',
      '5. Planches W, Y, X : remplissage 75 % ou plus ; l’aile droite est le miroir de la gauche, les marquages sont à part ; X peut descendre à 2048 si le mécanisme garde 1 pixel par mm.',
      'Contrôles : volets 0, .02, .1, .2, .294, .45, .6, .8, 1 ; ailerons aux butées ; compensateur à gauche seulement ; aucune collision ; aucun jour entre aile et fuselage ni par les plaques de visite, à tous les niveaux (trous_niv.py) ; export dans ton dossier d’essai avec exporter.py de l’atelier.',
      'Vues obligatoires : caméra de la photo N961PG et des photos calées ; un joueur debout à 2 m devant le bout d’aile, derrière le volet sorti, sous l’aile ; gros plans à 30 cm : feux, boudin et son raccord, rail de volet, trappe de visite, articulation d’aileron.',
    ].join('\n'),
  },
]

const DEFAUTS = {
  type: 'object',
  properties: {
    au_niveau: { type: 'boolean', description: 'vrai seulement si un joueur exigeant ne trouverait plus rien de gênant à 50 cm' },
    note_sur_10: { type: 'number' },
    images: { type: 'array', items: { type: 'string' }, description: 'chemins des images que tu as faites et ouvertes' },
    defauts: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          gravite: { type: 'string', enum: ['bloquant', 'important', 'finition'] },
          ou: { type: 'string', description: 'pièce, position, image' },
          constat: { type: 'string' },
          reference: { type: 'string', description: 'photo, manuel ou mesure qui le prouve' },
          correction: { type: 'string' },
        },
        required: ['gravite', 'ou', 'constat', 'correction'],
      },
    },
    reussi: { type: 'string', description: 'ce qui est vraiment bon et ne doit plus bouger' },
  },
  required: ['au_niveau', 'note_sur_10', 'defauts', 'reussi'],
}

const droits = z => '\n\nFichiers que tu peux écrire : ' + z.fichiers + '. Essai : ' + z.essai + '. Budget : ' + z.budget + '.'

const reprise = z => 'REPRISE. Cette zone est déjà bien avancée : ton prédécesseur a été arrêté en plein travail pour un simple changement de réglage. Ne recommence rien. Lis d’abord T/refonte/' + z.cle + '/PASSATION.md (résumé et derniers gestes), puis JOURNAL.md, A_LIRE_MAINTENANT.md et COMPTE_RENDU.md s’ils existent, et le chapitre 9 de T/refonte/CONTRAT.md. Vérifie que ses fichiers de pièces se lisent et que son dernier essai est entier, puis continue où il s’est arrêté et termine. Le PC est partagé : un calcul qui attend sa place part tout seul, ne le relance pas ; calculs longs en arrière-plan avec LIMITE=2400. T = H:/TBM 980/TBM 960/TBM projet tempo.\n\n'

const sorties = await pipeline(
  ZONES,
  z => agent(reprise(z) + COMMUN + '\n\n' + z.texte + droits(z) + '\n\nVa jusqu’au bout : première version complète, au moins trois tours devant les photos du vrai avion, contrôles, avant_apres.jpg, COMPTE_RENDU.md.', { label: 'auteur:' + z.cle, model: 'claude-opus-5-6', effort: 'high', phase: 'Modélisation' }),
  (rendu, z) => agent([
    'Tu es un juge indépendant et sévère. Quelqu’un vient de reprendre une partie de l’extérieur du TBM 960 (Microsoft Flight Simulator 2024) : zone « ' + z.cle + ' ». Tu n’as pas participé. Ton but : trouver ce qu’un joueur exigeant verrait encore de faux, pauvre ou cassé, à 2 m puis à 30 cm.',
    'T = H:/TBM 980/TBM 960/TBM projet tempo. Lis T/refonte/CONTRAT.md (commandes, règles de la machine partagée : elles valent pour toi), T/refonte/exterieur/CAHIER.md, puis T/refonte/' + z.cle + '/COMPTE_RENDU.md en dernier, APRÈS t’être fait ton avis sur les images. Tu ne modifies aucun fichier de pièces ; tu écris seulement dans T/refonte/' + z.cle + '/juge/ et dans ton propre essai T/refonte/essais/juge_' + z.cle + '/.',
    'Mission donnée à l’auteur :\n' + z.texte,
    'Fais TES propres rendus avec les textures finies : ' + z.essai + ' (ton dossier juge_' + z.cle + ', 2048), mêmes caméras que les photos calées du vrai avion, et au moins six gros plans d’endroits que l’auteur n’a pas montrés, des deux côtés, plus des rayures de reflet. Mets-les côte à côte avec les photos et ouvre-les. Vérifie aussi : trous et jours, faces à l’envers, bandes de joint qui plongent sous la peau, flottent ou se croisent, pièces qui se traversent pendant le mouvement, noms et animations gardés, triangles, textures étirées ou floues, étiquettes illisibles, saletés artificielles, joints ou rivets trop marqués par rapport au vrai 960.',
    'Le PC est très chargé : un seul Blender à toi à la fois, commandes longues en arrière-plan. Un défaut par ligne, prouvé par une image ou une mesure, classé par importance pour l’œil, douze au plus. Pas de défaut inventé : si c’est bon, dis-le. Ce que disait l’auteur (à vérifier, pas à croire) :\n' + String(rendu).slice(0, 6000),
    'Jamais l’outil advisor, ni sous-agent, ni mcp__blender__*, ni téléchargement.',
  ].join('\n\n'), { label: 'juge:' + z.cle, model: 'claude-sonnet-5-6', effort: 'high', phase: 'Jugement', schema: DEFAUTS }).then(j => ({ rendu, j })),
  (r, z) => r && r.j && r.j.defauts.length
    ? agent(COMMUN + '\n\n' + z.texte + droits(z) + '\n\nLa première version existe déjà : lis T/refonte/' + z.cle + '/JOURNAL.md et COMPTE_RENDU.md, puis corrige les défauts trouvés par un juge indépendant, tous les bloquants et importants, et les finitions tant qu’elles valent le coup. Si un défaut est faux, prouve-le par une image au lieu de le corriger. Après chaque correction, refais la vue du juge et ouvre-la. Ne casse pas ce qui est réussi : ' + r.j.reussi + '\n\nDéfauts :\n' + JSON.stringify(r.j.defauts, null, 1) + '\n\nÀ la fin : essai complet en 2048, contrôles, avant_apres.jpg et COMPTE_RENDU.md à jour, avec pour chaque défaut : corrigé, réfuté (preuve) ou laissé (raison).', { label: 'correcteur:' + z.cle, model: 'claude-opus-5-6', effort: 'high', phase: 'Corrections' }).then(c => ({ zone: z.cle, auteur: r.rendu, juge: r.j, correction: c }))
    : { zone: z.cle, auteur: r && r.rendu, juge: r && r.j, correction: null },
)
return sorties