cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null 2>&1; T0="H:/TBM 980/TBM 960/TBM projet tempo"; J="$T0/refonte/porte6/img/c6b"; k=0
for a in "$@"; do k=$((k+1)); LIMITE=95 bl "$T0/refonte/porte6/cherche_issue.py" "$J/issue7.npz" $a > "$J/ch_$k.txt" 2>&1 & done; wait; for i in $(seq $k); do grep -hE "^R |Error" "$J"/ch_$i.txt | cut -c1-1500; done
