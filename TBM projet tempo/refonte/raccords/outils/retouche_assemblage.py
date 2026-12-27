import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from remplace import change
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")) + "/"
change(R + "outils/assemblage.sh", [
 ('''RS_PROJET="$PROJ" py livree.py ) &&''', '''TBM_PROJET="$PROJ" RS_TRAVAIL="$BASE/livree/travail" py livree.py ) &&'''),
 ('''e5_2() { ( cd''', '''e5_2() { py "$S/paquet.py" "$PROJ" > "$G/5.2_paquet.log" 2>&1 || { grep "ECHEC\\|Error" "$G/5.2_paquet.log" | head -5; return 1; }      # la livree part de Noir_Integral tel qu'il est DANS LE PAQUET : il faut d'abord y copier les planches neuves
  ( cd'''),
 ('''LM=MNIKWG; PLACES=3; REPREND''', '''LM=MNIKWG; PLACES=3; ADMIS=; REPREND'''),
 ('''places=*) PLACES="${a#*=}";; reprend''', '''places=*) PLACES="${a#*=}";; admis=*) ADMIS="${a#*=}";; reprend'''),
 ('''"$PROJ/model" "$@"; }\ntrappes''', '''"$PROJ/model" "$@" admis="$ADMIS"; }\ntrappes'''),
 ('''# Ne compile pas, n'installe pas,''', '''#   ... admis=NOM,NOM                        noms de noeuds, d'animations ou de composants retires expres par une equipe : la preuve les affiche sans les compter comme perdus\n# Ne compile pas, n'installe pas,'''),
 ('''mkdir -p "$G" "$FAITS"\n''', '''mkdir -p "$G" "$FAITS"; [ "$PROJ" = "$A/projet" ] || export RETOUCHES="$BASE/comportements_poses"      # un projet d'essai a ses propres retouches gardees\n''')])
