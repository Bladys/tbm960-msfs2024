# Plafond de commandes : boutons droits (28/12/2026)

Demande de l'utilisateur (nuit du 28/12, 14 photos) : « les boutons ne sont pas droit ».

- Cause : la classe `Bombe` (cockpit_d/socle/repere.py) prenait une ligne de base qui n'etait pas d'equerre avec l'axe de l'avion ; plaques, boutons et inscriptions penchaient tous du meme angle.
- Correction : `pose_repere.py` (une seule fois, NE PLUS LANCER), puis `convertit.py` (relancable) sur les zones deja construites.
- Vues avant/apres : `vue_plafond.py avant|apres tout gauche milieu droite`, planche `avant_apres_plafond.jpg` (envoyee).
- Export dans l'avion : `refonte/retours_copie6/console/suite.sh export`, 28/12 de 10 h 08 a 10 h 13. Controle : 1 ECHEC attendu (CKP_COQUE_ALBD), rien d'autre (`../controle_2812b.txt`).
- Pas encore compile ni installe (copie 9, sur le oui de l'utilisateur).
