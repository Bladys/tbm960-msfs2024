# toutes les vues d'un groupe en UN SEUL Blender (la file d'attente est commune) : bash refonte/escalier_coffre/outils/vues2.sh <fichier.blend> <prefixe> <essai 0|1> <groupes PEROCGMLIJ> [passes] [options regarde2...]
#  groupes, un par lettre : voir vues.txt. essai=1 : fichier d'un essai, le reste de l'avion autour ; REMP=modules remplaces
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=2400
F="$1"; X="$2"; ES="${3:-0}"; G="${4:-EROCGML}"; N="${5:-40}"; shift 5 2>/dev/null || shift $#; I="$R/escalier_coffre/images"; IP="$RP/escalier_coffre/images"; REMP="${REMP:-escalier,coffre}"; T="$IP/_vues_$X$G.txt"; mkdir -p "$IP/$X$G"
grep -E "^[$G];" refonte/escalier_coffre/outils/vues.txt | sed -E "s#^.;#$I/${X}_#; s#^([^;]*);#\\1.png;#" > "$T"
O_=("$I/$X$G/p.png" "liste=$I/_vues_$X$G.txt" passes=$N taille=1400x900 "contexte2=$J/TBM960_MOTEUR.blend" avec2=CAPOT,VIS_CAPOT,CLOISON); [ "$ES" = 1 ] && O_+=("contexte=$J/TBM960_FUSELAGE.blend" "remplace=$REMP")
case $G in *P*) O_+=(photos=ho_escalier,dh_escalier,ho_soute,ho_cabine);; esac
bl "$R/escalier_coffre/outils/regarde2.py" "$F" "${O_[@]}" "$@" 2>&1 | grep --line-buffered -E "^image|^ENVERS|Error|Traceback|line [0-9]|contexte"
for n in ho_escalier dh_escalier ho_soute ho_cabine; do [ -e "$IP/$X$G/r_$n.png" ] && mv -f "$IP/$X$G/r_$n.png" "$IP/${X}_photo_$n.png"; done; rmdir "$IP/$X$G" 2>/dev/null; rm -f "$T"; echo "vues finies $(date +%H:%M:%S)"
