# TBM 960 pour Microsoft Flight Simulator 2024

Dépôt privé de travail. Projet personnel, sans lien avec Daher, Garmin, Pratt & Whitney ou Microsoft : leurs noms et logos leur appartiennent.

## Où trouver quoi
| Dossier | Contenu |
|---|---|
| `TBM projet tempo/cockpit_d/integration/final/projet` | Avion complet prêt à compiler : modèles, textures, réglages de vol, livrées |
| `TBM projet tempo/cockpit_d` | Poste de pilotage : zones, G3000 (automanette, radar météo), pilote automatique, intégration |
| `TBM projet tempo/refonte` | Fuselage, portes, cabine : scripts de construction et de contrôle |
| `TBM projet tempo/refonte/porte6/montage/fus` | Réunion de l'intérieur (`fus1.blend`) et ses modules |
| `TBM projet tempo/tablette`, `sons`, `enregistreur`, `recherche_lumieres` | Tablette Raystudio, sons, mesures en vol, éclairage |
| `TBM projet tempo/pause_2412/REPRISE.md` | État du projet et marche à suivre, tenus à jour |
| `*.blend` à la racine | Fichiers Blender de la première livraison |

## État : copie 10, 28/12/2026
- Porte pilote d'après des photos du vrai TBM 960 : prise de main à face plate, rebord à deux plis sous la vitre, fente d'air de largeur constante, joint de glace plus fin, coin haut arrière de la fenêtre refermé.
- Côté copilote : prise de main et fente d'air refaites d'après le vrai.
- Depuis la copie 9 : boutons du plafond redressés, barre ELECTRIC POWER baissée au premier démarrage, position des interrupteurs et des disjoncteurs gardée d'un vol à l'autre, roulis et lacet plus calmes.
- Reste à prouver en jeu : la porte de la copie 10, cette mémoire, le ressenti en vol, l'automanette, le radar météo et le pilote automatique.

## Ce qui n'est pas ici, volontairement
- Essais, caches, sauvegardes et paquets compilés : environ 95 Go, tout se refait.
- **134 sons FTSiM** (`TBM960_Sons930`) : ils sont à leur créateur. Sans eux, l'avion compilé depuis ce dépôt n'a pas ces sons. Ils sont sur le PC, dans `TBM projet tempo/sons_ftsim_2612`.
- Photos et images de référence prises sur internet ou dans d'autres avions.

## Compiler
Fermer le jeu, puis lancer `TBM projet tempo/cockpit_d/integration/final/projet/paquet/compiler.ps1` avec le SDK de MSFS 2024 et la connexion Xbox. Les scripts utilisent des chemins complets sous `H:\TBM 980\TBM 960` : remettre le dépôt à cet endroit, ou les adapter.

## Mettre à jour ce dépôt
`bash "TBM projet tempo/pause_2412/github/envoie.sh" "message"`
