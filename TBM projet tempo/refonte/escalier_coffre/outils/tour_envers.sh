# bash tour_envers.sh <fichier.blend> <liste sans .txt> <options...> : tournee des envers, journal a cote de la liste
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; Z=refonte/escalier_coffre; I="H:/TBM 980/TBM 960/TBM projet tempo/refonte/escalier_coffre/images/envers"; f="$1"; l=$2; shift 2
bl $Z/outils/regarde2.py "$f" "$I/e8/_rien_$l.png" "liste=$I/$l.txt" "envers=ESC_,RAMPE,MP_,SOUTE_,GPU_,ISSUE_" passes=1 taille=720x470 "$@" 2>&1 | grep -E "ENVERS|Error|Traceback|line [0-9]|memory|Killed" > $Z/images/envers/$l.log; echo "fin, code ${PIPESTATUS[0]}" >> $Z/images/envers/$l.log
