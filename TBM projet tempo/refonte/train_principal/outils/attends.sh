# bash attends.sh <journal> [minutes] : attend SUITE / EXCEPTION dans un journal
for i in $(seq 1 $((${2:-9}*2))); do grep -qa "SUITE\|EXCEPTION" "$1" 2>/dev/null && break; sleep 29; done; date; cd "$(dirname "$1")"; for f in $(ls -tr *.log); do grep -ha "^###.*\(fait\|ERREUR\)\|SUITE\|EXCEPTION" $f | cut -c1-120; done | tail -14; tail -1 $(ls -t *.log | head -1) | cut -c1-160
