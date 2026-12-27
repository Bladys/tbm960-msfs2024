# toutes les vues finales, un seul Blender : bash finale_vues.sh <prefixe> [groupes escalier+coffre] [groupes issue cabine] [groupes issue deposee] [avant]
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=14000; Z=refonte/escalier_coffre; X=${1:-t5}; L=$Z/images/finale_vues_$X.log; I="$R/escalier_coffre/images"; IP="$RP/escalier_coffre/images"; S="$IP/_suite_$X.txt"; : > "$S"
C2="\"contexte2=$J/TBM960_MOTEUR.blend\" avec2=CAPOT,VIS_CAPOT,CLOISON"; RG="\"$R/escalier_coffre/outils/regarde2.py\""
g() { local p=$1 f="$2" gr=$3 n=$4; shift 4; [ "$gr" = - ] && return; local T="$IP/_vues_$p$gr.txt"; mkdir -p "$IP/$p$gr"; grep -E "^[$gr];" $Z/outils/vues.txt | sed -E "s#^.;#$I/${p}_#; s#^([^;]*);#\\1.png;#" > "$T"; echo "$RG \"$f\" \"$I/$p$gr/p.png\" \"liste=$I/_vues_$p$gr.txt\" passes=$n taille=1400x900 $C2 $*" >> "$S"; }
[ "$6" = fini ] && for q in escalier_coffre issue; do echo "\"$SF/finaliser_fus.py\" \"$R/essais/$q\" \"$R/essais/$q/projet\"" >> "$S"; done      # finit d abord les deux essais
ph=; case "${2:-PEROCGML}" in *P*) ph="photos=ho_escalier,dh_escalier,ho_soute,ho_cabine";; esac
g $X "$R/essais/escalier_coffre/projet/TBM960_FUSELAGE.blend" ${2:-PEROCGML} 48 "\"contexte=$J/TBM960_FUSELAGE.blend\" remplace=escalier,coffre" $ph
g $X "$R/essais/issue/projet/TBM960_FUSELAGE.blend" ${3:-I} 48 "\"contexte=$J/TBM960_FUSELAGE.blend\" remplace=vitrage"
g $X "$R/essais/issue/projet/TBM960_FUSELAGE.blend" ${4:-J} 48
[ -n "$5" ] && g avant "$J/TBM960_FUSELAGE.blend" CGML 40
bl "$R/escalier_coffre/outils/suite.py" "$I/_suite_$X.txt" 2>&1 | grep --line-buffered -E "^image|^===|^---|^ENVERS|Error|Traceback|line [0-9]|contexte|ECHEC|SUITE" > $L
for d in "$IP/$X"*/; do for n in ho_escalier dh_escalier ho_soute ho_cabine; do [ -e "$d/r_$n.png" ] && mv -f "$d/r_$n.png" "$IP/${X}_photo_$n.png"; done; rmdir "$d" 2>/dev/null; done; echo "FIN VUES" >> $L
