# TBM 960 pour MSFS 2024 : version de travail V2

Ce dossier est une copie indépendante, faite le 27/12/2026 pour travailler avec ChatGPT (Codex). Le projet d'origine existe toujours ailleurs et continue de son côté. **Il ne doit jamais être modifié depuis ici.**

Parle à la personne en français, avec des mots simples : dis ce qui change dans l'avion, pas le détail du code.

## 1. Où écrire, où ne jamais écrire

Travaille seulement ici :

- `H:\TBM 960 V2\TBM 960` : le projet
- `H:\TBM960V2` : le même contenu que `H:\TBM 960 V2\TBM 960\TBM projet tempo`, par un raccourci sans espace. Beaucoup d'outils n'acceptent pas les espaces : utilise ce chemin dans les scripts.
- `D:\cache_et_journaux\compilation_v2` : dossier de travail du compilateur, rien d'autre sur D:

N'écris, ne renomme et n'efface jamais rien dans :

- `H:\TBM 980` (le projet d'origine) et `H:\tbm 2`
- `C:\Users\Rays\.claude` et `C:\Users\Rays\AppData\Local\Temp\claude`
- `D:\cache_et_journaux`, sauf `compilation_v2`
- les avions installés dans le jeu, dossier `Community2024` : `rays-aircraft-tbm960`, `rays-aircraft-tbm960-cfd`, `rays-aircraft-tbm960-nez`, `rays-aircraft-tbm960-cockpit`. Le seul que tu peux installer est `rays-aircraft-tbm960-v2`.
- `D:\addon msfs v2` et `C:\MSFS 2024 SDK` : lecture seule
- les fichiers Blender personnels, dont `Documents\TBM960_Cockpit`, et une fenêtre Blender déjà ouverte

Après avoir ajouté ou modifié des scripts, vérifie qu'aucun ne vise l'original :

```
H:/TBM960V2/venv/Scripts/python.exe -X utf8 -B H:/TBM960V2/outils_v2/controle_adresses.py
```

La dernière ligne doit être « RESULTAT : la copie est isolée ».

## 2. Demander avant d'agir

Demande un « oui » clair, à chaque fois, avant de :

- compiler, ou installer dans le jeu ;
- lancer le jeu, ou prendre la main sur l'écran ;
- télécharger quoi que ce soit (dis le fichier, la source, la taille) ;
- envoyer quoi que ce soit en ligne. Le dépôt GitHub `Bladys/tbm960-msfs2024` appartient au projet d'origine : n'y pousse rien. Les outils d'envoi sont bloqués ici ;
- effacer un fichier que tu n'as pas créé.

N'arrête jamais un programme que tu n'as pas lancé. Le PC est partagé : ne lance pas de long calcul pendant que le jeu est ouvert ou pendant que le projet d'origine calcule.

## 3. Ce que la personne a décidé

- Priorités : la porte pilote, le fuselage, le cockpit, la séquence de démarrage des écrans.
- **L'extérieur du fuselage est bon : n'y touche pas.** Ce qui la gênait, c'est l'intérieur (cabine et poste de pilotage).
- Le vrai TBM 960 a toujours raison. Le TBM 930 d'Asobo, le TBM 850, le HJet et le PC-12 servent à comprendre et à recouper : ne copie jamais leurs formes, textures, textes ou valeurs.
- N'utilise pas les dossiers voisins du projet : seulement ce dossier, internet, et ce que la personne t'envoie.
- Vérifie toi-même, avec des images avant et après, avant de dire qu'une pièce est finie. Montre souvent des images de l'avancement.
- Ne dis jamais que le pilote automatique, l'automanette ou le radar « marchent » tant qu'ils n'ont pas volé dans le jeu.
- Le numéro SimBrief est personnel : ne l'écris nulle part et ne l'envoie qu'à SimBrief.
- Les sons « FTSiM » et les photos de référence appartiennent à d'autres : usage privé seulement, jamais dans un partage public.

## 4. État au 27/12/2026

La « copie 8 » du projet d'origine est installée dans le jeu depuis 11 h 33. La V2 part exactement de là. Rien n'a encore été compilé sous le nom V2.

À essayer en vol, jamais prouvé dans le jeu : automanette, radar météo (sens de l'inclinaison compris), pilote automatique, éclairage extérieur de nuit, ralenti à 147 lb/h.

Reste à faire : moteur (défauts sous le nez), trains et hélice, sièges et mobilier de cabine, nouveau groupe de parc Guinault GB2/3, bande rouge des winglets, puis le « study level ».

À lire pour reprendre, dans cet ordre :

1. `TBM projet tempo\pause_2412\REPRISE.md` : l'histoire et l'état, par dates
2. `TBM projet tempo\pause_2412\memoire_technique.md` : mesures, réglages de vol, pièges connus
3. `TBM projet tempo\refonte\retours_copie6\CAHIER.md` : les derniers retours de la personne et leur traitement
4. `TBM projet tempo\cockpit_d\g3000\JOURNAL.md` et `CONCEPTION.md` : les écrans G3000
5. `HORS_DU_DOSSIER\memoire\` : notes sur les demandes de la personne

Ces notes viennent du projet d'origine. Quand elles parlent d'agents, d'équipes, de quota, de « regulateur » ou de l'outil Claude, cela ne te concerne pas. Quand elles disent `rays-aircraft-tbm960-cockpit`, c'est l'avion d'origine ; ici c'est `rays-aircraft-tbm960-v2`.

## 5. Les noms changés dans la V2

| Quoi | Projet d'origine | Ici |
|---|---|---|
| Paquet du jeu | `rays-aircraft-tbm960-cockpit` | `rays-aircraft-tbm960-v2` |
| Avion | `Rays_TBM960_Cockpit` | `Rays_TBM960_V2` |
| Nom dans le jeu | TBM 960 Cockpit | TBM 960 V2 |
| Pages des écrans | `Rays/TBM960C/` | `Rays/TBM960V/` |
| Source sans nom d'essai | `rays-aircraft-tbm960-nez`, `Rays_TBM960_Nez` | `rays-aircraft-tbm960-v2nez`, `Rays_TBM960_V2Nez` |

Les identifiants des modèles ont changé aussi : les deux avions peuvent vivre côte à côte dans le jeu. Garde ces noms.

`stable_070` et `stable_copie7` sont des versions gardées de l'original, avec leurs anciens noms : lecture seule, ne les installe pas.

## 6. Où sont les choses

Chemins à partir de `H:\TBM960V2` :

- `cockpit_d\integration\final\essai\paquet` : **le paquet à compiler** (avion V2)
- `cockpit_d\integration\final\projet\paquet` : la même chose sous le nom « v2nez », source du précédent. Ne le compile pas. Les deux arbres vont ensemble : les sons, le `.wasm` et les gros fichiers y sont les mêmes fichiers physiques (liens). Ne les ouvre jamais en écriture sur place : écris un fichier neuf, puis remplace dans les deux arbres.
- `refonte\avion\src` : modèles de l'avion en Python pour Blender ; `refonte\porte6\src` : portes et peau intérieure ; `cockpit_d\zones` : pièces du poste de pilotage
- `cockpit_d\comportements` : boutons et commandes. Corrige `outils\ecrit_commandes.py`, jamais le XML final, qui est réécrit.
- `cockpit_d\g3000\greffons\src` : écrans G3000 (automanette `55_…`, radar `65_…` à `67_…`) ; `cockpit_d\g3000\radar\src\radar.cpp` : moteur du radar
- `tablette` : tablette Raystudio et SimBrief
- `refs` : manuel du TBM 960 et références

## 7. Commandes utiles

Sous Git Bash. Commence toujours par :

```
cd /h/TBM960V2 && . refonte/env.sh && cd /h/TBM960V2
```

Cela définit `$PY` (Python du projet), `$SF`, `$W` et la commande `bl <script.py> <arguments>` (Blender sans fenêtre). Ne nomme pas tes variables `O`, `P`, `B` ou `BOPT` : elles servent déjà.

Après une modification des écrans G3000 :

```
cd /h/TBM960V2/cockpit_d/g3000
$PY -X utf8 -B outils/assemble.py
$PY -X utf8 -B outils/assemble.py --adresse Rays/TBM960V/G3000 --sortie greffons/pret_c
$PY -X utf8 -B radar/pose_paquets.py --ecrit
node essai/essai_automanette.js ; node essai/essai_radar.js ; node radar/essai_radar_wasm.js
```

Contrôle du paquet, sans le jeu :

```
cd /h/TBM960V2/cockpit_d/integration && TBM960_COPIE=final $PY -X utf8 -B controle.py
```

Un seul ECHEC est attendu et sans gravité : `CKP_COQUE_ALBD`.

Compiler (jeu fermé, après un « oui ») ouvre l'outil du SDK et le compte Xbox de la personne :

```
powershell -NoProfile -ExecutionPolicy Bypass -File "H:\TBM960V2\cockpit_d\integration\final\essai\paquet\compiler.ps1" -Tout
```

Puis `TBM960_COPIE=final $PY -X utf8 -B controle.py compile`, et la vérification des feux : `$PY -X utf8 /h/TBM960V2/recherche_lumieres/variante_feux.py <dossier du paquet compilé>`.

Installer (jeu fermé, après un autre « oui ») :

```
powershell -NoProfile -ExecutionPolicy Bypass -File "H:\TBM960V2\cockpit_d\jeu\installe_essai.ps1" -Dossier "H:\TBM960V2\cockpit_d\integration\final\essai\paquet"
```

Les fichiers `.cfg` et `panel.xml` ne sont lus qu'au lancement du jeu.

## 8. Scripts à ne pas lancer

Bloqués dans la V2, parce qu'ils agissent hors de ce dossier : envoi vers GitHub (`pause_2412\github`), ménage de C: et D: (`pause_2412\disque`), copie du projet (`pause_2412\copie_v2`), `refonte\outils\garde_jeu.ps1`, anciens outils d'installation. Ne retire pas ces blocages.

Scripts « une seule fois », déjà passés : les relancer abîmerait le projet. La liste complète est à la ligne 205 de `memoire_technique.md`. Les plus dangereux : `pose_cabine_FAIT.py`, `pose_jeux_FAIT_ne_plus_lancer.py`, `pose_automanette.py`, `integration_ailes.py`, `ailes_paquet.py`, `corrige_jeu.py`, `refonte\ailes\outils\r01…r41`, `lumiere\tout.sh pose`, `sons\src\faire_alarmes.py`, `cockpit_d\zones\coque\travail\{exporte,textures}.py`, et tous les `corrige_*.py`, `textes_*.py`, `depart_*.py`.

Autres pièges :

- `refonte\decoupe\projet` contient cinq raccourcis vers les vraies textures de `refonte\avion\projet` : ne l'efface jamais avec son contenu.
- Garde la date des fichiers `.xml` et modèles quand tu copies : l'identifiant des animations en dépend.
- Dans Blender, n'appelle jamais `read_factory_settings`, `read_homefile` ni `save_userpref`.
- N'écris pas dans un fichier que tu n'as pas relu : beaucoup de sources ont des fins de ligne Windows.
