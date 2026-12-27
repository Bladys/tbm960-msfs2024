import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from remplace import change
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
t = open(R + "outils/assemblage.sh", encoding="utf-8").read(); i = t.index('  ( cd "$RF/livree/outils"'); k = t.index("e5_3() {")
change(R + "outils/assemblage.sh", [(t[i:k], '''  local d L="$PROJ/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/liveries/Rays/Raystudio_N530VX"      # l'ancienne livree est mise de cote une fois ; pose.py ecrit a cote puis remplace (jamais a travers un lien physique, ce que faisait livree_060.py)
  [ -d "$COTE/livree_ancienne" ] || { mkdir -p "$COTE/livree_ancienne.en_cours" && cp -rp "$PROJ/texture.RAYSTUDIO_N530VX" "$L" "$COTE/livree_ancienne.en_cours/" && mv "$COTE/livree_ancienne.en_cours" "$COTE/livree_ancienne" || return 1; }
  ( cd "$RF/livree/outils" && export RS_SORTIE="$BASE/livree/Raystudio_N530VX" TBM_PROJET="$PROJ" RS_TRAVAIL="$BASE/livree/travail" && py livree.py && py pose.py && py pose.py sec | tee "$G/5.2_second.log" ) && grep -q "^0 fichiers a poser" "$G/5.2_second.log" && echo "LIVREE posee"; }
''')])
