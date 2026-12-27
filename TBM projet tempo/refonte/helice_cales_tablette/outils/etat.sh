# ou en sont mes travaux
cd "/h/TBM 980/TBM 960/TBM projet tempo"; echo "$(date +%H:%M:%S)  $(ls refonte/PAUSE_JEU 2>/dev/null)  libre $(awk '/MemFree/ {printf "%.1f", $2/1048576}' /proc/meminfo) Go"
for f in refonte/essais/helice/journaux/chaine_e*.log refonte/essais/tablette/chaine_e*.log refonte/essais/cales/chaine_e*.log refonte/essais/cales/fin_e*.log; do [ -e "$f" ] && [ -n "$(find "$f" -mmin -${1:-60} 2>/dev/null)" ] && { echo "== $f"; tail -4 "$f" | cut -c1-230; }; done
f=$(ls -t refonte/essais/helice/journaux/*.log | head -1); echo "-- $f"; tail -2 "$f" | cut -c1-260; f=$(ls -t refonte/tablette/travail/*.log | head -1); echo "-- $f"; tail -2 "$f" | cut -c1-260; f=$(ls -t refonte/essais/cales/journaux/*.log | head -1); echo "-- $f"; tail -2 "$f" | cut -c1-260
cd "/h/TBM 980/TBM 960"
