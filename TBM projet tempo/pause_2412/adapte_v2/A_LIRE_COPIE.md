# TBM 960 V2 : la version de travail pour ChatGPT

Copie du projet faite le 27 décembre 2026, puis rendue indépendante le même soir. Les consignes pour ChatGPT (Codex) sont dans `AGENTS.md`, qu'il lit tout seul au démarrage.

## Pour travailler ici sans toucher au projet d'origine

1. Dans ChatGPT, ouvrir **ce dossier** : `H:\TBM 960 V2\TBM 960`, et lui seul.
2. Choisir l'accès limité au dossier de travail, avec demande d'accord pour le reste. Avec l'accès complet, seules les consignes protègent l'original.
3. Ne pas lancer un long calcul ou une compilation ici pendant que le projet d'origine calcule : le PC n'a pas assez de mémoire pour les deux.

## Ce qui a changé par rapport à l'original

- Toutes les adresses des scripts mènent ici, par le raccourci sans espace `H:\TBM960V2`.
- L'avion porte un autre nom dans le jeu, « TBM 960 V2 » (`rays-aircraft-tbm960-v2`) : il s'installera à côté de la copie 8 sans l'écraser. Il n'a pas encore été compilé.
- Les scripts qui agissaient hors de ce dossier sont mis de côté (`.bloque`).

Ce dossier n'est donc plus une sauvegarde fidèle. L'original est dans `H:\TBM 980\TBM 960`, et une copie en ligne est dans le dépôt GitHub privé.

## Si quelque chose ne marche plus

- Le raccourci a disparu : lancer `TBM projet tempo\outils_v2\refait_les_raccourcis.ps1`.
- Un doute sur l'isolement : `H:\TBM960V2\venv\Scripts\python.exe -X utf8 -B H:\TBM960V2\outils_v2\controle_adresses.py`. La dernière ligne doit dire « la copie est isolée ».

Il faut, installés sur le PC : Blender 5.2, Python 3.11 (`C:\Users\Rays\AppData\Local\Programs\Python\Python311`), le SDK de MSFS 2024 et Git.

Les sons FTSiM et les photos trouvées sur internet appartiennent à leurs auteurs : ne pas partager ce dossier tel quel.
