export const meta = {
  name: 'modelise-cabine-tbm960',
  description: 'Refaire en très détaillé et en PBR 4K la cabine du TBM 960 : sièges passagers au niveau de la photo cible, garnitures et plafond, parois basses, table, sol et soute, avec un juge indépendant par zone',
  phases: [
    { title: 'Modélisation', detail: 'trois auteurs : sièges ; garnitures, plafond et hublots ; paroi basse, table, sol et soute' },
    { title: 'Jugement', detail: 'un juge neuf par zone, devant la photo cible et les photos du vrai 960' },
    { title: 'Corrections', detail: 'un correcteur par zone' },
  ],
}

const COMMUN = [
  'Tu travailles sur le TBM 960 du joueur pour Microsoft Flight Simulator 2024. T = H:/TBM 980/TBM 960/TBM projet tempo.',
  'AVANT TOUT, lis en entier, dans cet ordre : T/refonte/CONTRAT.md (consignes communes OBLIGATOIRES : dossiers, planches, bandes, géométrie, noms, niveaux, commandes, machine partagée, méthode, rendu) ; T/refonte/CONSIGNES_CABINE.md (ta mission exacte : fichiers, cotes, budgets, preuves demandées, règles communes aux trois auteurs de la cabine) ; T/refonte/sieges_cabine/CAHIER.md (examen, vingt constats avec preuves) ; T/cockpit_d/cabine/faits_cabine.md (cotes du vrai 960). Deux contre-examens arrivent dans T/refonte/contre_examen_1/ et contre_examen_2/ : dès qu’un CAHIER.md y existe, lis ce qu’il dit de la cabine.',
  'Le joueur a montré une photo de siège (T/pause_2412/retour_2512/cible_10_qualite_des_sieges.png) et a écrit : « tellement de qualité que je veux que mes sièges soient comme ça (la qualité, pas forcément la couleur) ». Ouvre-la en premier avec Read et garde-la à côté de chacun de tes rendus.',
  'LE PC EST TRÈS CHARGÉ (dix Blender ou plus, disque H: lent) : un seul Blender à toi à la fois, 4 Go de mémoire libre avant d’en lancer un ; les commandes de plus d’une minute en arrière-plan avec un journal ; pendant ce temps, écris la pièce suivante. Évite grep, find ou du sur de grands dossiers. Construis seulement les modules que tu changes. La forme en gris avant la matière, 1024 avant 2048.',
  'FICHIERS PARTAGÉS : n’y change que TES lignes, par un petit script Python « remplace ou s’arrête » (relire juste avant, l’ancien texte y est exactement une fois, écrire à côté, py_compile, os.replace). Jamais un fichier cassé, même une minute. Ne touche pas à exporter_fus.py, comportements_fus.py, verifier_export_fus.py, ni aux dossiers refonte/avion/projet et refonte/decoupe (un autre agent découpe le modèle en quatre, la cabine aura le sien) ; ni aux fichiers des portes, de l’escalier, du coffre, de l’issue de secours ; ni à T/cockpit_d (lecture seule).',
  'ORDRE : une pièce maîtresse menée jusqu’au bout et jugée devant la cible, puis les autres sur ce modèle. Ainsi, si tu es interrompu, ce qui existe est déjà au bon niveau.',
  'Ouvre chaque image avec Read et décris-la avant de corriger. Jamais l’outil advisor, jamais de sous-agent, jamais mcp__blender__*, jamais de téléchargement, jamais le jeu ni le dossier Community. N’arrête que tes propres programmes.',
  'Ton texte final est une donnée pour l’assembleur, pas un message au joueur : ce qui est fait et VÉRIFIÉ, ce qui reste faux ou estimé, les fichiers et fonctions changés, triangles avant et après par pièce, planches (tailles, remplissage, pixels par mm), nœuds nouveaux ou retirés, étapes exactes que l’assembleur doit lancer.',
].join('\n')

const ZONES = [
  {
    cle: 'sieges',
    fichiers: 'dans T/refonte/avion/src/fuselage/ : pieces_fus_sieges.py, et tes nouveaux fichiers dessins_fus_sieges.py et relief_sieges.py ; tes seules lignes dans finitions.py et patine_fus.py',
    essai: 'bash refonte/outils/essai_module.sh sieges sieges S 1024 dcupf (lis l’en-tête), puis regarde.py avec expo=.5 et lampes= comme dit dans CONSIGNES_CABINE.md',
    budget: 'quatre sièges, ceintures, pieds et accoudoirs : 74 500 triangles en tout (37 000 pour les deux intermédiaires, 36 000 pour les deux arrière, 1 500 pour l’accoudoir central)',
  },
  {
    cle: 'cabine_parois',
    fichiers: 'dans T/refonte/avion/src/fuselage/ : pieces_fus_cabine_parois.py, et tes nouveaux fichiers dessins_fus_cabine_parois.py ; dans pieces_fus_vitrage.py seulement les fonctions cadre_hublot, bord_interieur, pave et etiquette_pave ; tes seules lignes dans finitions.py et patine_fus.py',
    essai: 'bash refonte/outils/essai_module.sh cabine_parois cabine_parois C 1024 dcupf (lis l’en-tête ; ajoute vitrage pour les hublots), puis regarde.py avec expo=.5 et lampes= comme dit dans CONSIGNES_CABINE.md',
    budget: '23 600 triangles : garnitures hautes 9 000, plafond et ses équipements 6 000, cadres de hublot et commandes de teinte 5 000, arche et cadre de porte 3 600',
  },
  {
    cle: 'cabine_meubles',
    fichiers: 'dans T/refonte/avion/src/fuselage/ : pieces_fus_cabine_meubles.py, et ton nouveau fichier dessins_fus_cabine_meubles.py ; tes seules lignes dans finitions.py et patine_fus.py',
    essai: 'bash refonte/outils/essai_module.sh cabine_meubles cabine_meubles G 1024 dcupf (lis l’en-tête ; lettres répétées M et X), puis regarde.py avec expo=.5 et lampes= comme dit dans CONSIGNES_CABINE.md',
    budget: '27 900 triangles : paroi basse, tablettes et accoudoirs de paroi 10 000, pochette 1 500, table 3 500, meubles bas 3 000, écran et prises 2 500, moquette et rails 1 400, soute et filet 6 000',
  },
]

const DEFAUTS = {
  type: 'object',
  properties: {
    au_niveau: { type: 'boolean', description: 'vrai seulement si le joueur, sa photo cible à la main, ne trouverait plus rien de pauvre à 50 cm' },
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

const mission = z => '\n\nTA ZONE : « ' + z.cle + ' », décrite dans T/refonte/CONSIGNES_CABINE.md au chapitre du même nom. Dossier : T/refonte/' + z.cle + '/ (JOURNAL.md, images/, avant/, COMPTE_RENDU.md, avant_apres.jpg) ; essais : T/refonte/essais/' + z.cle + '*/.\nFichiers que tu peux écrire : ' + z.fichiers + '.\nEssai : ' + z.essai + '.\nBudget : ' + z.budget + '.'

const reprise = z => 'REPRISE. Cette zone est déjà bien avancée : ton prédécesseur a été arrêté en plein travail pour un simple changement de réglage. Ne recommence rien. Lis d’abord T/refonte/' + z.cle + '/PASSATION.md (résumé et derniers gestes), puis JOURNAL.md, A_LIRE_MAINTENANT.md et COMPTE_RENDU.md s’ils existent, et le chapitre 9 de T/refonte/CONTRAT.md. Vérifie que ses fichiers de pièces se lisent et que son dernier essai est entier, puis continue où il s’est arrêté et termine. Le PC est partagé : un calcul qui attend sa place part tout seul, ne le relance pas ; calculs longs en arrière-plan avec LIMITE=2400. T = H:/TBM 980/TBM 960/TBM projet tempo.\n\n'

const sorties = await pipeline(
  ZONES,
  z => agent(reprise(z) + COMMUN + mission(z) + '\n\nVa jusqu’au bout : première version complète, au moins trois tours devant la photo cible et les photos du vrai avion, contrôles, avant_apres.jpg, COMPTE_RENDU.md.', { label: 'auteur:' + z.cle, model: 'claude-opus-5-6', effort: 'high', phase: 'Modélisation' }),
  (rendu, z) => agent([
    'Tu es un juge indépendant et sévère. Quelqu’un vient de refaire une partie de la cabine du TBM 960 (Microsoft Flight Simulator 2024) : zone « ' + z.cle + ' ». Tu n’as pas participé. Ton but : trouver ce que le joueur verrait encore de pauvre, faux ou cassé, assis en cabine puis à 30 cm. Sa cible de qualité : la photo T/pause_2412/retour_2512/cible_10_qualite_des_sieges.png (ouvre-la en premier).',
    'T = H:/TBM 980/TBM 960/TBM projet tempo. Lis T/refonte/CONTRAT.md (commandes, règles de la machine partagée : elles valent pour toi), T/refonte/CONSIGNES_CABINE.md, T/refonte/sieges_cabine/CAHIER.md, T/cockpit_d/cabine/faits_cabine.md (cotes), puis T/refonte/' + z.cle + '/COMPTE_RENDU.md en dernier, APRÈS t’être fait ton avis sur les images. Tu ne modifies aucun fichier de pièces ; tu écris seulement dans T/refonte/' + z.cle + '/juge/ et dans ton propre essai T/refonte/essais/juge_' + z.cle + '/.',
    'Mission donnée à l’auteur :' + mission(z),
    'Fais TES propres rendus avec les textures finies : ' + z.essai + ' (ton dossier juge_' + z.cle + ', 2048) : la cible et le même cadrage côte à côte ; les photos calées du vrai 960 (ho_cabine, dh_cabine) ; un passager assis qui regarde devant, à côté, au plafond ; un joueur debout à la porte ouverte ; au moins six gros plans d’endroits que l’auteur n’a pas montrés. Ouvre-les. Vérifie aussi : cotes de faits_cabine.md (mesure-en dix), jours vers l’extérieur, faces à l’envers, pièces qui se traversent, coutures qui flottent ou plongent, textes à l’envers sur les pièces en miroir, textures étirées ou floues, grain trop fort ou invisible, saletés artificielles, couleurs différentes d’une pièce à l’autre, triangles.',
    'Le PC est très chargé : un seul Blender à toi à la fois, commandes longues en arrière-plan. Un défaut par ligne, prouvé par une image ou une mesure, classé par importance pour l’œil, douze au plus. Pas de défaut inventé : si c’est bon, dis-le. Ce que disait l’auteur (à vérifier, pas à croire) :\n' + String(rendu).slice(0, 6000),
    'Jamais l’outil advisor, ni sous-agent, ni mcp__blender__*, ni téléchargement.',
  ].join('\n\n'), { label: 'juge:' + z.cle, model: 'claude-sonnet-5-6', effort: 'high', phase: 'Jugement', schema: DEFAUTS }).then(j => ({ rendu, j })),
  (r, z) => r && r.j && r.j.defauts.length
    ? agent(COMMUN + mission(z) + '\n\nLa première version existe déjà : lis T/refonte/' + z.cle + '/JOURNAL.md et COMPTE_RENDU.md, puis corrige les défauts trouvés par un juge indépendant, tous les bloquants et importants, et les finitions tant qu’elles valent le coup. Si un défaut est faux, prouve-le par une image au lieu de le corriger. Après chaque correction, refais la vue du juge et ouvre-la. Ne casse pas ce qui est réussi : ' + r.j.reussi + '\n\nDéfauts :\n' + JSON.stringify(r.j.defauts, null, 1) + '\n\nÀ la fin : essai complet en 2048, contrôles, avant_apres.jpg et COMPTE_RENDU.md à jour, avec pour chaque défaut : corrigé, réfuté (preuve) ou laissé (raison).', { label: 'correcteur:' + z.cle, model: 'claude-opus-5-6', effort: 'high', phase: 'Corrections' }).then(c => ({ zone: z.cle, auteur: r.rendu, juge: r.j, correction: c }))
    : { zone: z.cle, auteur: r && r.rendu, juge: r && r.j, correction: null },
)
return sorties