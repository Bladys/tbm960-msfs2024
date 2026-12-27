import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from remplace import change
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
change(R + "raccords/COMPTE_RENDU.md", [
 ("@QUEUE@", "mes exports ont attendu dans la file du PC de 7 h 39 à 9 h 42 sans démarrer ; je les ai retirés."),
 ("@EXPORT@", "non essayé"),
 ("@LIVREE@", "réussie en 78 minutes sur le PC chargé : 14 fichiers posés, second passage sans effet. Modèles actuels, donc sans la planche `FUSELAGE_MI`. Images non regardées une à une"),
 ("@ZONES@", "porte_cabine, porte_pilote, escalier_coffre, cables_moteur, train_avant, train_principal, helice_cales_tablette, empennage_equipements, sieges, cabine_parois (10 sur 16, à 9 h 42)"),
 ("; `blf`, la fonction", ". Les `paquet.py` et `assemblage.sh` modifiés n'ont pas été lancés sur `refonte/avion/projet`, seulement sur mes copies. Non essayé non plus : `blf`, la fonction"),
 ("environ 6 Go en tout", "environ 5,5 Go en tout"),
 ("2. Commencer par", "2. `raccords/outils/exports_essai.sh train aile cales moteur helice` exporte les modèles actuels dans `raccords/essai/projet` : c'est l'essai qui manque. Comparer ensuite les fiches à `raccords/essai/fiches_avant.json` et les modèles à `raccords/essai/reference_model` avec `outils/preuve_sans_perte.py`. À défaut, commencer par")])
