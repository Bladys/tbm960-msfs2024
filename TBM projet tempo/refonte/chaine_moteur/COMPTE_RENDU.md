# Chaîne du moteur et matières : compte rendu

(en cours de rédaction ; les chiffres entre crochets seront remplis après la fabrication complète)

## 1. Ce que l'assembleur doit faire

```
cd "/h/TBM 980/TBM 960/TBM projet tempo"
bash refonte/outils/moteur_final.sh chaine_moteur/moteur          # [durée] ; relancer la même commande reprend où elle s'est arrêtée
bash refonte/outils/moteur_pose.sh  chaine_moteur/moteur essai=1  # dit ce qui sera copié
bash refonte/outils/moteur_pose.sh  chaine_moteur/moteur          # copie, après avoir mis de côté ce qui existait
```

- `moteur_final.sh` ne touche jamais à `refonte/avion/projet` ni à `travail_m`. Le détail est dans `bilan.txt` et `journaux/` du dossier de sortie.
- Code de sortie 0 : tout est vert. 3 : fabriqué, mais un contrôle est à regarder (la ligne « A REGARDER » de `bilan.txt` dit lequel). 4 : une planche n'a pas été cuite dans ce dossier. 1 : arrêt sur une étape.
- `moteur_pose.sh` refuse une fabrication qui n'est pas verte (`force=1` passe outre).

Après la pose, dans cet ordre :
1. Seulement quand la refonte remplacera la version stable `T/avion` : `T/allege/modeles/empreintes.json` contient les modèles du moteur allégés à la main pour la 0.7.0 (`TBM960_MOTEUR_LOD0` à `LOD3`). `paquet.py` dira « A REFAIRE » pour ces quatre-là. Retirer ces quatre entrées : la nouvelle chaîne enlève déjà les faces invisibles. Dans `refonte/`, ce dossier n'existe pas, il n'y a rien à faire.
2. Livrée du joueur (`texture.RAYSTUDIO_N530VX`) : le rangement de la peau du capot a changé. Relancer `livree_rs/outils` sur le nouveau modèle du capot, sinon les lignes de la livrée seront décalées sur le capot.
3. Les livrées BLANC_NEUTRE et NOIR_INTEGRAL du capot sont refaites par la chaîne et posées par `moteur_pose.sh`.
