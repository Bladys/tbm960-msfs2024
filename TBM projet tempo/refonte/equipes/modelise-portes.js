export const meta = {
  name: 'modelise-portes-tbm960',
  description: 'Modéliser en très détaillé et en PBR 4K les portes, l’escalier, le coffre et l’issue de secours du TBM 960, avec un juge indépendant par zone',
  phases: [
    { title: 'Modélisation', detail: 'trois auteurs : porte cabine, porte pilote, escalier et coffre' },
    { title: 'Jugement', detail: 'un juge neuf par zone, devant les photos du vrai 960 et les images du joueur' },
    { title: 'Corrections', detail: 'un correcteur par zone' },
  ],
}

const COMMUN = [
  'Tu travailles sur le TBM 960 du joueur pour Microsoft Flight Simulator 2024. T = H:/TBM 980/TBM 960/TBM projet tempo.',
  'AVANT TOUT, lis en entier : T/refonte/CONTRAT.md (consignes communes OBLIGATOIRES : dossiers, planches, géométrie, noms, niveaux, commandes, machine partagée, méthode, rendu), puis T/refonte/portes/CAHIER.md (examen des portes : constats P1 à P11, C1 à C9, tableaux, noms à garder), la partie « Règles de fabrication » de T/refonte/budget/CAHIER.md, et T/refonte/avion/src/fuselage/CONTRAT.md (repère, bibliothèque).',
  'Mots du joueur : « tous les objets 3D doivent atteindre un niveau très détaillé » ; pour la porte cabine il a envoyé des images du TBM 930 d’Asobo comme niveau de richesse à atteindre. La FORME et les pièces suivent le vrai TBM 960 (photos, manuel, faits numérotés de T/fuselage/faits_portes.txt), jamais le 930 quand ils diffèrent.',
  'Images à ouvrir avec Read : T/pause_2412/retour_2512/user_1.png et user_2.png (ce que le joueur a vu dans le jeu), 930_1 à 930_5, 930_8, 930_9 (le 930), T/refonte/portes/*.png (comparaisons déjà faites avec le vrai 960 F-HAHF). Photos du vrai avion : T/fuselage/recherche/portes et T/fuselage/vues_fus (caméras calées : option photos= de regarde.py).',
  'La copie de travail T/refonte/avion contient déjà la bonne porte pilote d’origine (garniture, cadre, gâches) : la porte provisoire POR_013 n’existe que dans l’avion d’essai du poste détaillé, ne t’en occupe pas, mais garde des pièces séparées (garniture, levier, bouton, voyants, sortie d’air) pour que le poste détaillé puisse plus tard s’accrocher aux mêmes endroits.',
  'Très important pour la peinture : tout ce qui est DEDANS (garnitures, mécanismes, chants noirs, cadres, joints, ferrures) quitte la planche D et la planche C pour la planche P (portes) ou T (escalier, coffre, issue de secours). Sur D ne restent que la tôle peinte par la livrée et ses bords.',
  'Vis, rivets et points de couture : décalcomanies de la planche U (rubans.py) chaque fois qu’ils ne dépassent pas vraiment ; les triangles gagnés servent aux arrondis, aux épaisseurs et aux vraies ferrures.',
  'Travaille par tours courts : essai en 1024 pour la forme, en 2048 pour juger la matière. Dans un essai, donne toutes les lettres de planche que portent les modules construits, sinon leurs textures sont fausses. Ouvre chaque image avec Read et décris-la avant de corriger. Jamais l’outil advisor, jamais de sous-agent, jamais mcp__blender__*, jamais de téléchargement, jamais le jeu ni le dossier Community. N’arrête que tes propres programmes.',
  'Ton texte final est une donnée pour l’assembleur, pas un message au joueur : ce qui est fait et VÉRIFIÉ, ce qui reste faux ou estimé, les fichiers changés, triangles et sommets avant et après, l’ordre des étapes à refaire.',
].join('\n')

const ZONES = [
  {
    cle: 'porte_cabine',
    fichiers: 'pieces_fus_porte_cabine.py, dessins_fus_porte_cabine.py, mouv_fus_porte_cabine.py (ajouts seulement), et dans pieces_fus_karman.py les seules fonctions coin_interieur, vis_coin, cloison_g, vis_joint_mur avec leurs lignes dans pieces()',
    essai: 'bash refonte/outils/essai_module.sh porte_cabine porte_cabine,karman,escalier PDBT 1024',
    budget: 'module porte_cabine : 72 000 triangles au plus, 0,9 sommet par triangle au plus',
    texte: [
      'TA ZONE : la grande porte de cabine, son encadrement fixe, son seuil, sa charnière, ses vérins, et le coin de carénage que la porte emporte. Dossier : T/refonte/porte_cabine/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md).',
      'À faire, dans cet ordre d’importance pour l’œil : C1 (dessous de la pointe et ses retours : noirs), C2 (cloison du carénage fixe soudée à la coque, intérieur noirci, plus aucun jour), C3 (bord de porte : filet clair de 2 mm, joint tubulaire gris moyen strié ou finement percé tout le tour, bien rond, avec la bande joint_perfore de rubans.py, et joint à lèvres du cadre fixe), C5 (coins bas : un seul moulage continu, sans entaille), C4 (trois crochets épais en C avec leur axe, leurs attaches dorées et leur découpe nette, gâches correspondantes sur le seuil), C7 (renfoncement moulé pour l’escalier : bouchon, bossages, liseré modelés ; fente du coin avant haut fermée), C6 (taille exacte des petites pièces du chant arrière), C9 (levier intérieur courbe à cadre poli et insert foncé, plaquettes rouges lisibles, sans carré noir autour), R1 (bout de garniture en escalier au montant arrière).',
      'Le dedans de la porte doit avoir la richesse de 930_8 : garniture haute claire à grain fin et doux renflement, liseré ou couture au raccord, poche d’accoudoir avec coussin clair et prise de main courbe, hublot épais à cadres emboîtés, plaques noires de mécanisme avec galets et cames (bague claire sur F-HAHF), charnière à piano sur toute la longueur, équerres et rotules des vérins, câbles gainés, vis dorées des ferrures. Le bas et le chant doivent avoir celle de 930_9 : joint continu, trois crochets dans leurs logements, vis de chant tous les 10 à 15 cm.',
      'Vues obligatoires : photos=ho_cabine,dh_cabine,hf_cabine ; les angles de 930_8 et 930_9 et de user_1 ; un gros plan à 30 cm du chant arrière, du coin bas avant, du levier, du dessous de la pointe.',
    ].join('\n'),
  },
  {
    cle: 'porte_pilote',
    fichiers: 'pieces_fus_porte_pilote.py, dessins_fus_porte_pilote.py, mouv_fus_porte_pilote.py (ajouts seulement), trous_fus_porte_pilote.py',
    essai: 'bash refonte/outils/essai_module.sh porte_pilote porte_pilote,vitrage PDA 1024',
    budget: 'module porte_pilote : 52 000 triangles au plus, 0,9 sommet par triangle au plus',
    texte: [
      'TA ZONE : la porte du pilote, son cadre fixe, ses charnières en col de cygne, son mécanisme. Dossier : T/refonte/porte_pilote/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md).',
      'Point de départ : la garniture, le cadre et les gâches de la copie de travail, déjà proches du vrai (T/refonte/portes/essai_remise_pilote.png, colonne du milieu ; la colonne de droite est le vrai F-HAHF). Haut blanc, bas foncé, comme le vrai avion et comme notre cabine.',
      'À faire, par importance pour l’œil : P9 (joint clair percé par le chant : mêmes sections pour les deux, joint continu, rond, fini comme 930_2), P11 (levier : lame plate à face polie et corps noir, bouton dans sa cuvette, tirette chromée ENCASTRÉE dans l’accoudoir), P6 (voyants : trois fenêtres de 16 mm et une de 25 mm près du levier, repère vert ou rouge net derrière la vitre, rien ne traverse), P8 (arcs PULL & TURN et HOLD TO UNLOCK bien lisibles), plaque argentée en bas (fait 84), P10 (anneaux clairs du raccord d’air, porte et cadre, grille sombre), poignée de maintien sur le montant oblique (fait 79), gâches dorées à quatre vis (fait 80), une dizaine de fixations dorées sur le chant (fait 82), anneau de caoutchouc alvéolé du montant avant, accoudoir en cuir piqué avec poche profonde (l’intérieur de la poche est visible), sortie d’air orientable et grille de haut-parleur soignées, fente d’air sous la glace, coutures et fin liseré au raccord haut-bas.',
      'Le grain : garniture haute en GARNITURE, bas et accoudoir en CUIR ; petites vis en décalcomanie ; vraies épaisseurs au bord de la glace (cadres emboîtés). La tranche avant et le seuil doivent valoir 930_2 ; le dedans doit valoir 930_3 et 930_4 en richesse, avec les pièces du 960.',
      'Vues obligatoires : photos=ho_pilote,dh_pilote,kt_pilote ; les angles de 930_2, 930_3, 930_4 et user_1 ; depuis le siège du pilote (œil en 11,4 ; 25,2 ; −135, repère H) ; un gros plan à 30 cm du levier et de l’accoudoir, de la tranche avant, du montant oblique du cadre. Porte à 0, 0,5 et 1.',
    ].join('\n'),
  },
  {
    cle: 'escalier_coffre',
    fichiers: 'pieces_fus_escalier.py, dessins_fus_escalier.py, mouv_fus_escalier.py (ajouts seulement), pieces_fus_coffre.py, dessins_fus_coffre.py, mouv_fus_coffre.py (ajouts seulement), et dans pieces_fus_vitrage.py les seules fonctions issue_* avec leurs lignes (issue de secours)',
    essai: 'bash refonte/outils/essai_module.sh escalier_coffre escalier,coffre TD 1024 ; pour l’issue de secours : bash refonte/outils/essai_module.sh issue vitrage TDAC 1024',
    budget: 'module escalier : 44 000 triangles au plus ; module coffre : 45 000 au plus ; issue de secours : pas plus que maintenant ; 0,9 sommet par triangle au plus',
    texte: [
      'TA ZONE : l’escalier de cabine et sa main courante, le marchepied du pilote, la porte et le dedans du coffre avant, la prise de parc et sa trappe, l’issue de secours. Dossier : T/refonte/escalier_coffre/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md).',
      'Les formes sont bonnes (constat R1) : on les garde, on monte la finition au niveau 4K très détaillé. À faire : planche T pour tout le dedans ; marches en caoutchouc noir à vraies rainures (bande antiderapant de rubans.py ou relief), nez polis avec vis, limons en aluminium poli brossé avec traces discrètes, axes et pivots en laiton, tirette et patte de verrou nettes ; marchepied du pilote à bras évidés polis et goupilles dorées (faits 86 à 90), palette antidérapante ; coffre : moquette répétée (planche M) avec bordure, sangles tissées (planche R), anneaux, coffret électrique avec connecteurs, faisceaux et étiquettes crédibles, tablette perforée (vrais trous seulement là où l’on voit au travers, sinon décalcomanie), joint boudin, loquets affleurants et leurs pênes, compas à gaz avec rotules ; prise de parc à trois broches avec son capot, ses consignes et son joint ; issue de secours : tranche, joint, poignée rouge, cache PULL COVER, cadre d’appui, garniture à grain.',
      'La face intérieure cachée des calculateurs et parois du coffre pèse la moitié de leur surface sur la planche : ne modélise pas les faces jamais vues.',
      'Vues obligatoires : photos=ho_escalier,dh_escalier,ho_soute,ho_cabine ; escalier déplié et replié ; coffre ouvert de face et en gros plan ; marchepied déplié ; prise de parc trappe ouverte ; issue de secours vue de la cabine et déposée. États 0, 0,5 et 1 de chaque mécanisme, sans pièce qui en traverse une autre.',
    ].join('\n'),
  },
]

const DEFAUTS = {
  type: 'object',
  properties: {
    au_niveau: { type: 'boolean', description: 'vrai seulement si un joueur exigeant ne trouverait plus rien de gênant à 1 m' },
    note_sur_10: { type: 'number' },
    images: { type: 'array', items: { type: 'string' }, description: 'chemins des images que tu as faites et ouvertes' },
    defauts: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          gravite: { type: 'string', enum: ['bloquant', 'important', 'finition'] },
          ou: { type: 'string', description: 'pièce, position en pouces dans le repère H, image' },
          constat: { type: 'string' },
          reference: { type: 'string', description: 'photo ou fait qui le prouve' },
          correction: { type: 'string' },
        },
        required: ['gravite', 'ou', 'constat', 'correction'],
      },
    },
    reussi: { type: 'string', description: 'ce qui est vraiment bon et ne doit plus bouger' },
  },
  required: ['au_niveau', 'note_sur_10', 'defauts', 'reussi'],
}

const reprise = z => 'REPRISE. Cette zone est déjà bien avancée : ton prédécesseur a été arrêté en plein travail pour un simple changement de réglage. Ne recommence rien. Lis d’abord T/refonte/' + z.cle + '/PASSATION.md (résumé et derniers gestes), puis JOURNAL.md, A_LIRE_MAINTENANT.md et COMPTE_RENDU.md s’ils existent, et le chapitre 9 de T/refonte/CONTRAT.md. Vérifie que ses fichiers de pièces se lisent et que son dernier essai est entier, puis continue où il s’est arrêté et termine. Le PC est partagé : un calcul qui attend sa place part tout seul, ne le relance pas ; calculs longs en arrière-plan avec LIMITE=2400. T = H:/TBM 980/TBM 960/TBM projet tempo.\n\n'

const sorties = await pipeline(
  ZONES,
  z => agent(reprise(z) + COMMUN + '\n\n' + z.texte + '\n\nFichiers que tu peux écrire (dans T/refonte/avion/src/fuselage/) : ' + z.fichiers + '. Essai : ' + z.essai + '. Budget : ' + z.budget + '.\n\nVa jusqu’au bout : première version complète, au moins trois tours devant les photos, contrôles, avant_apres.jpg, COMPTE_RENDU.md.', { label: 'auteur:' + z.cle, model: 'claude-opus-5-6', effort: 'high', phase: 'Modélisation' }),
  (rendu, z) => agent([
    'Tu es un juge indépendant et sévère. Quelqu’un vient de refaire une partie du TBM 960 (Microsoft Flight Simulator 2024) : zone « ' + z.cle + ' ». Tu n’as pas participé. Ton but : trouver ce qu’un joueur exigeant verrait encore de faux, pauvre ou cassé, porte ouverte, à 1 m puis à 30 cm.',
    'T = H:/TBM 980/TBM 960/TBM projet tempo. Lis T/refonte/CONTRAT.md (commandes, règles de la machine partagée : elles valent pour toi), T/refonte/portes/CAHIER.md, puis T/refonte/' + z.cle + '/COMPTE_RENDU.md en dernier, APRÈS t’être fait ton avis sur les images. Tu ne modifies aucun fichier de pièces ; tu écris seulement dans T/refonte/' + z.cle + '/juge/.',
    'Mission donnée à l’auteur :\n' + z.texte,
    'Fais TES propres rendus avec refonte/outils/regarde.py sur l’essai de l’auteur (T/refonte/essais/' + z.cle + '/projet/TBM960_FUSELAGE.blend ; refais l’essai en 2048 si les textures sont en 1024) : mêmes caméras que les photos du vrai 960, mêmes angles que les images du joueur et du 930 (T/pause_2412/retour_2512), et au moins six gros plans d’endroits que l’auteur n’a pas montrés, porte à 0, 0,5 et 1. Mets-les côte à côte avec cote.py et ouvre-les. Vérifie aussi : jours et trous, faces à l’envers, pièces flottantes ou sans rôle, pièces qui se traversent, noms et mouvements gardés, triangles et sommets, textures étirées ou floues, textes illisibles.',
    'Un défaut par ligne, prouvé par une image ou une mesure, classé par importance pour l’œil, douze au plus. Pas de défaut inventé : si c’est bon, dis-le. Ce que disait l’auteur (à vérifier, pas à croire) :\n' + String(rendu).slice(0, 6000),
    'Jamais l’outil advisor, ni sous-agent, ni mcp__blender__*, ni téléchargement.',
  ].join('\n\n'), { label: 'juge:' + z.cle, model: 'claude-sonnet-5-6', effort: 'high', phase: 'Jugement', schema: DEFAUTS }).then(j => ({ rendu, j })),
  (r, z) => r && r.j && r.j.defauts.length
    ? agent(COMMUN + '\n\n' + z.texte + '\n\nFichiers que tu peux écrire (dans T/refonte/avion/src/fuselage/) : ' + z.fichiers + '. Essai : ' + z.essai + '. Budget : ' + z.budget + '.\n\nLa première version existe déjà : lis T/refonte/' + z.cle + '/JOURNAL.md et COMPTE_RENDU.md, puis corrige les défauts trouvés par un juge indépendant, tous les bloquants et importants, et les finitions tant qu’elles valent le coup. Si un défaut est faux, prouve-le par une image au lieu de le corriger. Après chaque correction, refais la vue du juge et ouvre-la. Ne casse pas ce qui est réussi : ' + r.j.reussi + '\n\nDéfauts :\n' + JSON.stringify(r.j.defauts, null, 1) + '\n\nÀ la fin : essai complet en 2048, contrôles, avant_apres.jpg et COMPTE_RENDU.md à jour, avec pour chaque défaut : corrigé, réfuté (preuve) ou laissé (raison).', { label: 'correcteur:' + z.cle, model: 'claude-opus-5-6', effort: 'high', phase: 'Corrections' }).then(c => ({ zone: z.cle, auteur: r.rendu, juge: r.j, correction: c }))
    : { zone: z.cle, auteur: r && r.rendu, juge: r && r.j, correction: null },
)
return sorties
