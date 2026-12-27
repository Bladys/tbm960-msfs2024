. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
D="$SP/avion/corr/train"; DW="$W/avion/corr/train"
vue() { p="$1"; o="$2"; shift 2; bash "$SP/nez3/b.sh" 200 --python "$W/avion/src/rendre_avion.py" -- "$p" "$DW/img/$o" - 1400 34 "$@" 2>&1 | grep -i "error\|erreur\|TEMPS\|PLEINE" | tail -1 | cut -c1-200; }
AV="$W/avion/revue/projet"; AP="$DW/projet_vue"
vue "$AP" ap centre=6.4,-29,-52.5 dir=-.75,-.62,.1 large=6 ratio=.6 soleil=-.6,-.5,.4 sol=0 etat=TRAIN:100,AMORTISSEUR:0 nom=mastic_pres
vue "$AV" av centre=6.4,-29,-52.5 dir=-.75,-.62,.1 large=6 ratio=.6 soleil=-.6,-.5,.4 sol=0 etat=TRAIN:100,AMORTISSEUR:0 nom=mastic_pres
for t in 10 50 100; do vue "$AP" ap centre=6.6,-26.2,-84 dir=.55,-.80,-.25 large=10 ratio=.7 soleil=.5,-.7,-.2 sol=0 etat=TRAIN:$t,AMORTISSEUR:0 nom=charn_$t; done
vue "$AP" ap centre=-6.6,-26.2,-84 dir=-.55,-.80,-.25 large=10 ratio=.7 soleil=-.5,-.7,-.2 sol=0 etat=TRAIN:100,AMORTISSEUR:0 nom=charn_d100
vue "$AP" ap centre=0,-27,-67 dir=.05,-1,.02 large=44 ratio=.45 soleil=.3,-.9,.3 sol=0 etat=TRAIN:0,AMORTISSEUR:0 nom=ferme_dessous
date +%T
