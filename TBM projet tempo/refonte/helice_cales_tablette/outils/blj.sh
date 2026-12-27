# suite <liste.json> <journal> : lance suite.py sur une liste d'etapes, un seul Blender a la fois pour cette zone (verrou), par la file commune du PC (ATTENTE, DEPART, PAUSE_JEU) et avec 4 Go libres
# blj <journal> <script> <arguments...> : un seul script, meme file
RF="/h/TBM 980/TBM 960/TBM projet tempo/refonte"; VERROU="$RF/essais/.blender_hct"; PAUSE="$RF/PAUSE_JEU"; MEMO=${MEMO:-4}
prend_verrou() { until mkdir "$VERROU" 2>/dev/null; do local p=$(cat "$VERROU/pid" 2>/dev/null); if [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null; then rm -rf "$VERROU"; else sleep 2; fi; done; echo $$ > "$VERROU/pid"; }
rend_verrou() { rm -rf "$VERROU"; }
libre() { local k v u; while read -r k v u; do [ "$k" = MemFree: ] && { [ "$v" -ge $((MEMO * 976563)) ]; return; }; done < /proc/meminfo; return 1; }      # MEMO en Go (milliards d'octets) ; aucun programme lance, pour ne pas charger le PC pendant l'attente
file_() { local a=0; read -r a 2>/dev/null < "$RF/ATTENTE"; [ "$a" = 1 ]; }
pret() { local n=0; while [ -e "$PAUSE" ] || file_ || ! libre || ! mkdir "$RF/DEPART" 2>/dev/null; do n=$((n + 1)); [ $((n % 60)) != 0 ] || [ -z "$(find "$RF/DEPART" -maxdepth 0 -mmin +1 2>/dev/null)" ] || rmdir "$RF/DEPART" 2>/dev/null; sleep 2; done; }
blj() { prend_verrou; pret; local j="$1" s="$2"; shift 2
  timeout "${LIMITE:-3000}" "$B52" $O --python "$s" -- "$@" < /dev/null 2>&1 | grep --line-buffered -v -E "^(Blender 5|Read blend|Saved \"|Fra:|Info: |00:|$)|use_nodes|DeprecationWarning" > "$j"; local c=${PIPESTATUS[0]}; echo "code $c, $(date +%H:%M:%S)" >> "$j"; rend_verrou; return $c; }
suite() { local c n; [ -n "$REPRISE" ] || rm -f "$1.fait"; for n in 1 2 3 4; do LIMITE=${LIMITE:-14400} blj "$2.$n" "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils/suite.py" "$1"; c=$?; [ $c = 0 ] && ! grep -q "suite finie" "$2.$n" && c=99; [ $c = 0 ] && break; done; return $c; }      # un arret brutal de Blender : on reprend a l'etape suivante ; REPRISE=1 garde les etapes deja faites
