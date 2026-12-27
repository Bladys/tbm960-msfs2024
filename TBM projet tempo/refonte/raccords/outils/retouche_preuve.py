import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from remplace import change
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
change(R + "outils/preuve_sans_perte.py", [
 ('''(("noeuds", "noeuds", echec), ("anims", "animations", echec), ("ext", "extensions de noeud", echec),''', '''(("noeuds", "noeuds", echec if q_ < 3 else voir), ("anims", "animations", echec if q_ < 3 else voir), ("ext", "extensions de noeud", echec if q_ < 3 else voir),'''),
 ("    for (_, fa), (_, fb) in zip(la, lb):", "    for q_, ((_, fa), (_, fb)) in enumerate(zip(la, lb)):"),
 ("ECHEC : identifiant change, composant perdu ou different, noeud, animation ou extension de noeud perdu, niveau", "ECHEC : identifiant change, composant perdu ou different, noeud, animation ou extension de noeud perdu (niveaux 0 a 2 ; au loin, une petite piece fondue dans sa voisine est seulement A VOIR), niveau")])
change(R + "outils/assemblage.sh", [
 ('''"$PROJ/model" "$@" admis="$ADMIS"; }''', '''"$PROJ/model" "$@" admis="$ADMIS"; }
preuve_pose() { ADMIS="$ADMIS,ISSUE_BAIE_MESH,TBM960_ZONE_DE_CLIC,FX_ECH_G,FX_ECH_D,CALES_POINT" preuve "$@"; }      # juste apres une pose : ces noeuds-la, c'est paquet.py qui les ajoute (6.4) ; la preuve finale (6.8) les exige'''),
 ("&& preuve TBM960_FUSELAGE TBM960_EMPENNAGE", "&& preuve_pose TBM960_FUSELAGE TBM960_EMPENNAGE"), ("&& preuve TBM960_MOTEUR TBM960_CAPOT;", "&& preuve_pose TBM960_MOTEUR TBM960_CAPOT;"), ('"${N[@]}" && preuve TBM960_TRAIN;', '"${N[@]}" && preuve_pose TBM960_TRAIN;')])
