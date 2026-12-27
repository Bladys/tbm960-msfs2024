# essai complet du module : dessine, construit, cuit, relief du cuir, peint, finit.   usage : bash refonte/cabine_meubles/essai.sh [definition] [etapes : dcurpf] [dossier d'essai]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
cd "/h/TBM 980/TBM 960/TBM projet tempo"; A_=${1:-1024}; ET=${2:-dcurpf}; Z=${3:-cabine_meubles}; av=$(echo $ET | tr -d 'rpf'); ap=$(echo $ET | tr -d 'dcur')
[ -n "$av" ] && bash refonte/outils/essai_module.sh $Z cabine_meubles G $A_ $av
case $ET in *r*) "$PY" -X utf8 -B "$R/cabine_meubles/src/relief_meubles.py" "$R/essais/$Z" 2>&1 | cut -c1-300; echo "relief $(date +%H:%M:%S)";; esac
[ -n "$ap" ] && bash refonte/outils/essai_module.sh $Z cabine_meubles G $A_ $ap
cd "/h/TBM 980/TBM 960"
