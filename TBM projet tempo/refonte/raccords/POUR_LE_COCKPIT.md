# Pour l'équipe du cockpit : `cockpit_d/integration/outils/lampes.py`

25/12/2026, équipe « raccords ». Je n'ai rien modifié dans `cockpit_d`. J'ai lu votre fichier et joué sa fonction `regles()` en gardant toutes ses écritures en mémoire (`refonte/raccords/outils/essai_lampes.py`).

## Ce qui a changé dans l'avion
Le fuselage est coupé en quatre modèles. Les plafonniers sont maintenant dans `attachments/Rays/TBM960_Cabine/config/systems.cfg` :

| ligne | nom | nœud |
|---|---|---|
| `lightdef.0` | `CABINE_FEU_ACCES_D` | `LUM_CABINE_FEU_ACCES_D` |
| `lightdef.1` | `CABINE_FEU_SOUTE_D` | `LUM_CABINE_FEU_SOUTE_D` |
| `lightdef.2` | `CABINE_FEU_POSTE_D` | `LUM_CABINE_FEU_POSTE_D` |
| `lightdef.3` | `CABINE_FEU_ACCES_G` | `LUM_CABINE_FEU_ACCES_G` |
| `lightdef.4` | `CABINE_FEU_SOUTE_G` | `LUM_CABINE_FEU_SOUTE_G` |
| `lightdef.5` | `CABINE_FEU_POSTE_G` | `LUM_CABINE_FEU_POSTE_G` |

- L'effet `TBM960_CABINE.fx` est dans `TBM960_Cabine/effects`, la pièce qui s'éclaire est `CABINE_PLAFONNIERS`.
- La numérotation repart de 0 dans chaque module.
- `TBM960_Fuselage/config` et `TBM960_Fuselage/effects` n'existent plus : ne pas les recréer.
- Les autres feux de l'ancien fuselage : givre et soute dans `TBM960_Portes`, queue et éclats de queue dans `TBM960_Empennage`.

## Ce que votre fichier fait déjà bien
Depuis votre version de 7 h 02, `lampes.py` demande le bon dossier à `lieux.py`. Avec `TBM960_COPIE=final`, sur la copie de travail d'aujourd'hui, le résultat est juste : les deux feux du poste s'en vont, les deux feux d'accès passent à `#Type:10 #Index:2 #PotentiometerIndex:0`, il reste quatre lignes numérotées de 0 à 3, et le phare droit passe à `#Index:2`.

## Ce qu'il faut changer ou surveiller
1. **Toujours lancer avec `TBM960_COPIE=final`** pour l'avion de la refonte. Sans cette variable, `lieux.py` part de l'avion stable et `regles()` cherche `TBM960_Fuselage/config/systems.cfg` : sur la refonte elle s'arrête sur « fichier absent » (essayé). Proposition : dans `regles()`, choisir le module d'après le dossier reçu et non d'après la variable :
   ```python
   mods = [m for m in ("TBM960_Cabine", "TBM960_Fuselage") if os.path.exists(objet + "/attachments/Rays/%s/config/systems.cfg" % m)]
   r = objet + "/attachments/Rays/%s/config/systems.cfg" % mods[0]
   ```
   (proposition non essayée ; vérifier que `os` est importé).
2. **Second passage** : `assert k[0] == t.count("\nlightdef.") - 2` suppose que les deux feux du poste sont encore là. Sur un fichier déjà traité, elle s'arrêtera (lu dans le code, non essayé). Il faut donc repartir du `systems.cfg` de `refonte/avion/projet` à chaque intégration, ou sortir sans rien faire si `CABINE_FEU_POSTE_` est absent.
3. **Textes à corriger** : la description en tête de `lampes.py` (« dans le fuselage ») et la ligne 95 de `integration/A_LIRE.md` parlent encore de `TBM960_Fuselage/config/systems.cfg`.
4. Ne pas écrire dans `refonte/avion/projet` : `refonte/avion/src/extraits_integration.py` et `verifier_integration.py` y contrôlent les six feux d'origine.
