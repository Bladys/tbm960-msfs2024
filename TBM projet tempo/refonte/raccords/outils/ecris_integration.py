import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from remplace import change
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
t = open(R + "INTEGRATION.md", encoding="utf-8").read()
def bloc(a, b): i = t.index(a); return t[i:t.index(b, i)]
change(R + "INTEGRATION.md", [
 ("## 0. Entrée\n", '''## Comment lancer (ajouté le 25/12 par l'équipe « raccords »)
Un seul programme fait les étapes 0 à 6 : `refonte/outils/assemblage.sh`.
```
S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/outils/assemblage.sh"
bash "$S" liste          # les 39 étapes et celles qui sont faites
bash "$S" 0              # contrôles d'entrée, copie de sûreté, retouches gardées : AVANT toute pose
bash "$S" 1.4            # une seule étape ; « 1 » tout le chapitre ; « 1 reprend » saute ce qui est déjà réussi
bash "$S" 1.9 essai      # une pose sans rien écrire (1.9, 2.2, 2.7, 2.9, 3.3, 3.7)
```
- Il s'arrête au premier échec. Journal de chaque étape : `refonte/assemblage/journaux/<n>.log` ; suite des étapes : `assemblage.log`.
- Tout se fabrique dans `refonte/assemblage/`. La pose met d'abord de côté chaque fichier remplacé (`refonte/assemblage/remplaces`, et `refonte/avion/avant_moteur_<date>` pour le moteur). La copie de sûreté des modèles et des réglages est dans `refonte/assemblage/avant`.
- **`admis=NOM,NOM`** : à donner quand une équipe a retiré exprès un nœud, une animation ou un composant. Sans cela, la preuve le compte comme perdu et s'arrête : c'est voulu.
- Essai ailleurs que dans la copie de travail : `projet=<dossier> base=<dossier>`. La version stable est refusée.
- Ce qui a été essayé, et ce qui ne l'a pas été : `raccords/COMPTE_RENDU.md`. **Aucune étape Blender n'a encore été lancée par ce programme.**

## 0. Entrée
Étapes 0.1 et 0.2.

'''),
 ("## 1. Fuselage\n1. Construire tous les modules dans `essais/final_fus` : `outils/construire_tout.py $SF $R/essais/final_fus places=3`.", "## 1. Fuselage\nÉtapes 1.1 à 1.9. Le dossier de fabrication est `refonte/assemblage/fus`.\n1. Construire tous les modules (1.1) : `outils/construire_tout.py`, trois places."),
 ("(quatre modèles), `verifier_export_fus.py`.", "(quatre modèles), `verifier_export_fus.py` (1.5 à 1.7). Ce contrôle ne vaut que juste après l'export : `paquet.py` change ensuite l'écriture des câbles et la mesure devient fausse."),
 ("animations identiques (`compare_modeles.py`).", "animations identiques (`compare_modeles.py`) ; 1.8 ne lance que `controle_fus.py`, le reste se fait à la main. Pose et preuve que rien n'est perdu : 1.9."),
 ("`outils/moteur_final.sh <dossier>` ;", "Étapes 2.1 à 2.9. `outils/moteur_final.sh <dossier>` ;"),
 ("`atelier/chaine.sh aile …` puis `integration_ailes.py`, `ailes_paquet.py` ; `allonger_trappes.py`.", '''Étapes 3.1 à 3.7.
- `integration_ailes.py` et `ailes_paquet.py` ont été faits une fois pour toutes : **ne pas les relancer**. L'étape 3.5 vérifie seulement que les quatre modules sont déclarés.
- `allonger_trappes.py` concerne le train avant : il est relancé en 2.6 et en 6.1, sans effet si les trappes ont déjà leur longueur.'''),
 ("## 4. Groupe de parc\n", "## 4. Groupe de parc\nL'étape 4.1 refuse tant que `atelier/gb23/assemble.sh <projet>` n'existe pas : il reste à écrire par l'équipe du Guinault.\n\n"),
 ("## 5. Textures\n", "## 5. Textures\nÉtapes 5.1 à 5.3.\n"),
 ("`livree_rs/outils/livree.py` avec les nouveaux modèles et la planche `TBM960_FUSELAGE_MI`, puis `essai_2312/livree_060.py`.", "étape 5.2, avec les outils adaptés `refonte/livree/outils` (`livree.py` puis `pose.py`). Ne plus employer `T/livree_rs/outils` (il lit la version stable) ni `essai_2312/livree_060.py` (il écrit à travers les liens physiques)."),
 (bloc("`paquet.py` (allègement", "\n\n## 7."), '''Étapes 6.1 à 6.8, dans cet ordre :
1. **6.1** : `retouches.py pose` (comportements ajoutés à la main à l'hélice, au capot et au moteur, que l'export effacerait), `allonger_trappes.py`, `lisse_metal.py`.
2. **6.2** : règle de lumière de la tablette. Elle est aussi dans la source `tablette/src/comportement.py`.
3. **6.3** : réglages coupés en quatre, extraits d'intégration.
4. **6.4 et 6.5** : `paquet.py` deux fois (allègement, anneaux, effets, films, étiquettes au loin, câble, issue, champ des peaux, plein format, `grain_force.py`, ressorts, qualité, verres, modèles du jeu). Le second passage ne doit rien changer.
5. **6.6** : `verifier_integration.py`. **6.7** : textures, noms, caméras. **6.8** : comparaison avec la copie de sûreté.

`vernis.py` est ABANDONNÉ après l’essai en jeu du 25/12 (le noir devient gris) : 0.1 refuse s'il est appelé quelque part. Dates des `.xml` des modèles espacées de 2 s (fait par `paquet.py`).

**Quand on retouche à la main un `.xml` de l'hélice, du capot ou du moteur** : lancer ensuite `retouches.py fige <projet> force`, sinon la retouche sera perdue à l'export suivant. Mieux : l'écrire dans `comportements.py`.''')])
