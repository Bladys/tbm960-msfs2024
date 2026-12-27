# usage : [CORRIGE=1|AXE=1] lance.sh construire [modules] [nom.blend] | controle | voir <args...> | collisions <args>   (BL=fichier.blend)
export LUM; SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; M=coffre; D="$W/fuselage/travail/$M"; export CORRIGE AXE; BL=${BL:-$M.blend}
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"; c=$1; shift
FILTRE='DeprecationWarning|use_nodes|Info: Saved|^$|Blender quit|Blender 5.2|Read blend'
case $c in
 construire) PROG=construire_fus.py timeout 580 "$B52" $O --python "$D/corrige.py" -- "$D" brut modules=${1:-peau,coffre} nom=${2:-$M.blend} $3 < /dev/null 2>&1 | grep -vE "$FILTRE";;
 controle) "$B52" $O --python "$W/fuselage/src/controle_fus.py" -- "$D/$BL" $M < /dev/null 2>&1 | grep -vE "$FILTRE";;
 voir) PROG=voir_fus.py "$B52" $O --python "$D/corrige.py" -- "$D/$BL" "$D/${VU:-vues}" "$@" < /dev/null 2>&1 | grep -E "RENDU|rror|Trace|File|inconnu" ;;
 collisions) PROG=collisions_fus.py "$B52" $O --python "$D/corrige.py" -- "$D/$BL" module=$M "$@" < /dev/null 2>&1 | grep -vE "$FILTRE";;
esac
if [ "$c" = bords ]; then "$B52" $O --python "$D/bords.py" -- "$D/$BL" "$@" < /dev/null 2>&1 | grep -E "BORDS|ABSENT|boite|^\[|rror"; fi
if [ "$c" = compte ]; then "$B52" $O --python "$D/compte.py" -- "$D/$BL" "$@" < /dev/null 2>&1 | grep -E "^ *[0-9]+ [A-Z]|TOTAL|rror"; fi
