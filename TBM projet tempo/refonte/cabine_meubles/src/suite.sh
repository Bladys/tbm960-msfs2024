# tour complet : chaine (definition $2), vues (images/$1), controles.   bash suite.sh t4 2048 [vues : abc]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; export LIMITE=2400
cd "/h/TBM 980/TBM 960/TBM projet tempo"; J_=refonte/cabine_meubles/journaux; TOUR=$1
bash refonte/cabine_meubles/essai.sh ${2:-2048} dcurpf > $J_/essai_$TOUR.log 2>&1; cd "/h/TBM 980/TBM 960/TBM projet tempo"; echo "chaine finie $(date +%H:%M:%S)" >> $J_/essai_$TOUR.log
bash refonte/cabine_meubles/src/vues.sh $TOUR ${3:-abc} > $J_/vues_$TOUR.log 2>&1; cd "/h/TBM 980/TBM 960/TBM projet tempo"
bl "$SF/controle_fus.py" "$R/essais/cabine_meubles/fus1.blend" cabine_meubles > $J_/controle_$TOUR.log 2>&1
for e in cabine issue; do bl "$SF/collisions_fus.py" "$R/essais/cabine_meubles/fus1.blend" module=cabine_meubles min=.04 etats=$e; done > $J_/collisions_$TOUR.log 2>&1
echo "suite finie $(date +%H:%M:%S)" >> $J_/controle_$TOUR.log
