export const meta = {
  name: 'modelise-trains-helice-tbm960',
  description: 'Porter en très détaillé et en PBR 4K le train avant, le train principal et ses logements, l’hélice, les cales et la tablette du TBM 960, avec un juge indépendant par zone',
  phases: [
    { title: 'Modélisation', detail: 'trois auteurs : train avant et son phare ; train principal, freins et logements ; hélice, cône, cales et tablette' },
    { title: 'Jugement', detail: 'un juge neuf par zone, devant les photos du vrai avion' },
    { title: 'Corrections', detail: 'un correcteur par zone' },
  ],
}

const COMMUN = [
  'Tu travailles sur le TBM 960 du joueur pour Microsoft Flight Simulator 2024. T = H:/TBM 980/TBM 960/TBM projet tempo.',
  'AVANT TOUT, lis en entier : T/refonte/CONTRAT.md (consignes communes OBLIGATOIRES : dossiers, géométrie, noms, niveaux, machine partagée, méthode, rendu), puis T/refonte/trains_helice/CAHIER.md (examen de ces pièces : constats numérotés avec fichier et ligne, cotes, pièces, triangles visés, noms et animations à garder, outils de contrôle), la partie « Règles de fabrication » de T/refonte/budget/CAHIER.md.',
  'Mots du joueur : « refaire le fuselage et tous les modèles 3D adaptés MSFS 2024 en PBR 4K » ; « tous les objets 3D doivent atteindre un niveau très détaillé » ; avant cela, sur les trains : « beaucoup, beaucoup plus réaliste ». Il regarde en jeu, de près, à côté du TBM 930 d’Asobo ; notre avion est un 960 : la forme vient du manuel et des photos du vrai avion.',
  'Les FORMES sont déjà justes (vérifiées avec les caméras des photos) : tu ne repars pas de zéro. Ce qui fait pauvre est la PEINTURE (nuages, hachures, traînées, métal trop clair), des arêtes vives, quelques pièces à refaire, des triangles cachés, des planches trop floues. Tu corriges tous les constats de ta zone, puis tu montes d’un cran le détail là où l’œil s’approche (arêtes cassées, congés, vraies vis, marquages lisibles, matières différentes pour chaque métal, caoutchouc, peinture), en retirant ce que personne ne voit.',
  'Planches visées (couleur + COMP + relief) : jambes 4096 + 2048 + 4096 ; roues 4096 + 2048 + 4096 si les lettres du pneu et la gravure de la jante y gagnent à 50 cm, sinon 2048 partout ; logements et trappes 4096 + 2048 + 2048 ; pales 4096 + 2048 + 2048 ; cône 2048 ; cales 1024 ou 2048 selon ce qui se voit ; tablette 2048 + 1024 + 1024. Planche remplie à 75 % ou plus, 1,8 pixel par mm au moins pour ce qu’on voit à 70 cm.',
  'Règle de peinture : avion bien entretenu. Forces de saleté divisées par quatre, saleté seulement dans les creux et près d’une vraie source (axe graissé, frein), jamais une bande qui traverse trois pièces, jamais de nuage uniforme. Une rugosité et un métal crédibles par matière : peinture satinée 0,31 à 0,45 et métal 0 ; acier nu métal 1 ; caoutchouc 0,72 ; aluminium anodisé 0,3 et métal 1.',
  'Faces cachées : retire à la source ce que personne ne voit train sorti, à mi-course et rentré, portes ouvertes et capot ouvert (outils vus_fin.py et bilan_fin.py dans T/refonte/trains_helice/, ou refonte/outils/vus.exe) ; vérifie qu’aucun trou n’apparaît.',
  'Mouvements, noms de nœuds et d’os, durées, origines, axes, seuils de niveaux : inchangés, liste d) du cahier.',
  'FICHIERS PARTAGÉS (finitions.py de refonte/avion/src appartient à l’auteur de la chaîne du moteur ; dans refonte/atelier : commun/finitions.py, commun/exporter.py, aile/famille.py, aile/patine_aile.py seront aussi lus par l’auteur des ailes) : n’y change que TES lignes, par un petit script Python « remplace ou s’arrête » (relire juste avant, l’ancien texte y est exactement une fois, écrire à côté, py_compile, os.replace). Jamais un fichier cassé, même une minute. Si la construction échoue à cause d’un autre, attends deux minutes et recommence.',
  'LE PC EST TRÈS CHARGÉ (une dizaine de Blender à la fois, disque H: lent) : un seul Blender à toi à la fois, 4 Go de mémoire libre avant d’en lancer un ; les commandes de plus d’une minute en arrière-plan avec un journal ; pendant ce temps, travaille sur la pièce suivante. Évite grep, find ou du sur de grands dossiers. Construis seulement les modules que tu changes. Un essai de forme avant un essai de matière, 1024 avant 2048.',
  'Ouvre chaque image avec Read et décris-la avant de corriger. Jamais l’outil advisor, jamais de sous-agent, jamais mcp__blender__*, jamais de téléchargement, jamais le jeu ni le dossier Community. N’arrête que tes propres programmes.',
  'Ton texte final est une donnée pour l’assembleur, pas un message au joueur : ce qui est fait et VÉRIFIÉ, ce qui reste faux ou estimé, les fichiers et fonctions changés, triangles avant et après par pièce, planches (tailles, remplissage, pixels par mm), étapes exactes que l’assembleur doit lancer, faces à repeindre dans la livrée noire Raystudio N530VX (T/livree_rs).',
].join('\n')

const ZONES = [
  {
    cle: 'train_avant',
    fichiers: 'dans T/refonte/avion/src/ : pieces_train_*.py, dessins_train_*.py, patine.py, construire_train.py, cuire_train.py, peindre_train.py, finaliser_train.py, exporter_train.py ; dans finitions.py les seules lignes de matières du train',
    essai: 'bash refonte/outils/essai_train.sh train_avant <modules : roue,bas,corps,phare,verin,direction,trappes,soute> <lettres T S R> 1024 dcupf (lis l’en-tête ; la roue seule prend une minute), puis voir_train.py (en-tête : vues, photos calées comme gar_haut, 28kemb, états)',
    budget: 'module TRAIN 185 140 → 143 000 triangles au plus, détail par pièce dans le cahier, partie b',
    texte: [
      'TA ZONE : le train avant complet : jambe, roue, phare, compas, vérin, direction, trappes, logement. Dossier : T/refonte/train_avant/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md) ; essais : T/refonte/essais/train_avant*/.',
      '1. ROUE (constats 10 et 11) : garde le pneu à lettres en relief, flanc et bande de roulement à la rugosité du vrai caoutchouc (0,72), rainures et usure crédibles. Refais la jante comme sur cmp_roue_avant.jpg et T/refs/train/video/g1088_1640_1690_586.jpg : large couronne conique gravée, creux plus sombre, ouvertures en haricot, boulons, pièce couleur laiton dans l’axe, valve ; peinture satinée, pas une matière à moitié métal. La roue floue (bande du haut de la planche ROUE) suit.',
      '2. PHARE (constat 14, cmp_phare.jpg, cmp_collier_face.jpg) : huit optiques en verre clair à facettes gris bleu, facettes en RELIEF d’une seule matière claire, diodes lisibles au fond, monture noire, glace propre ; les nœuds PHARE_TRAIN_* gardent nom, matière lumineuse et rôle.',
      '3. JAMBE : bras à galet en vraies courbes à pied arrondi (15) ; tableau imprimé de pression du pneu sur le collier avant gauche (13 : titre et deux lignes, chiffres du manuel de vol du 960, T/refs ou T/ailes/recherche ; ne rien inventer, marque [E] sinon) ; éclats de peinture un sur trois (17) ; lignes fantômes derrière l’étiquette de droite supprimées en calculant les ombres sans les étiquettes (18) ; congés, têtes de vis, colliers et durites nets ; les 47 tubes restent raccordés aux deux bouts.',
      '4. TRAPPES : leur longueur ACTUELLE DU JEU (1,221 m, demandée par le joueur) doit venir directement de la source. Aujourd’hui avion/src/allonger_trappes.py redresse et rallonge le modèle après l’export, avec une part de texture recopiée en miroir : modélise la trappe droite, à fleur du ventre, à cette longueur, avec sa bande de charnière, son joint rouge continu, ses renforts, sa vraie épaisseur et ses bords ronds, à la même place que le modèle du jeu (compare à T/avion/projet/model/TBM960_TRAIN_LOD0.gltf, 1 mm près), pour que allonger_trappes.py n’ait plus rien à faire. Dehors : même peinture lisse que le ventre (finition fuselage_ext, rugosité du ventre), prête pour la livrée.',
      '5. JOINT DES TRAPPES FERMÉES (T/refonte/exterieur/11_dessous_train_rentre.png) : de dehors on voit un fil rouge et des tirets blancs (paroi rouge du puits et charnières) ; sur le vrai (T/ailes/recherche/train_puits/images/officiel_TBM960_Sirocco_dessous_avant_1920.jpg) c’est une ligne sombre très fine : fond du joint sombre, rien de clair ne dépasse.',
      '6. LOGEMENT (planche SOUTE) : parois, nervures, faisceaux, tuyaux utiles, tous raccordés ; propre et lisible quand on se penche dessous ; triangles cachés retirés (35 385 → 20 000).',
      '7. Contrôles : états rentré, mi-course, sorti détendu, posé, braqué à fond ; collisions ; durites ; puis export dans ton dossier d’essai (bl "$S/exporter_train.py" "$R/essais/train_avant/projet" "$R/essais/train_avant/cache"), cinq niveaux, verifier_export_train.py et trous_niv.py sans trou nouveau.',
      'Vues obligatoires : mêmes caméras que les photos calées (voir_train.py photos=…), un joueur debout à 1,5 m de trois quarts avant gauche et droit, puis gros plans à 30 cm : jante, phare, collier et étiquettes, bras à galet, charnière de trappe, plafond du logement.',
    ].join('\n'),
  },
  {
    cle: 'train_principal',
    fichiers: 'dans T/refonte/atelier/aile/ : pieces_aile_jambe.py, pieces_aile_roue_princ.py, pieces_aile_puits.py, dessins_aile_jambe.py, dessins_aile_roue_princ.py ; dans patine_aile.py et famille.py les seules lignes du train et des logements ; dans atelier/commun : finitions.py (matières du train), msfs.py et exporter.py (seulement ce qu’il faut pour la nouvelle planche et pour le triangle effacé)',
    essai: 'bash refonte/outils/essai_atelier.sh train_principal aile jambe,roue_princ,puits J 1024 dcupef (lis l’en-tête ; le module jambe est lent, 3 à 5 minutes : change d’abord la matière seule avec les étapes pf, puis la forme), puis voir.py (vues TRAIN, TRAIN_AV, TRAIN_AR, TRAIN_INT, PUITS, photos calées, etat=train:.5)',
    budget: 'chaque train 66 780 → 58 000 triangles ; chaque logement 12 000 ; un seul côté est modélisé, l’autre est son miroir',
    texte: [
      'TA ZONE : les deux trains principaux : jambe, coulisse, compas, vérin, portes de jambe, roue, frein, logements dans l’aile. Dossier : T/refonte/train_principal/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md) ; essais : T/refonte/essais/train_principal*/. Tu travailles dans la copie T/refonte/atelier, jamais dans T/atelier.',
      '1. PEINTURE d’abord, c’est ce qui se voit : traînée brune limitée à 70 mm de l’axe graissé (2) ; plus de hachures en zigzag autour des portes : bord arrondi lisse et brillant, tissage très fin en relief seul sur la porte basse (3) ; nuages gris et taches divisés par quatre (7) ; frein en fonderie gris clair unie, boulons dorés, lettres coulées en relief si une photo du bon modèle les montre (8) ; jante gris brun satinée, lèvre claire, ouvertures sombres (9). Compare à cmp_principal_meme_camera.jpg, cmp_frein.jpg, cmp_roue_principale.jpg et aux photos officielles citées dans le cahier.',
      '2. PORTE DE JAMBE : le triangle qui manque des deux côtés sur les quatre premiers niveaux, à (±2,107 ; −0,833 ; −4,124) (4) : trouve la vraie cause dans atelier/commun/exporter.py, corrige-la sans changer le résultat des autres pièces, prouve-le ; bande de chant qui ferme la fente de 2,4 mm sur tout le tour (5).',
      '3. PORTES FERMÉES (6) : plus de liseré blanc : tranche de la couleur du dessous d’aile, fond du joint sombre, largeur de 2 mm gardée.',
      '4. COMPAS (16) et pièces de fonderie : vrais congés de deux ou trois segments, normales lissées, bagues, graisseurs, axes et goupilles nets ; plaquette ocre pendue à un fil gardée ; durites raccordées ; le tube du logement qui s’arrête à 13 mm de la nervure (0,972 ; −0,440 ; −4,234) prolongé ; les deux triangles perdus par durite de frein effacés.',
      '5. LOGEMENTS (12) : planche à part, nouvelle entrée PUITS_PRINCIPAL dans famille.py (lettre P ; matière TBM960_PUITS_PRINCIPAL, 4096 + 2048 + 2048), textures écrites avec les autres ; parois, nervures, rivets, faisceaux, étoile et axe de vérin lisibles à 70 cm ; dis à l’assembleur tout ce que cette nouvelle matière demande dans le paquet. TRAIN_PRINCIPAL se remplit alors mieux (47 % → 75 % et plus).',
      '6. Triangles cachés retirés (22). Contrôles : train 0, .15, .28, .45, .65, .82, 1, amortisseur 0 et 1, roue ; collisions ; durites ; export dans ton dossier d’essai (exporter.py de l’atelier, avec la famille aile, pour les modules du train), cinq niveaux, trous_niv.py sans trou.',
      'Vues obligatoires : caméra de la photo officielle (mêmes réglages que cmp_principal_meme_camera.jpg), un joueur debout à 1,5 m devant, derrière, dedans ; gros plans à 30 cm : frein, jante, compas, porte de jambe, plafond du logement ; dessous d’aile train rentré.',
    ].join('\n'),
  },
  {
    cle: 'helice_cales_tablette',
    fichiers: 'dans T/refonte/avion/src/ : pieces_moyeu.py, pieces_cone.py, pieces_pale.py, construire.py, cuire.py, peindre.py, finaliser.py, exporter.py, et les lignes qui citent HELICE_INTERNE dans comportements.py, msfs.py, budget_triangles.py ; T/refonte/atelier/cales/ (tout) ; T/refonte/tablette/ (tout)',
    essai: 'hélice : bl "$S/construire.py" "$R/essais/helice" puis cuire.py, peindre.py, finaliser.py avec ce même dossier (dossier de travail de départ : T/refonte/avion/travail_h ; lis l’en-tête de chaque script ; la chaîne d’origine est T/essais/chaine_helice.sh, à ne pas lancer telle quelle : elle écrit ailleurs) ; cales : bash refonte/outils/essai_atelier.sh cales cales tous P 1024 dcupef ; tablette : T/refonte/tablette/src/fabrique_tablette.py (lis son en-tête ; écrit dans refonte/tablette/sortie)',
    budget: 'module HELICE 81 053 → 53 000 triangles ; cales 8 000 par roue ; tablette 12 000 à 17 000',
    texte: [
      'TA ZONE : l’hélice et son cône, les cales de roue, la tablette Raystudio posée sur la vitre du pilote. Dossier : T/refonte/helice_cales_tablette/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md) ; essais : T/refonte/essais/{helice,cales,tablette}/.',
      '1. HÉLICE : pales, bord nickelé, dégivreurs et plateau arrière sont très bons : garde-les. Moyeu : retire les 31 762 triangles que personne ne voit par les découpes du cône ni de derrière, à la source, et soigne ce qui se voit (pied de pale, colliers, contrepoids, balais, fils du dégivrage). Cône : rugosité unie, plus de moucheté, plus de rectangle pâle autour de l’emblème, bord des découpes net et sombre dedans ; NE TOUCHE NI À L’EMBLÈME NI AU TRAIT JAUNE (texture de la livrée T/livree_rs, à lire seulement). Dos des pales : la peinture noire mate du vrai (plus de reflet blanc plein soleil : la rugosité actuelle 0,42 est suspecte, cherche la valeur sur les photos ; essai 0,7 à 0,85), devant : selon les photos.',
      '2. HELICE_INTERNE n’est attachée nulle part : retire-la de la source et de toutes les listes du dossier refonte (exporter.py l. 309 et 369, comportements.py l. 198, msfs.py l. 60, budget_triangles.py l. 35) sans changer HELICE : mêmes nœuds, mêmes os, animation PROPELLER_PITCH identique à l’image près, échange PROP_DETAIL et PROP_ROTATION inchangé, TBM960_AXE_HELICE gardé.',
      '3. CALES : très bon niveau ; bande orange sur les deux tiers de la longueur seulement (T/cales/recherche/vues_tbm/crops/F_n960sa_nez_x14.png) ; corde plus légère mais toujours ronde et tressée à l’œil (relief dans la planche) ; caoutchouc avec son grain et ses arêtes usées.',
      '4. TABLETTE : aujourd’hui une image de 512 × 256 en aplats. Vrai dépliage, jeu 2048 avec relief : coque en aluminium anodisé ou plastique dur à grain fin, tranche avec ses boutons, haut-parleur, prise, coins ronds, joint du verre, mousse des griffes, bras et rotule de la fixation avec leurs vis ; deux trous de 6 × 3 mm aux coins du dos refermés, petites pièces fondues dans le relief. Garde les nœuds et zones de clic (TAB_*, TBM960_ECRAN_T), les animations TAB_PORTE, TAB_CORPS, TAB_GRIFFES, la place sur la vitre et la taille de l’écran exactement ; ne touche pas à la page de l’écran (elle peut contenir un identifiant personnel : ne le lis pas, ne le recopie nulle part).',
      '5. Contrôles : trous à chaque niveau, animations identiques (compare aux modèles de T/refonte/avion/reference_model avec refonte/outils/compare_modeles.py), pas en drapeau, petit pas, inverse, pales qui ne touchent pas le cône.',
      'Vues obligatoires : le nez vu par un joueur debout à 2 m de face et de trois quarts, découpe du cône à 30 cm, dos des pales au soleil, cales au pied des roues, tablette à 50 cm vue du siège et de dos.',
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
    'Tu es un juge indépendant et sévère. Quelqu’un vient de reprendre une partie du TBM 960 (Microsoft Flight Simulator 2024) : zone « ' + z.cle + ' ». Tu n’as pas participé. Ton but : trouver ce qu’un joueur exigeant verrait encore de faux, pauvre ou cassé, à 1,5 m puis à 30 cm.',
    'T = H:/TBM 980/TBM 960/TBM projet tempo. Lis T/refonte/CONTRAT.md (commandes, règles de la machine partagée : elles valent pour toi), T/refonte/trains_helice/CAHIER.md, puis T/refonte/' + z.cle + '/COMPTE_RENDU.md en dernier, APRÈS t’être fait ton avis sur les images. Tu ne modifies aucun fichier de pièces ; tu écris seulement dans T/refonte/' + z.cle + '/juge/ et dans ton propre essai T/refonte/essais/juge_' + z.cle + '/.',
    'Mission donnée à l’auteur :\n' + z.texte,
    'Fais TES propres rendus avec les textures finies : ' + z.essai + ' (ton dossier juge_' + z.cle + ', 2048), mêmes caméras que les photos calées du vrai avion, et au moins six gros plans d’endroits que l’auteur n’a pas montrés, des deux côtés. Mets-les côte à côte avec les photos et ouvre-les. Vérifie aussi : trous, faces à l’envers, pièces flottantes ou qui se traversent pendant le mouvement, durites dans le vide, noms et animations gardés, triangles, textures étirées ou floues, étiquettes illisibles, saletés artificielles.',
    'Le PC est très chargé : un seul Blender à toi à la fois, commandes longues en arrière-plan. Un défaut par ligne, prouvé par une image ou une mesure, classé par importance pour l’œil, douze au plus. Pas de défaut inventé : si c’est bon, dis-le. Ce que disait l’auteur (à vérifier, pas à croire) :\n' + String(rendu).slice(0, 6000),
    'Jamais l’outil advisor, ni sous-agent, ni mcp__blender__*, ni téléchargement.',
  ].join('\n\n'), { label: 'juge:' + z.cle, model: 'claude-sonnet-5-6', effort: 'high', phase: 'Jugement', schema: DEFAUTS }).then(j => ({ rendu, j })),
  (r, z) => r && r.j && r.j.defauts.length
    ? agent(COMMUN + '\n\n' + z.texte + droits(z) + '\n\nLa première version existe déjà : lis T/refonte/' + z.cle + '/JOURNAL.md et COMPTE_RENDU.md, puis corrige les défauts trouvés par un juge indépendant, tous les bloquants et importants, et les finitions tant qu’elles valent le coup. Si un défaut est faux, prouve-le par une image au lieu de le corriger. Après chaque correction, refais la vue du juge et ouvre-la. Ne casse pas ce qui est réussi : ' + r.j.reussi + '\n\nDéfauts :\n' + JSON.stringify(r.j.defauts, null, 1) + '\n\nÀ la fin : essai complet en 2048, contrôles, avant_apres.jpg et COMPTE_RENDU.md à jour, avec pour chaque défaut : corrigé, réfuté (preuve) ou laissé (raison).', { label: 'correcteur:' + z.cle, model: 'claude-opus-5-6', effort: 'high', phase: 'Corrections' }).then(c => ({ zone: z.cle, auteur: r.rendu, juge: r.j, correction: c }))
    : { zone: z.cle, auteur: r && r.rendu, juge: r && r.j, correction: null },
)
return sorties