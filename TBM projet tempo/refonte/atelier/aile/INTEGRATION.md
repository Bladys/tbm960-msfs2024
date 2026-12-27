# Assemblage de l'aile : ce qui a changé et comment travailler (23/12, 15 h 20)

Les neuf modules sont finis séparément. On les assemble. Chaque zone a UN responsable : il est seul à écrire dans ses fichiers.

## Cotes communes modifiées depuis la fin des modules (anciennes versions : aile/avant_integration/)
| Nom (cotes_aile.py) | Avant | Maintenant | Raison |
|---|---|---|---|
| PLANS volet_i / fixe_i | -32 / -38 mm | -62 / -68 mm | le volet va jusqu'au karman (DGA 1372) ; le talon fixe disparaît |
| DECOUPE_RAIL_E t | -52 | -58 mm | flanc du carénage externe |
| CARENAGES, quilles fixes I, C, E | moyennes | tableaux mesurés de mecavolet (QUILLES_FIXES) | F-HAHF, N883CA |
| RAIL_C rayon | 260 | 272 mm | mecavolet |
| CLOISON x | 143,2 | 143,8 à l'avant, 145,4 à l'arrière | DGA 1372 et F-HEGM : cloison ouverte de 2,4 degrés |
| ENCOCHE_SPOILER x, X_SPOILER_COMMANDE | 159,3 | 158,75 | DGA 1372 (l'encoche seule ; les bouts du spoiler ne bougent pas) |
| AILERON_E | y_bas + 8 mm | y_bas + 18 mm | axe de charnière au bout, mesure de gauchissement |
| RADAR r, collier | 5,93 ; 184,8 | 5,86 ; 182,95 | F-HEGM |
| MARCHE, bord arrière | -144,3 | -143,95 | peau |
| PORTE_JAMBE et OUVERTURE_TRAIN, bord avant | | reculés de 0,2 à 0,45 in | N850BN |
| ROUE_X disque, étrier, moyeu_int | | valeurs de roue_princ | |
| PHARE, FEU_NAV | | valeurs mesurées de saumon | |
RACCORD_FREIN passera à P3(80.35, ESSIEU[1] + 4.15, A_JAMBE + 3.75) dès que l'auteur de la jambe aura rendu son module.
Dans pieces_aile_peau.py : cloison ouverte, lèvre du spoiler ouverte devant la chape d'appui, doublure basse arrêtée à t = -117 mm du rail externe, longeron arrière percé (liste TROUS_LONGERON : x, y, rayon en pouces).

## Deux contrôles nouveaux (atelier/commun)
- `bl "$CO/croise.py" <ens.blend> [module=a,b] [piece=PREFIXE] [etats=volet|aileron|train|amorti|roue|ensemble|tout|"volet:.3/train:.5"] [fixes=1] [cote=g|d]` : vrais croisements triangle contre triangle, avec la boîte du croisement. Il remplace collisions.py, qui compte à tort ce qui est derrière une coque ouverte. Un axe dans son palier ou une vis dans sa tôle sont normaux : à toi de trier.
- `bl "$CO/perce.py" <ens.blend> vues=A,B|toutes [etat=volet:1,train:0] [cote=g|d] [avec="$FD/references/avion.blend"] [centre= dir= large= nom=]` : pièces vues de DOS. Le simulateur ne dessine que les faces avant : une coque ouverte montée à l'envers y est invisible.

## Monter l'ensemble dans TON dossier (jamais dans travail/aile/reunion, qui est au chef d'assemblage)
```
. ".../atelier/env.sh" aile ; U="$TR/integration/<zone>" ; mkdir -p "$U/modules" "$U/vues" ; cp -p "$TR/reunion/modules/"mod_* "$U/modules/"     # une fois ; recopie les modules des autres quand tu veux leur dernière version
bl "$CO/construire.py" "$U" module=<m> dans="$U/modules" brut          # refait un de tes modules (5 à 20 s)
bl "$CO/construire.py" "$U" brut pieces="$U/modules" nom=ens0.blend    # réunit les neuf (5 s)
bl "$CO/controle.py" "$U/ens0.blend" <m>                               # contrôle habituel du module
bl "$CO/voir.py" "$U/ens0.blend" "$U/vues" vues=... etat=... avec="$FD/references/avion.blend"
```
Quand un de tes modules est bon, copie ses fichiers `mod_<m>.*` de ton dossier vers `$TR/reunion/modules/` : les autres le prendront.

## Fonctions de pieces_aile_peau.py ouvertes à plusieurs zones
Ce fichier est partagé. Chaque zone ne change que les fonctions nommées dans sa consigne, par un petit script Python « remplace ou s'arrête » : relire le fichier juste avant, vérifier que l'ancien texte y est une seule fois, écrire dans un fichier voisin, puis os.replace. Jamais d'éditeur ni d'outil Edit/Write sur ce fichier.
Les fichiers communs (cotes_aile.py, surface_aile.py, famille.py, atelier/commun) ne se modifient pas : écrire la demande dans le rapport.
