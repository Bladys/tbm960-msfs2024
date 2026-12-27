# outils de la chaine moteur, a charger apres refonte/env.sh :  . refonte/chaine_moteur/env_m.sh
E="$R/essais/chaine_moteur"
libre_() { local p="/h/TBM 980/TBM 960/TBM projet tempo/refonte" a=1; while [ -e "$p/PAUSE_JEU" ] || { a=0; read -r a < "$p/ATTENTE"; [ "$a" = 1 ]; } 2>/dev/null; do sleep $((2 + RANDOM % 4)); done; }      # PC partage : attend une place
blm() { libre_; local s="$1"; shift; timeout "${LIMITE:-1500}" "$B52" $O --python "$s" -- "$@" < /dev/null 2>&1 | grep --line-buffered -v -E "^(Blender 5|Read blend|Saved \"|Fra:|Info: |00:|$)|use_nodes|DeprecationWarning|No mesh data to join|Blender quit"; return ${PIPESTATUS[0]}; }      # comme bl, au fil de l'eau
