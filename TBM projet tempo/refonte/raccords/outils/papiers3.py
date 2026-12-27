"""Seconde mise a jour du compte rendu des raccords (25/12, apres le controle independant)."""
import os
f = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "COMPTE_RENDU.md")); t = open(f, encoding="utf-8").read()
def ch(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
ch("## 2. Ce qui est fait\n", """## 1 bis. Contrôle indépendant du 25/12, 10 h : six défauts, tous vrais, tous corrigés

| défaut trouvé | correction | essai |
|---|---|---|
| 1. Étiquettes du fuselage jamais dessinées | `dessiner_fus.py` lancé en 1.1 et en 1.5 ; 1.5 s'arrête si une étiquette construite n'a pas de dessin | 143 dessins faits. 13 modules réels : 120 étiquettes demandées, toutes placées. Planche vide du contrôleur, étiquette inconnue, ancien module de porte pilote : refusés |
| 2. Étiquettes du train avant jamais dessinées | `dessiner_train.py` lancé en tête de 2.3 | 6 dessins faits. Cuisson : voir « Non essayé » |
| 3. Version stable atteinte par un chemin relatif | le programme suit les liens et compare les dossiers eux-mêmes ; il refuse aussi tout ce qui est hors de `refonte`, un `base=` dans la version stable, et un projet dont un dossier est un lien. `pose_livraison.py` refuse aussi | six écritures du même dossier, `base=`, un dossier hors de `refonte`, un lien : refusés. Quatre chemins permis : acceptés |
| 4. Planches gardées à tort en 1.4 | sans `reprend`, tout est recuit. Avec, une planche n'est gardée que si la définition, `fus1.blend` et les scripts n'ont pas changé. Un dossier ne mélange plus deux définitions | huit cas avec un faux Blender, dont une erreur Python et un code d'erreur |
| 5. Comportement nouveau jeté à la pose | 2.7 et 2.9 prennent les comportements de la source, puis remettent les ressorts et les retouches ; un comportement changé arrête la preuve jusqu'à `admis=` | sources d'aujourd'hui : `.xml` identiques à l'octet près. Composant ajouté : il arrive. Composant changé : arrêt, puis accepté avec `admis=` |
| 6. Plafond resté à 1 070 Mo | 1 100, et « A VOIR » au-dessus de 1 065 | 5.3 : 811,8 Mo sur mon projet d'essai ; seuils vérifiés |

Quatre défauts de la même famille, trouvés en corrigeant :
- **Ventre provisoire du train avant.** `exporter_train.py` ne le retire que si `TBM960_FUSELAGE.blend` est à côté du train ; dans mon dossier de fabrication il n'y était pas. Le ventre aurait doublé la peau du fuselage, et la preuve ne l'aurait pas vu. Le vrai export d'essai de l'équipe (`essais/train_avant`, 8 h 48) a justement ce défaut aux cinq niveaux. L'étape 2.6 met maintenant ce fichier en place, et 2.6 comme 2.7 refusent un train qui garde ce ventre. La détection est essayée sur cet export et sur le modèle actuel ; l'export corrigé ne l'est pas.
- **2.1 (moteur)** gardait elle aussi des planches sans `reprend`. Elle passe maintenant `depuis=etiquettes`. Essayé sur la première étape seulement.
- **`reprend`** gardait les étapes suivantes après qu'une étape d'avant avait été refaite. Elles deviennent périmées (18 cas vérifiés).
- **Ailes et cales** : une étiquette sans dessin passait en silence en 3.2 et 3.6. L'étape s'arrête. Les dessins sont refaits d'abord ; je les ai comparés à ceux en service : identiques.

## 2. Ce qui est fait
""")
ch("refus de la version stable, refus d'un moteur", "refus de la version stable (seul le chemin complet l'était au premier passage ; voir 1 bis), refus d'un moteur")
ch("(tout ce qui lance Blender ou une cuisson) . Les", "(tout ce qui lance Blender ou une cuisson). @@23@@ Les")
ch("Non essayé non plus : `blf`, la fonction qui lance Blender dans ce programme ;", "`blf`, la fonction qui lance Blender dans ce programme, n'a tourné qu'avec un faux Blender : attente, erreurs et codes sont justes ;")
ch("5. Dossiers d'essai,", """5. Un export du train avant fait à la main doit avoir `TBM960_FUSELAGE.blend` à côté de `TBM960_TRAIN.blend`.
6. Dossiers d'essai,""")
open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f); print("COMPTE_RENDU.md a jour")
