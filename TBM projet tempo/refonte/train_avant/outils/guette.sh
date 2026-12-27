# guette.sh <motif> : attend le motif dans chaine.log, un regard toutes les 30 s, 9 min 30 au plus
L="/h/TBM 980/TBM 960/TBM projet tempo/refonte/essais/train_avant/journaux/chaine.log"
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19; do grep -q "$1\|arret\|ECHEC" "$L" 2>/dev/null && break; sleep 30; done
tail -4 "$L" 2>&1 | cut -c1-130
