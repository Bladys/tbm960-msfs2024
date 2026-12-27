import re
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/"; t=open(D+"travail/apres_controle/texte_neuf.md",encoding="utf-8").read(); s=open(D+"travail/apres_controle/section.md",encoding="utf-8").read()
a=t.index("## Après contrôle"); b=t.index("## Ce que montrent les images"); t=t[:a]+s+"\n"+t[b:]
def r(x,y):
    global t; assert t.count(x)==1,(t.count(x),x); t=t.replace(x,y)
r("APRES_1","0 pixel manquant ; **corrigé**"); r("APRES_2","45 pixels, aucun sur le ciel ; **corrigé**, à ce reste près"); r("APRES_3","67 pixels, aucun sur le ciel, dans une seule vue (poignée de la porte de soute) ; **corrigé**, à ce reste près")
r("GARDEES","""31 057 faces de plus sont gardées. Le niveau 0 a {{somme}} sommets pour les quatre modules. PORTES passe de 185 379 à 202 333 sommets, sous la limite de 214 000 qui tient 13 m en Medium. Les distances d'affichage à 13 m ne changent pas.

Le contrôleur avait aussi 106 vues prises de places quelconques, toutes trouées : 183 292 pixels manquants. Il en reste 7 trouées de plus de 4 pixels, 13 322 pixels en tout. Presque tous (13 000 environ) viennent de deux places à moins de 4,5 cm d'une paroi, où un œil n'a pas la place de se mettre. Le reste visible d'une place possible est mince : une ligne de 95 pixels de ciel au-dessus de l'issue de secours, ouverte à 70 %, et deux restes de 45 et 15 pixels dans la cabine.""")
r("- Rien n'a été vu dans le jeu.\n\n## Ce que","""- Restent 33 faces visibles absentes (191 cm²). La plus grande fait 159 cm², en bas près de la porte de cabine, vue par 12 rayons sur 2 000. Treize petites faces de la gâchette de la trappe de parc (moins de 3 cm² en tout) sont bien visibles trappe ouverte, et manquent encore : cause non cherchée.
- Rien n'a été vu dans le jeu.

## Ce que""")
r("- Collisions : {{collisions:octet pour octet}}","- Collisions : volumes tous présents, chacun dans un seul module. {{collisions:octet pour octet}} : l'étape `collisions` est donc **en échec**. Une ligne de carburant (`TBM960_FUEL_H`) y a changé de place le 25/12 à 9 h 16 ; ce n'est pas mon travail, et le témoin est à refaire par qui l'a voulu")
i=t.index("- La commande complète `tout.sh`"); j=t.index("\n",i)
t=t[:i]+"- La commande complète `tout.sh` n'a pas tourné d'un seul trait. Dernier passage, le 25/12 après-midi : export et contrôle lancés par `travail/apres_controle/suite.sh` (mouvement d'avant de la porte du pilote), puis `tout.sh paquet`, arrêté à l'étape `collisions` ; les étapes suivantes ont été lancées par `reste.sh`. Toutes sont bonnes sauf `collisions`. Le mode `maitre` n'a pas encore été lancé en entier ; ses deux outils principaux ont été essayés sur le maître composé (comparaison sans échec, niveau 1 à 0,0019 % contre son propre niveau 0, 3 vues par zone)."+t[j:]
r("Limite à ne pas dépasser pour tenir 13 m en Medium : 214 000 sommets.","Limite à ne pas dépasser pour tenir 13 m en Medium : 214 000 sommets. **La marge a fondu** : ce compte date d'avant la correction, qui ajoute 17 000 sommets à PORTES dans le modèle d'aujourd'hui. Le même ajout mènerait à 212 000 : à remesurer sur le maître définitif.")
r("- `livree_rs/outils/avion.py`","- `refonte/outils/faces_vues.py` : retire encore des faces visibles, voir « Après contrôle », limites.\n- `livree_rs/outils/avion.py`")
r("ces fichiers sont liés en dur","ces fichiers sont liés en dur") 
r("`src/fuselage` : `exporter_fus.py`, `comportements_fus.py`, `verifier_export_fus.py`.","`src/fuselage` : `exporter_fus.py`, `comportements_fus.py`, `verifier_export_fus.py`. Pour « Après contrôle » : `rayons.*`, `vues.py`, `loin.py`, `exporter_fus.py`, et dans `refonte/decoupe` : `yeux.py` (nouveau), `tout.sh` ; `paquet.py` n'a pas été retouché. Les fichiers d'avant sont dans `travail/apres_controle`.")
assert not re.search(r"APRES_\d|\bCAUSE\b|\bGARDEES\b",t); open(D+"compte_rendu_texte.md","w",encoding="utf-8",newline="\n").write(t)
