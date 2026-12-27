export const meta = {
  name: 'fabrique-guinault-gb23',
  description: 'Fabriquer le groupe de parc Guinault GB2/3 très détaillé (4K, moteur diesel, câble animé) à la place de l’ancien groupe',
  phases: [
    { title: 'Fabrication', detail: 'six auteurs : carrosserie, châssis, moteur, pupitre, câble, marquages et comportements' },
    { title: 'Assemblage', detail: 'réunir, ajuster les limites, cuire et peindre en 4K, niveaux de détail, export' },
    { title: 'Mécanique', detail: 'sol en pente, câble à os, comportements sur le modèle exporté' },
    { title: 'Contrôle', detail: 'relecture indépendante contre le plan, la photo et le modèle fourni' },
    { title: 'Corrections', detail: 'corriger les défauts confirmés et refaire l’export' },
  ],
}
const T = 'H:/TBM 980/TBM 960/TBM projet tempo'
const W = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad'
const COMMUN = `
Travail : le groupe de parc Guinault GB2/3 d'un TBM 960 pour Microsoft Flight Simulator 2024 (famille « gb23 » de l'atelier). La personne a fourni un modèle simple ; elle veut « un niveau très détaillé », en PBR 4K, et « évite les tuyaux qui ne servent à rien ».
Dossiers : T = ${T} ; atelier = T/atelier (le même dossier que ${W}/atelier) ; FD = T/atelier/gb23 ; TR = T/atelier/travail/gb23.
Première ligne de CHAQUE commande bash : . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gb23     (elle définit $SP $W $PY $B52 $O $CO $FD $TR et la fonction bl). Dernière : cd "/h/TBM 980/TBM 960".
Lis d'abord EN ENTIER, dans cet ordre : FD/../CONTRAT.md (règles de l'atelier, bibliothèque, commandes), FD/CAHIER.md, FD/cotes_gb23.py, FD/famille.py, puis ta fiche. Ouvre avec l'outil Read toutes les images citées et note ce que tu vois avant de modéliser ; agrandis les morceaux utiles (Pillow, recadrage dans TR/<module>/).
Règles fermes : n'écris que tes fichiers (contrat, partie 1) ; jamais bpy.ops.wm.read_factory_settings, read_homefile ni save_userpref ; aucun outil mcp__blender__*, aucun navigateur, aucun téléchargement, aucun sous-agent, aucun dossier voisin de « H:/TBM 980/TBM 960 » ; ne touche ni au jeu, ni à T/avion, ni au dossier d'installation ; n'arrête que tes propres processus. La machine sert à son propriétaire : la mémoire est limitée, les outils de l'atelier font la queue tout seuls ; regroupe tes vues dans une même commande.
Commandes courtes : vise moins de deux minutes par commande ; une commande plus longue va en arrière-plan ou reçoit timeout 600000 ; lance ensemble, dans un même message, celles qui ne dépendent pas l'une de l'autre. N'enlève aucune vérification pour aller plus vite.
Enregistre ton travail au fur et à mesure (le fichier du module doit toujours se construire). Garde deux ou trois belles images d'avancement, matières visibles, sous le nom TR/<module>/vues/avancement_*.png : elles seront montrées à la personne.
Honnêteté : ce qui est deviné est marqué [E] ; ne déclare vérifié que ce que tu as vraiment vérifié ; dis ce qui reste faux.`
const RAPPORT = { type: 'object', additionalProperties: false, required: ['fichiers', 'triangles', 'fait', 'estime', 'reste', 'pour_les_voisins', 'images'], properties: {
  fichiers: { type: 'array', items: { type: 'string' } }, triangles: { type: 'number' },
  fait: { type: 'array', items: { type: 'string' }, description: 'ce qui est fait et vérifié, avec la preuve en quelques mots' },
  estime: { type: 'array', items: { type: 'string' } }, reste: { type: 'array', items: { type: 'string' }, description: 'défauts connus, points non vérifiés' },
  pour_les_voisins: { type: 'array', items: { type: 'string' }, description: 'cotes, noms, boîtes de clic, réglages que les autres ou l’assemblage doivent reprendre' },
  images: { type: 'array', items: { type: 'string' }, description: 'chemins complets des meilleures images' } } }
const AUTEURS = [
  ['carrosserie', 'Tu es tôlier : capot qui s’ouvre avec charnières, vérin et grenouillères, grand bac, bac gauche à persiennes.'],
  ['chassis', 'Tu es mécanicien-soudeur : cadre en tube, arceaux, plateau, batterie, essieu, trois roues, fourche et timon.'],
  ['moteur', 'Tu es motoriste : diesel Lombardini 15 LD, alternateur, échappement, faisceaux utiles.'],
  ['pupitre', 'Tu es tableautier : caisson, face des commandes, cadrans à aiguilles, boutons, voyants, clé, couvercle, et leurs étiquettes très nettes.'],
  ['cable', 'Tu es câbleur : câble suspendu à os jusqu’à la prise de l’avion, fiche MS25488 rouge, logement, rouleaux dans les deux bacs.'],
  ['marquages', 'Tu fais les marquages (parties A), les comportements MSFS 2024 (partie B) et le son du diesel (partie C) de la fiche. Commence par B et C : elles ne dépendent pas des voisins ; pose les étiquettes quand les pièces porteuses existent (les autres auteurs travaillent en même temps que toi).'],
]
phase('Fabrication')
const modules = await parallel(AUTEURS.map(([m, role]) => () => agent(`${role}
Module « ${m} » : ta fiche est FD/fiches/${m}.md.
${COMMUN}
Méthode : première version complète assez tôt, puis au moins trois tours « comparer aux références sous le même angle, corriger ». Contrôle : controle.py sans erreur, collisions.py et croise.py avec les voisins déjà livrés, mouvement.py et articulation.py. Budget de triangles de la fiche : un maximum.
Ta réponse finale est un compte rendu pour l'assembleur.`, { label: m, phase: 'Fabrication', schema: RAPPORT }).then(r => ({ module: m, ...(r || { absent: true }) }))))
const faits = modules.filter(Boolean)
log(`${faits.filter(m => !m.absent).length} modules sur ${AUTEURS.length} rendus`)

phase('Assemblage')
const assemblage = await agent(`Tu assembles les six modules du groupe de parc Guinault GB2/3, tu les rends cohérents, et tu produis le modèle exporté pour MSFS 2024.
${COMMUN}
Exception aux règles : tu as le droit de corriger les fichiers de tous les modules de FD, de compléter FD/famille.py (REGLAGES, LOINTAINS, SEPARES, CLICS, MINI, budgets par niveau) et FD/cotes_gb23.py, et d'écrire FD/patine_gb23.py. Ne modifie pas atelier/commun (d'autres familles s'en servent) : si un outil commun ne convient pas, écris une variante dans FD/outils.
Comptes rendus des auteurs : ${JSON.stringify(faits)}
Étapes :
1. chaine.sh gb23 (T/atelier/chaine.sh : dessine, construit, cuit, peint, etiquettes, finit, faces, exporte, verifie ; lis-le, et regarde comment la famille gpu et la famille aile s'en sont servies : atelier/gpu, atelier/aile, journaux dans atelier/travail/*/journaux). Lance les étapes longues en arrière-plan avec leur journal.
2. Limites entre modules : croise.py et collisions.py sur tout l'ensemble, dans tous les états utiles (capot+timon, cable, approche, commandes) ; pièces qui flottent, qui se traversent, faces confondues, raccords manquants, câbles et tuyaux sans bout ou sans fonction (à supprimer). Corrige.
3. Ressemblance : superpose les vues D, AV et AR au plan (FD/outils/plan.py) et mets côte à côte nos vues PHOTO, FOURNI, FOURNI_AR et les images de référence ; corrige les écarts de forme, de couleur et de proportion. Le résultat doit être nettement plus riche que le modèle fourni et le rappeler au premier regard.
4. Textures : deux planches 4096 (couleur, normale, occlusion-rugosité-métal), étiquettes 4096 nettes ; densité ≈ 2 pixels par mm ou plus sur les tôles vues ; patine d'un matériel récent bien entretenu (FD/patine_gb23.py, modèle atelier/gpu/patine_gpu.py) ; pas de couture ni d'étirement visibles.
5. Cinq niveaux de détail qui tiennent (roues rondes, pas de trou, silhouette), nœuds animés gardés, faces jamais vues retirées, boîtes de clic invisibles (CLICS) pour : prise du câble ou fiche, capot, timon, clé, bouton 28 V, bouton 400 Hz, RESET, arrêt d'urgence, trois roues.
6. Câble à os : dans le glTF exporté, la position de repos de chaque os doit être celle de la liaison (matrice globale du nœud × inverseBindMatrix = identité à 1e-3 près) et l'animation GPU_CABLE doit donner la forme rangée à l'image 0. Vérifie-le par le calcul sur le fichier.
7. Images finales dans TR/ensemble/vues : PHOTO, FOURNI, FOURNI_AR, PUPITRE (allumé), MOTEUR (capot ouvert, timon baissé), ARRIERE, AVION et AVION_BAS avec FD/refs/avion.blend et câble branché, en 1600 pixels.
Écris TR/ASSEMBLAGE.md (ce qui est fait, chiffres par niveau, tailles des textures, défauts restants, comment relancer). Ta réponse finale est un compte rendu.`, { label: 'assemblage', phase: 'Assemblage', schema: { type: 'object', additionalProperties: false, required: ['dossier_modele', 'triangles_par_niveau', 'textures', 'corrections', 'reste', 'images'], properties: { dossier_modele: { type: 'string' }, triangles_par_niveau: { type: 'array', items: { type: 'number' } }, textures: { type: 'array', items: { type: 'string' } }, corrections: { type: 'array', items: { type: 'string' } }, reste: { type: 'array', items: { type: 'string' } }, images: { type: 'array', items: { type: 'string' } } } } })

const DEFAUTS = { type: 'object', additionalProperties: false, required: ['resume', 'defauts', 'verifie'], properties: { resume: { type: 'string' }, verifie: { type: 'array', items: { type: 'string' } }, defauts: { type: 'array', items: { type: 'object', additionalProperties: false, required: ['gravite', 'ou', 'quoi', 'preuve', 'remede'], properties: { gravite: { enum: ['bloquant', 'visible', 'mineur'] }, ou: { type: 'string' }, quoi: { type: 'string' }, preuve: { type: 'string' }, remede: { type: 'string' } } } } } }
const suite = await parallel([
  () => agent(`Tu rends le chariot Guinault assemblé vraiment utilisable dans MSFS 2024 : sol en pente, câble qui reste à la prise, comportements justes sur les noms réels.
${COMMUN}
Compte rendu de l'assemblage : ${JSON.stringify(assemblage)}
Compte rendu de l'auteur des comportements : ${JSON.stringify(faits.find(m => m.module === 'marquages') || null)} ; du câble : ${JSON.stringify(faits.find(m => m.module === 'cable') || null)}
À faire, dans FD/outils et FD/comportements_gb23.py seulement :
1. FD/outils/sol_gb23.py : post-traitement des glTF exportés, sur le modèle de T/avion/src/cable_suspendu.py (à lire en entier, avec T/avion/src/gltf_np.py) : trois nœuds au-dessus du chariot, animations GPU_SOL_HAUTEUR, GPU_SOL_ROULIS, GPU_SOL_TANGAGE pour trois roues ; et pour chaque os du câble, des nœuds supplémentaires qui suivent la bouche du chariot au trou et ne bougent pas à la prise (part décroissante le long du câble ; roulis et tangage déplacent aussi la bouche de côté). Vérifie par le calcul, aux bornes et aux états cable = 0, .3, .7, 1 : fiche immobile à la prise à 1 mm près quand elle est branchée, fiche dans son logement quand elle est rangée, câble sans rupture, dessous des trois roues sur le plan demandé.
2. Essaie comportements_gb23.py sur la liste réelle des nœuds et des animations du modèle exporté ; relis chaque code RPN (pile, unités, portée L:1) ; joue la suite complète dans un petit simulateur de RPN écrit en Python (départ, branchement, démarrage du diesel, alimentation, débranchement, départ de l'avion, arrêt d'urgence, capot demandé pendant que le timon est dressé) et montre la chronologie obtenue ; vérifie le XML et les noms de gabarits d'après la documentation locale du SDK (C:/MSFS 2024 SDK) et les fichiers que le paquet utilise déjà.
3. Écris TR/MECANIQUE.md : commande exacte à lancer après chaque export, chronologie, bornes, et la liste des autres fichiers du paquet T/avion (sans les modifier) où l'ancien groupe est cité, avec le texte exact à remplacer (tablette, listes de vérification, écrans, LISEZMOI, sons).
Ta réponse finale est un compte rendu.`, { label: 'mécanique', model: 'claude-opus-5-6', effort: 'high', phase: 'Mécanique', schema: RAPPORT }),
  () => agent(`Tu es relecteur indépendant et sévère. On te présente un groupe de parc Guinault GB2/3 refait « très détaillé » en PBR 4K pour MSFS 2024. Ton but est de trouver ce qui est faux, laid, manquant ou fragile ; pas de confirmer.
${COMMUN}
Tu ne modifies aucun fichier de l'atelier ; tes essais vont dans TR/controle/.
Compte rendu de l'assemblage (à vérifier, pas à croire) : ${JSON.stringify(assemblage)}
Regarde toi-même, avec tes propres rendus du modèle exporté ou de l'ensemble : (a) formes contre le plan coté (plan.py, trois vues) et contre la photo du vrai ; (b) ressemblance avec le modèle de la personne (FD/refs/fourni_*.png) : couleurs, logos, pupitre, proportions ; (c) niveau de détail de près, à 40 cm : pupitre lisible, cadrans et aiguilles (échelle juste sous l'aiguille à 0, .5 et 1), vis, soudures, roues, moteur capot ouvert, fiche ; (d) tuyaux et câbles : chacun a-t-il deux bouts et une fonction ? ; (e) mouvements : capot, timon, câble de 0 à 1, roues, boutons : traversées, sauts, câble qui s'étire, fiche dans la prise de l'avion ; (f) technique : textures 4096 réellement nettes, coutures, étirements, trous et faces retournées, niveaux de détail 1 à 4, matériaux et noms, position de repos des os, taille des boîtes de clic, poids en mémoire.
Classe chaque défaut (bloquant, visible, mineur) avec une preuve (image enregistrée ou mesure) et un remède précis. Ne signale que ce que tu as constaté.`, { label: 'contrôle', model: 'claude-sonnet-5-6', effort: 'high', phase: 'Contrôle', schema: DEFAUTS }),
])

phase('Corrections')
const fin = await agent(`Tu corriges le groupe de parc Guinault GB2/3 après une relecture indépendante, puis tu refais l'export complet.
${COMMUN}
Exception aux règles : tu peux modifier tous les fichiers de FD (pas atelier/commun).
Compte rendu de l'assemblage : ${JSON.stringify(assemblage)}
Mécanique : ${JSON.stringify(suite[0])}
Relecture : ${JSON.stringify(suite[1])}
Vérifie chaque défaut avant de le corriger (un relecteur peut se tromper : dis alors pourquoi, avec la preuve). Corrige tous les défauts bloquants et visibles, et les mineurs qui se corrigent vite. Relance construction, cuisson, peinture, export et FD/outils/sol_gb23.py (TR/MECANIQUE.md dit comment), puis refais les contrôles : controle, croise, verifie, os du câble, XML des comportements. Refais les images finales de TR/ensemble/vues (mêmes noms, 1600 pixels) et une planche « avant (modèle fourni) / après (le nôtre) » aux mêmes cadrages : TR/ensemble/vues/avant_apres.png.
Mets à jour TR/ASSEMBLAGE.md. Ta réponse finale : compte rendu honnête, défaut par défaut.`, { label: 'corrections', model: 'claude-opus-5-6', effort: 'high', phase: 'Corrections', schema: { type: 'object', additionalProperties: false, required: ['corriges', 'refuses', 'reste', 'triangles_par_niveau', 'dossier_modele', 'images'], properties: { corriges: { type: 'array', items: { type: 'string' } }, refuses: { type: 'array', items: { type: 'string' } }, reste: { type: 'array', items: { type: 'string' } }, triangles_par_niveau: { type: 'array', items: { type: 'number' } }, dossier_modele: { type: 'string' }, images: { type: 'array', items: { type: 'string' } } } } })
return { modules: faits, assemblage, mecanique: suite[0], controle: suite[1], fin }