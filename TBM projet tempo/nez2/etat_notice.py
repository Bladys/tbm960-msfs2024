# -*- coding: utf-8 -*-
"""Remplit les reperes de texte de la notice de l'etape. python etat_notice.py oui|non   (paquet compile avec le train ou pas encore)"""
import sys
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez2/"
t = open(S + "LISEZMOI_train.md", encoding="utf-8").read()
def R(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
if sys.argv[1] == "oui":
    R("@@ETAT@@", "**Le paquet est compilé.** Le compilateur du SDK (version 1.8.1) l'a construit sans erreur, et les fichiers produits ont été contrôlés un par un.")
else:
    R("@@ETAT@@", """**Le paquet compilé (`paquet\\Packages`) contient pour l'instant le nez seul, sans le train ni les corrections du 23 décembre.** Les fichiers et les réglages du train sont prêts dans `paquet\\PackageSources`, et contrôlés. Il reste à les compiler : le compilateur passe par le simulateur, qui attend une connexion Xbox sur ce PC. Une fois connecté, lancer `paquet\\compiler.ps1` (une à trois minutes, voir « Recompiler »). Tant que ce n'est pas fait, le menu du simulateur affiche la version « Nez seul ».""")
R("@@ECARTS@@", """## Écarts connus

Une relecture du modèle face aux photos, faite pièce par pièce, a trouvé ces écarts. Ils seront corrigés dans la version suivante.

| Élément | Écart avec l'avion |
|---|---|
| Portes du capot | ouvertes à 105° au lieu d'environ 86° |
| Axe de l'hélice et du cône | droit, alors que celui de l'avion est tourné d'environ 3° vers la droite et 1° vers le bas |
| Cône | trop court de 3 cm ; fente avec le capot de 6 mm au lieu de 12 |
| Livrée du démonstrateur | cône noir : celui de cet avion est poli (livrée « Cone poli ») |
| Pales | bande métallique au dos qui n'existe pas, dégivreurs trop larges, bandes blanches du bout trop usées |
| Échappement gauche | trop bas d'environ 1 cm ; coudes des deux échappements un peu trop gros |
| Écopes de côté | lamelles à fleur au lieu d'être en retrait |
| Compartiment moteur | arêtes du caisson de batterie, plénum, colliers et gaines annelées : détails à reprendre |
| Train | bague et bloc noir au collier de la jambe, gaines rouges et attaches du fond du puits |""")
R("@@JEU_VERIN@@", ", mais seulement 1,2 mm entre le pneu rentré et la ferrure du vérin (à augmenter)")
R("@@SEUILS_TRAIN@@", "93, 28, 8 et 2,5 %")
open(S + "LISEZMOI_etape.md", "w", encoding="utf-8", newline="\n").write(t); print("ecrit")
