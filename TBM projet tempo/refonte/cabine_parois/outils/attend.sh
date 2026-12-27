# attend.sh <journal> <motif> : rend la main quand le motif apparait, ou apres 9 min 40
for i in $(seq 1 57); do grep -qE "$2" "$1" 2>/dev/null && break; sleep 10; done; tail -${3:-2} "$1" | cut -c1-200; date; cat "/h/TBM 980/TBM 960/TBM projet tempo/refonte/ATTENTE"
