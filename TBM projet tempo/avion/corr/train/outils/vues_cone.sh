. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
D="$SP/avion/corr/train"; DW="$W/avion/corr/train"; mkdir -p "$D/img/av" "$D/img/ap"
vue() { p="$1"; o="$2"; shift 2; bash "$SP/nez3/b.sh" 200 --python "$W/avion/src/rendre_avion.py" -- "$p" "$DW/img/$o" - 1400 34 "$@" 2>&1 | grep -i "error\|erreur\|TEMPS\|PLEINE" | tail -1 | cut -c1-200; }
AV="$W/avion/revue/projet"; AP="$DW/projet_vue"
for c in "ap $AP" "av $AV"; do set -- $c
  vue "$2" $1 centre=0,9,-1 dir=.75,.45,.45 large=16 ratio=.8 soleil=.6,.6,.6 etat=ROTATION_HELICE:0,pas:-9.3 nom=p93
  vue "$2" $1 centre=0,9,-1 dir=.75,.45,.45 large=16 ratio=.8 soleil=.6,.6,.6 etat=ROTATION_HELICE:0,pas:86.1 nom=p861
  vue "$2" $1 centre=0,9,0 dir=-.80,.35,.48 large=16 ratio=.8 soleil=-.6,.6,.6 etat=ROTATION_HELICE:0,pas:19.5 nom=p195_d
  vue "$2" $1 centre=6.4,-30,-62 dir=-.75,-.62,.1 large=24 ratio=.6 soleil=-.6,-.5,.4 sol=0 etat=TRAIN:100,AMORTISSEUR:0 nom=mastic
  date +%T
done
