export const meta = {
  name: 'modelise-moteur-tbm960',
  description: 'Refaire en très détaillé le compartiment moteur du TBM 960 : barre et portes du capot, tuyaux utiles, câbles et moteur, avec un juge indépendant par zone',
  phases: [
    { title: 'Modélisation', detail: 'trois auteurs : barre et portes du capot ; tuyaux, vannes et batterie ; câbles, équipements et moteur' },
    { title: 'Jugement', detail: 'un juge neuf par zone, devant la vidéo du vrai 960 et les images du joueur' },
    { title: 'Corrections', detail: 'un correcteur par zone' },
  ],
}

const COMMUN = [
  'Tu travailles sur le TBM 960 du joueur pour Microsoft Flight Simulator 2024. T = H:/TBM 980/TBM 960/TBM projet tempo.',
  'AVANT TOUT, lis en entier : T/refonte/CONTRAT.md (consignes communes OBLIGATOIRES : dossiers, planches, géométrie, noms, niveaux, commandes du moteur, machine partagée, méthode, rendu), puis T/refonte/moteur/CAHIER.md (examen du moteur : constats 1 à 6, listes, noms à garder), T/refonte/moteur/mesures_matieres.md, l’en-tête et les lignes de tes pièces dans T/refonte/moteur/inventaire_tubes.txt (200 tubes numérotés, avec verdict, points et raison), la partie « Règles de fabrication » de T/refonte/budget/CAHIER.md et T/refonte/avion/src/CONTRAT.md (repère, bibliothèque).',
  'Mots du joueur : « le moteur est à revoir, le tuyau sert à maintenir la barre. Évite les tuyaux qui ne servent à rien » ; « tous les objets 3D doivent atteindre un niveau très détaillé ». Il a joint deux images du TBM 930 d’Asobo (T/pause_2412/retour_2512/930_6_support_de_la_barre.png et 930_7_barre_du_capot.png) : elles donnent la richesse à atteindre ; la FORME suit le vrai TBM 960.',
  'Images du vrai 960 à ouvrir avec Read : T/refonte/outils/video_moteur/v846.png v854.png v865d.png v865g.png v873.png v874.png v876.png v877.png v906.png v934.png ; les planches comparées de l’examen T/refonte/moteur/*.png ; T/refs/moteur (manuel du constructeur), T/refs/capot, T/compartiment. Les caméras de ces images sont calées : option video= de regarde.py.',
  'FICHIERS PARTAGÉS À PLUSIEURS : pieces_alentour.py (tuyaux et câbles) et construire_moteur.py (table des pièces). Chacun n’y change que SES fonctions et SES lignes, par un petit script Python « remplace ou s’arrête » : relire le fichier juste avant, vérifier que l’ancien texte y est exactement une fois, écrire dans un fichier voisin, vérifier la syntaxe (py_compile) et la construction (forme_moteur.py sur tes fonctions), puis os.replace. Jamais d’éditeur sur ces deux fichiers, jamais un fichier cassé, même une minute. Si la construction complète échoue à cause d’un autre, attends deux minutes et recommence ; ne corrige pas le code d’un autre : écris-le dans ton compte rendu.',
  'D’autres fichiers appartiennent à l’auteur de la chaîne et des matières, qui travaille en même temps que toi : finitions.py, cuire_moteur.py, cuisson.py, peindre_moteur.py, decors.py (sauf ajout d’une étiquette à toi), exporter_moteur.py, atlas.py, geo.py. N’y touche pas. Matières nouvelles déjà utilisables (il en règle les valeurs) : "inox_tube" (tubes inox polis), "inox_soudure" (teinte dorée sur 3 à 6 mm de part et d’autre d’une soudure), "champagne" (corps de vannes), "silicone_gaine" (gaines rouges lisses et brillantes), "alu_barre", "vert_crochet", "olive_porte" (dedans des portes), "patin_beige". Il te faut une autre matière ou une bande répétée ? Demande-la dans T/refonte/chaine_moteur/DEMANDES.md (une ligne : nom, couleur sRVB mesurée, rugosité, image) et utilise en attendant la plus proche.',
  'Côtés des tubes : Ø 30 mm et plus 32 ; 20 à 30 : 24 ; 12 à 20 : 20 ; 8 à 12 : 16 ; 5 à 8 : 12 ; moins de 5 : 8. Assez de sections dans les coudes pour que la silhouette soit lisse à 40 cm. Pas de triangle pour ce que personne ne voit.',
  'Règle d’or des tuyaux : chaque tube part d’un raccord et arrive à un raccord, tenu par un collier ou une patte ; sinon il disparaît. Contrôle final obligatoire pour tes pièces : zéro bout libre, par calcul (T/refonte/moteur/travail/bouts*.py montrent la méthode).',
  'Le côté droit du compartiment n’a aucune photo du vrai : là, ne rien inventer de plus ; faire propre, logique et symétrique, et le dire [E].',
  'Travaille par tours courts : forme en secondes avec forme_moteur.py puis regarde.py dans le compartiment complet (contexte=), matière avec essai_moteur.sh en donnant tes pièces en cinquième argument (30 secondes : bash refonte/outils/essai_moteur.sh <zone> N 1024 dcupf PIECE1,PIECE2 ; les autres pièces de la planche restent vides : regarde alors avec contexte=$AP/projet/TBM960_MOTEUR.blend remplace=PIECE1,PIECE2). Ouvre chaque image avec Read et décris-la avant de corriger. Jamais l’outil advisor, jamais de sous-agent, jamais mcp__blender__*, jamais de téléchargement, jamais le jeu ni le dossier Community. N’arrête que tes propres programmes.',
  'Ton texte final est une donnée pour l’assembleur, pas un message au joueur : ce qui est fait et VÉRIFIÉ, ce qui reste faux ou estimé, les fichiers et fonctions changés, triangles avant et après par pièce, ce que l’assembleur doit savoir.',
].join('\n')

const ZONES = [
  {
    cle: 'barre_capot',
    fichiers: 'pieces_bati.py (entier), pieces_capot.py (tout sauf la forme extérieure du capot, de la prise d’air et des échappements, qui ne change pas), articulations.py (seulement le mouvement de TIGE_G/D et TIRANT_G/D), et dans construire_moteur.py les lignes de BATI_MOTEUR, SILENTBLOCS, RUBANS_BATI et du capot',
    essai: 'bash refonte/outils/essai_moteur.sh barre_capot NIK 1024 dcupf <tes pièces>',
    budget: 'BATI_MOTEUR 12 000 triangles, RUBANS_BATI 10 000, TIGE_G + TIGE_D 7 000, TIRANT_G + D 1 400, intérieur des deux portes 18 000, coupelle 300, au plus',
    texte: [
      'TA ZONE : tout ce qui tient la porte du capot, et la porte elle-même vue de dedans. Dossier : T/refonte/barre_capot/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md).',
      '1. LE PIED DE LA BARRE, des deux côtés : c’est la demande du joueur, la pièce la plus importante. Suis le tableau du constat 1 du cahier (coordonnées exactes) : la tige verte en Z, d’une pièce avec la barre, se coude, ENTRE dans le bas de la bouche ouverte du gros tube blanc, longe le fond, ressort par un trou net percé dessous ; l’épingle passe dans son bout percé, avec deux anneaux, un manchon serti et un câble fin gainé retenu à la barre par une languette vissée. On doit comprendre au premier regard que le tube tient la barre, comme sur la seconde 865 de la vidéo (05_pied_de_barre_865s.png) et sur l’image 930_6. Bouche du tube ronde, à paroi visible, sombre dedans, bien dégagée : le bras voisin recule (dans _struts, bout arrière de haut : (20,95 ; 10,40 ; s 68,4) → (20,01 ; 10,30 ; 68,4)) ; gousset blanc soudé entre tube et bras à partir de s 65,9. Supprime la pièce fixe CROCHET_TIRANT_G/D et sa rondelle inventée : rien ne reste sous le tube quand la barre s’en va. À droite : miroir. Rubans et colliers suivent le nouveau bras (dernier ruban s 64,7).',
      '2. LA BARRE : aluminium nu clair de haut en bas, deux tubes télescopiques nets (Ø 0,355 et 0,385 in gardés), rivets, languette, chape du haut soignée. Mouvement : à la fermeture le crochet doit sortir de la bouche sans traverser le tube ni le bras (il remonte puis recule au tout début), la barre rangée ne doit plus être noyée dans la porte : l’éloigner d’environ 0,5 in et tourner la tige d’un quart de tour pendant qu’elle coulisse ; agrafe noire et patin beige clair plus épais. Durée 3,33 s, noms de nœuds et d’animations inchangés. Vérifie k = 0, 0,02, 0,05, 0,1, 0,25, 0,5, 0,75, 0,95, 1 par images et par calcul de collision.',
      '3. BÂTI MOTEUR : tubes blancs brillants bien ronds (32 côtés), soudures aux nœuds, silentblocs et leurs vis, rubans bruns nets avec leurs bords, liens bleus dont la boucle et la queue sont crédibles. La petite ligne inox n123 en miroir à droite et ses deux colliers : supprimées. Arceau n113 en 32 côtés.',
      '4. DEDANS DES PORTES (constat 5, images 01, 15, 16 et 930_7) : un seul brun olive sombre (matière olive_porte), nervures rondes et douces avec leurs bords usés un peu plus clairs, sans bandes noires ni dents de scie ; semelles et raccords de tôle propres ; loquet avant deux fois plus étroit, crochet central au bec épais et poli avec têtes rondes claires, tringlerie visible seulement si elle a un rôle ; joint rouge continu tout autour, rond, plus clair, vers (195, 90, 95) à l’image ; charnière à piano verte sur toute la longueur avec son axe ; étiquettes bien posées ; coupelle gris-vert au dos de la prise d’air en demi-dôme [934]. Le bord de la porte montre son épaisseur et son retour.',
      'Vues obligatoires : video=854,865d,865g,874,877,846,934 avec etat=capot_g:1 (et capot_d:1 pour la droite), les angles des images 930_6 et 930_7, un gros plan à 30 cm de la bouche des deux côtés, la porte à mi-course, la barre rangée.',
    ].join('\n'),
  },
  {
    cle: 'tuyaux',
    fichiers: 'dans pieces_alentour.py les seules fonctions de l’air, des fluides et de la batterie : rayon_plenum, plenum, _bride_haute, _face_arriere_plenum, bride_prelevement, _bas, tubes_prelevement, colliers_prelevement, _repere_connecteur, _connecteur_actionneur, vannes_prelevement, ferrures_vertes, _froisse, _talus_caisson, _relief_caisson, _enveloppe_caisson, caisson, _embase, _pres, _helice, dans durites_avant et durites_arriere les lignes des gaines rouges, des gaines annelées et de leurs colliers (PAS les tresses), raccords_radiateur, radiateur_huile, grille_condenseur, climatisation_droite, et tout ce qui suit jusqu’à separateur (conduit d’admission, tuyère, équipements de prise, dégivrage de lèvre, sorties du séparateur) ; dans construire_moteur.py les lignes de ces pièces',
    essai: 'bash refonte/outils/essai_moteur.sh tuyaux NW 1024 dcupf <tes pièces>',
    budget: 'TUBES_PRELEVEMENT 12 000 triangles, VANNES + COLLIERS_PRELEVEMENT 23 000, GAINES_ANNELEES 15 000, GAINES_ANTIFEU 13 000, CAISSON_ISOLE + FERRURES 10 000, au plus ; les autres : pas plus que maintenant',
    texte: [
      'TA ZONE : tout ce qui conduit de l’air ou un fluide, les vannes, le caisson de la batterie, les prises d’air. Dossier : T/refonte/tuyaux/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md).',
      '1. REMETTRE LE BULBE ET LE VENTURI INOX entre la vanne horizontale et le collier en V (image 02) : ils sont fabriqués mais effacés à l’export parce que la coque est ouverte et se retourne. Fais des coques FERMÉES, normales vers l’extérieur ; même chose pour la lèvre de la gaine crème, les colliers de durites, le ressort noir n215, les bords noirs du caisson. Retire de la source la boîte crème de ferrures_vertes (l. 420 environ) : la vidéo ne montre rien là.',
      '2. TUBES INOX : dessin exact de la vidéo, section qui change vraiment (soufflets, rotules, évasements, piquages), soudures orbitales visibles (petit cordon, teinte dorée inox_soudure), colliers en V avec leur vis en T, brides à quatre vis d’épaisseur vraie. Plus ronds et presque miroir.',
      '3. VANNES : corps champagne brossé, arêtes nettes puis cassées, capots, vis, plaque signalétique, actionneur avec son connecteur et son câble ; la croix grise et ses brides ; n138 (commande de vanne) et n132 (gros tube d’air) raccordés ; jambe verte n139 vissée sur un support ; ferrures vertes avec leurs trous, plis et rivets.',
      '4. GAINES : rouges en silicone lisse, brillant, légèrement plissé aux coudes, sans relief tissé, avec leur marquage blanc et leurs colliers à vis ; noires annelées à vraies ondulations visibles sur la silhouette là où l’œil s’approche (le relief ailleurs) ; grosse gaine basse à spire blanche n162 raccordée aux deux bouts : à l’arrière dans la deuxième bouche de la batterie (18,25 ; −4,45 ; s 55,5), à l’avant fixée au cadre ; n159 écartée du compresseur (8,07 ; 10,20 ; s 52,85).',
      '5. BATTERIE : caisson habillé d’aluminium gaufré, avec le pli vertical et la bosse des arêtes [877], ourlets, bouches et leurs colliers.',
      '6. Tous les tubes de tes pièces dans l’inventaire : RACCORDER raccordés, RETOUCHER retouchés, SUPPRIMER et DÉJÀ ABSENT retirés de la source, GARDER gardés mais lissés selon leur diamètre. Tableau numéro par numéro dans ton compte rendu.',
      'Vues obligatoires : video=854,865d,865g,873,874,876,877,906 avec etat=capot_g:1, une vue du dessus, une du côté droit (capot_d:1), quatre gros plans à 30 cm (croix de vanne, coude inox du bas, batterie, gaine rouge).',
    ].join('\n'),
  },
  {
    cle: 'cables_moteur',
    fichiers: 'pieces_moteur.py (entier) ; dans pieces_alentour.py les seules fonctions électriques et mécaniques : dans durites_avant et durites_arriere les lignes des TRESSES, alternateur_secours, _clim, _conge, _tete_hexa, _support_clim, cables_clim, compresseur_clim, bras_tendeur, courroies, demarreur_generateur, vanne_cloison, ressort_simple, boitiers_divers, longeron, _en_u, faisceaux_cloison, cloison_pare_feu et ses aides (à partir de OUV_CLOISON) ; dans construire_moteur.py les lignes de ces pièces et de tout le module MOTEUR',
    essai: 'bash refonte/outils/essai_moteur.sh cables_moteur MN 1024 dcupf <tes pièces>',
    budget: 'TRESSES + FAISCEAUX + FAISCEAUX_CLOISON + CONNECTEURS 28 500 triangles ; DEMARREUR + BOITIER_ALLUMAGE + BRAS_TENDEUR + REGULATEUR_CARBURANT 19 000 ; ALTERNATEUR + COMPRESSEUR 26 000 ; CLOISON_PAREFEU 17 000 ; MOTEUR_ARRIERE 19 000 ; MOTEUR_AVANT 1 000 ; MOTEUR_OUVERTURES 18 000, au plus',
    texte: [
      'TA ZONE : les câbles, les tresses, les connecteurs, les équipements électriques et mécaniques, et le moteur PT6E-66XT lui-même. Dossier : T/refonte/cables_moteur/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md).',
      '1. CÂBLES : chacun part d’un connecteur ou d’une borne et y arrive. Câbles noirs du démarreur n184, 187, 190, 193 avec cosses serties sur les bornes (7,09 ; 4,55 ; s 65,3 à 67,5), doublons n155 à 158 supprimés ; petites tresses vertes n194 à 196 sur leur bornier ; grosse tresse verte n163 prolongée le long de l’arceau jusqu’à un connecteur, écartée de 0,3 à 0,4 in vers le moteur avec n166 entre s 51 et 54 (le bras gauche du bâti recule de 0,8 in, voir constat 1) ; n170, 173, 176 qui sortent de la gaine crème n169 et restent séparés, filets blancs n171, 172, 174, 175, 177, 178 supprimés (peints) ; n168 derrière l’arceau ; n211, 212 au dos des grands connecteurs ; allumeurs n94/39 et n95/37 joints ; n104, 105 joints à la sonde ; n145, 147, 152, 153, 179, 199, 200, 201, 210 : raccord dessiné selon l’inventaire.',
      '2. FINESSE : connecteurs circulaires à bague moletée et corps nickelé, manchons thermorétractés, tresses à vraie section et attaches, colliers à sangle, borniers avec leurs écrous et leurs capuchons rouges ; tresse verte dont le motif suit le câble.',
      '3. ÉQUIPEMENTS : démarreur, alternateur de secours, compresseur de climatisation, tendeur et courroies, boîtier d’allumage, régulateur, silentblocs : remettre les morceaux effacés à l’export (coques ouvertes retournées : fais-les fermées), arêtes cassées, vraies vis, plaques lisibles ; une ligne de fonction pour chaque pièce.',
      '4. MOTEUR : ce que l’on voit par les portes ouvertes doit être très fin (boîtier d’accessoires, réservoir d’huile, voyant, bouchon et jauge, carter, injecteurs, rampes, allumeurs) ; ce que personne ne voit, même porte ouverte, par la prise d’air, l’échappement ou le puits de train, disparaît de la source (réducteur, bride C, cloisons, régulateur d’hélice : vérifie avant avec refonte/outils/vues_moteur.py et le regard par le puits). BOUCHON_HUILE garde son nœud, sa position et son mouvement.',
      '5. CLOISON PARE-FEU : tôle inox, passe-cloisons et rivets utiles, propre.',
      '6. Tous les tubes de tes pièces dans l’inventaire : même règle (raccordés, retouchés, retirés, gardés et lissés), tableau numéro par numéro dans ton compte rendu.',
      'Vues obligatoires : video=854,865d,865g,873,874,876,877,906 avec etat=capot_g:1, le côté droit (capot_d:1), le dessus, quatre gros plans à 30 cm (démarreur et ses câbles, alternateur, connecteurs du boîtier d’allumage, bouchon d’huile).',
    ].join('\n'),
  },
]

const DEFAUTS = {
  type: 'object',
  properties: {
    au_niveau: { type: 'boolean', description: 'vrai seulement si un joueur exigeant ne trouverait plus rien de gênant à 50 cm, capot ouvert' },
    note_sur_10: { type: 'number' },
    images: { type: 'array', items: { type: 'string' }, description: 'chemins des images que tu as faites et ouvertes' },
    defauts: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          gravite: { type: 'string', enum: ['bloquant', 'important', 'finition'] },
          ou: { type: 'string', description: 'pièce, position en pouces, image' },
          constat: { type: 'string' },
          reference: { type: 'string', description: 'image de la vidéo, manuel ou mesure qui le prouve' },
          correction: { type: 'string' },
        },
        required: ['gravite', 'ou', 'constat', 'correction'],
      },
    },
    reussi: { type: 'string', description: 'ce qui est vraiment bon et ne doit plus bouger' },
  },
  required: ['au_niveau', 'note_sur_10', 'defauts', 'reussi'],
}

const droits = z => '\n\nFichiers que tu peux écrire (dans T/refonte/avion/src/) : ' + z.fichiers + '. Essai : ' + z.essai + '. Budget : ' + z.budget + '.'

const reprise = z => 'REPRISE. Cette zone est déjà bien avancée : ton prédécesseur a été arrêté en plein travail pour un simple changement de réglage. Ne recommence rien. Lis d’abord T/refonte/' + z.cle + '/PASSATION.md (résumé et derniers gestes), puis JOURNAL.md, A_LIRE_MAINTENANT.md et COMPTE_RENDU.md s’ils existent, et le chapitre 9 de T/refonte/CONTRAT.md. Vérifie que ses fichiers de pièces se lisent et que son dernier essai est entier, puis continue où il s’est arrêté et termine. Le PC est partagé : un calcul qui attend sa place part tout seul, ne le relance pas ; calculs longs en arrière-plan avec LIMITE=2400. T = H:/TBM 980/TBM 960/TBM projet tempo.\n\n'

const sorties = await pipeline(
  ZONES,
  z => agent(reprise(z) + COMMUN + '\n\n' + z.texte + droits(z) + '\n\nVa jusqu’au bout : première version complète, au moins trois tours devant les images du vrai avion, contrôles, avant_apres.jpg, COMPTE_RENDU.md.', { label: 'auteur:' + z.cle, model: 'claude-opus-5-6', effort: 'high', phase: 'Modélisation' }),
  (rendu, z) => agent([
    'Tu es un juge indépendant et sévère. Quelqu’un vient de refaire une partie du compartiment moteur du TBM 960 (Microsoft Flight Simulator 2024) : zone « ' + z.cle + ' ». Tu n’as pas participé. Ton but : trouver ce qu’un joueur exigeant verrait encore de faux, pauvre, inutile ou cassé, capot ouvert, à 1 m puis à 30 cm.',
    'T = H:/TBM 980/TBM 960/TBM projet tempo. Lis T/refonte/CONTRAT.md (commandes, règles de la machine partagée : elles valent pour toi), T/refonte/moteur/CAHIER.md, puis T/refonte/' + z.cle + '/COMPTE_RENDU.md en dernier, APRÈS t’être fait ton avis sur les images. Tu ne modifies aucun fichier de pièces ; tu écris seulement dans T/refonte/' + z.cle + '/juge/ et dans ton propre essai T/refonte/essais/juge_' + z.cle + '/.',
    'Mission donnée à l’auteur :\n' + z.texte,
    'Fais TES propres rendus avec refonte/outils/regarde.py : construis d’abord ton essai complet en 2048 (bash refonte/outils/essai_moteur.sh juge_' + z.cle + ' <lettres de la zone> 2048 dcupf, en arrière-plan, plusieurs minutes), puis mêmes caméras que la vidéo du vrai 960, mêmes angles que les images 930_6 et 930_7 du joueur, et au moins six gros plans d’endroits que l’auteur n’a pas montrés, à gauche et à droite. Mets-les côte à côte avec cote.py et ouvre-les. Vérifie aussi : tuyaux ou câbles qui finissent dans le vide, pièces sans rôle, trous, faces à l’envers, pièces flottantes ou qui se traversent, portes à 0, 0,1, 0,5 et 1, noms et mouvements gardés, triangles, textures étirées ou floues, étiquettes illisibles.',
    'Un défaut par ligne, prouvé par une image ou une mesure, classé par importance pour l’œil, douze au plus. Pas de défaut inventé : si c’est bon, dis-le. Ce que disait l’auteur (à vérifier, pas à croire) :\n' + String(rendu).slice(0, 6000),
    'Jamais l’outil advisor, ni sous-agent, ni mcp__blender__*, ni téléchargement.',
  ].join('\n\n'), { label: 'juge:' + z.cle, model: 'claude-sonnet-5-6', effort: 'high', phase: 'Jugement', schema: DEFAUTS }).then(j => ({ rendu, j })),
  (r, z) => r && r.j && r.j.defauts.length
    ? agent(COMMUN + '\n\n' + z.texte + droits(z) + '\n\nLa première version existe déjà : lis T/refonte/' + z.cle + '/JOURNAL.md et COMPTE_RENDU.md, puis corrige les défauts trouvés par un juge indépendant, tous les bloquants et importants, et les finitions tant qu’elles valent le coup. Si un défaut est faux, prouve-le par une image au lieu de le corriger. Après chaque correction, refais la vue du juge et ouvre-la. Ne casse pas ce qui est réussi : ' + r.j.reussi + '\n\nDéfauts :\n' + JSON.stringify(r.j.defauts, null, 1) + '\n\nÀ la fin : essai complet en 2048, contrôles, avant_apres.jpg et COMPTE_RENDU.md à jour, avec pour chaque défaut : corrigé, réfuté (preuve) ou laissé (raison).', { label: 'correcteur:' + z.cle, model: 'claude-opus-5-6', effort: 'high', phase: 'Corrections' }).then(c => ({ zone: z.cle, auteur: r.rendu, juge: r.j, correction: c }))
    : { zone: z.cle, auteur: r && r.rendu, juge: r && r.j, correction: null },
)
return sorties