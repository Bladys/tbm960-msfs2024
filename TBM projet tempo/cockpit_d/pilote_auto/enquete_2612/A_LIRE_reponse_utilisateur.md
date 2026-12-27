# Réponse de l'utilisateur, 26/12, vers 11 h 45
Quand il appuie sur NAV ou VNAV, le mot **s'affiche en VERT** en haut du PFD : le mode est donc ACTIF, mais l'avion ne suit pas.
Conséquence : les boutons NAV et VNAV et l'armement ne sont pas en cause au premier rang. Chercher entre « mode actif » et « gouvernes » :
1. l'ordre du G3000 (assiette et inclinaison voulues) arrive-t-il au jeu (AUTOPILOT PITCH HOLD REF, AUTOPILOT BANK HOLD REF, modes de base du jeu, autopilot_version, default_*_mode, use_no_default_*) ?
2. le jeu le tient-il (pitchPID, rollPID, bornes, autorité, compensateur) ?
3. AP réellement enclenché (AUTOPILOT MASTER = 1, « AP » vert) ou seulement le directeur de vol ? Non précisé par l'utilisateur.
- 26/12 ≈12 h : l'utilisateur a DEUX commandes de direction : un palonnier ET un manche qui tourne (twist). Suspect du −29 % de palonnier permanent.
