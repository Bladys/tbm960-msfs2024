# Roulis et lacet plus calmes (28/12/2026)
Demande : « Profite faire l'ajustement entre le tbm 850 et le notre pour le Roulis et le lacet parce que l'avions est trop vif ».

| Reglage (flight_model.cfg, common/config) | copie 8 | maintenant | TBM 850 (Black Square) |
|---|---|---|---|
| empty_weight_roll_MOI | 7500 | 10600 | 10500 |
| empty_weight_yaw_MOI | 16200 | 23700 | 23500 |
| aileron_effectiveness | 1.15 | 0.85 | 1.0 (ailerons 15/15 au lieu de 15/20, sans spoilers actifs) |
| aileron_scaling_table, au centre | 1 | 0.80 | 1 |
| rudder_scaling_table, au centre (pleine a partir de 0.30 rad) | 1 | 0.60 | 1 (mais rudder_effectiveness .35) |
| yaw_gyro_stability | 1 | 1.5 | 1 |
| ai.cfg rollPID | 2, .5, 1 | 3, .75, 1.5 | 1.5, .1, 1.2 |

Inerties : rayon de giration du 850 ramene a notre masse et a notre envergure (x 4724/4806 x (42.1/41.6)^2), pas une copie du nombre.
Vrai avion : BEA 2013 p. 19, 20 deg/s de moyenne de -30 a +30, commande a fond, configuration atterrissage ; Collins 2006 (TBM 850), 90 deg en 2,5 s et 60 deg/s en croisiere, volant a fond (10 a 14 daN).
Calculs : `prevoit.py` (cale le modele sur le vol R4), `compare_reglages.py`, `pilote_auto_roulis.py` ; ecriture : `pose_vol.py` (relancable). Retour en arriere : `../sauve/vol_avant_2812/`.
Controle independant du 28/12 : fichiers conformes, aucune erreur bloquante ; table de direction resserree a sa demande (rudder_maxangle_scalar 0.5 peut passer avant la table). Amortissement constant mesure 0,15 /s avec gyro 1 : gyro 1.5 ajoute environ 0,07 /s, amortissement attendu 0,20 (0,23 avant).
**Rien n'est mesure en vol.** A faire : `bash essai_2312/batterie.sh S1 vol:7,11` puis `lit_roulis.py` ; comparer a `journaux/bat_R4.txt`. Attendu a 125 kt, manche 40 % : 8 deg/s au lieu de 13.
