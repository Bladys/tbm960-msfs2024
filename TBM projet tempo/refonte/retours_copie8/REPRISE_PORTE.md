# Reprise de la porte et du plafond (pause du 28/12 01 h 09, à la demande de l'utilisateur)
Rien n'est compilé ni installé : le jeu a toujours la copie 8. Demander un « oui » avant la copie 9.

## Demandes en cours (mots de l'utilisateur)
1. « Sur le projet d'origine apporte de modification la porte et au panel over head (les boutons ne sont pas droit) » ; « Si il le faut refaire encore une fois completement la porte selon les ref réel du tbm 960 ».
2. NOUVEAU : « D'ailleurs quand je démarre une session avec l'avion, cette barre la doit toujours être baisser et si le joueur ne la pas fais quand il a fini son vol , l'avions sauvegarde tout ce qui a touché, "state saving" » (barre jaune et noire ELECTRIC POWER = SUP_011 / BARRE_SECOURS). Compris et dit ainsi : baissée au premier départ, ensuite le cockpit revient comme il a été laissé. PAS COMMENCÉ. Piste : cockpit_d/comportements/outils/ecrit_commandes.py l. 23 (repos="NORMAL", zones ISOLE=BAS / NORMAL=HAUT), l'usure (SYS_USURE) garde déjà des valeurs d'un vol à l'autre ; attention au départ moteur tournant sur la piste : barre levée obligatoire.

## Plafond : FINI dans les sources, image avant/après envoyée
- Cause : axe de la classe Bombe pas d'équerre. repere.py corrigé (ne jamais relancer plafond/pose_repere.py).
- Bord libre du plafond : il avait glissé de 4,6 mm ; figé (convertit.py, fonction bord_libre), coque_bas et coque_haut réécrites APRÈS l'export de 00 h 37 : **refaire l'export du cockpit** (bash refonte/retours_copie6/console/suite.sh export).
- controle.py : 1 échec, le voulu (CKP_COQUE_ALBD). Son en trop avio_more_than_ten_miles.wav rangé dans sons_ecartes.
- Vues : plafond/vue_plafond.py avant|apres tout gauche milieu droite ; planche plafond/avant_apres_plafond.jpg.

## Porte : forme bonne, module construit une fois (65 pièces, 164 589 triangles), finitions à faire
- Sources : refonte/porte6/src/pieces6_porte8.py (garniture basse, poche, accoudoir, îlot, aérateur, platine), pieces6_porte.py, pieces6_fente.py (fente fine : LARG 3,8, LONG 77, L_P 3, H_P 0,10).
- **Déjà corrigé dans les sources mais PAS reconstruit** (ecrit9.py, ne pas relancer) : plan exact autour de la bague de l'aérateur, trait noir du pli retiré, pied du S descendu (à refaire, voir plus bas), relief de la plaque de la fente presque nul.
- Reste à faire :
  a. corne au pied du bord en S : le pli passe à y 4,27 (a -124,8), 4,12 (a -123,2), 4,20 (a -121,6) ; BORD_S doit partir de y 4,27 et ne jamais descendre sous le pli.
  b. bout arrière froissé : retour() doit finir à a1 = -141,15 en plongeant (e -1,2 au bout, +0,5 vers w = 0,86), et cache() s'étendre à a > -140,7 pour y 2,3 à 3,9.
  c. bouton de matière en haut de la fente de l'accoudoir : décalage de la colonne jf plus progressif (0, 0, .03, .10, .20, puis .30).
  d. côté avant de l'îlot anguleux : lisser la ligne de pied F dans _tourne() puis la reposer sur le panneau.
  e. platine de la tirette à lever de 0,03 po ; bande sombre sous la ceinture : 58/38 mm à passer vers 72/48.
  f. jour noir sous l'avant de l'accoudoir : CAPOT haut .92 et toit 22.3, à garder seulement si ouvre.py ne voit aucun contact.
- Essais rapides sans Blender : porte/essai_np.py puis porte/apercu.py [zoom] ; porte/essai_fente.py g|d.
- Dans Blender : bash refonte/porte6/montage.sh porte_pilote (4 min 15), puis sort_module.py -> module.npz, puis porte/apercu_mod.py photo|ilot|n964|libre|bas|bout|pied (8 s chacun). La couture est un décalque transparent : normal qu'elle soit bonne même si un aperçu la montre pleine.
- Ensuite : poser_porte.sh, reunion.sh, semis6.py, cuissons.sh P puis C et les lettres annoncées, scripts suite, joint_gltf.py, export cockpit, contrôles (ouvre.py, traverse.py, jours.py, controle.py), une vérification indépendante Sonnet 5.6 high, images avant/après, puis demander le oui pour la copie 9.
- Aucune image de la porte n'a encore été envoyée : en envoyer une dès la prochaine construction.

## À relancer après redémarrage
- régulateur : powershell -File refonte/outils/garde_jeu.ps1 regule -Places 6 ; alarme : refonte/outils/alarme_quota.py 90 94.5 (quota hebdo 92 % le 28/12 à 0 h 13, remise à zéro le 31/12 à 18 h).
- Copie des sources de cette pause : refonte/retours_copie8/pause_2812/.

## À FAIRE EN PREMIER AU RETOUR (message de l'utilisateur juste avant d'éteindre, 28/12 vers 1 h 10)
« A mon retour il faudra que je fasse un audit détaillée, car plusieurs chose ne vont pas sur la porte , bonne nuit »
- C'est LUI/ELLE (l'utilisateur) qui fait l'audit : ne pas continuer la porte avant d'avoir ses remarques.
- Lui donner de quoi juger : images de la porte actuelle à côté des vraies photos (porte/mod_photo.jpg, mod_ilot.jpg, mod_n964.jpg, mod_libre.jpg, mod_bas.jpg), en disant que la porte du jeu est encore celle de la copie 8. Demander sur laquelle portent ses remarques si ce n'est pas clair.
- Noter chaque point avec ses mots dans ce dossier (AUDIT_PORTE.md), y ajouter la liste a-f ci-dessus, puis corriger point par point avec une image pour chacun.
