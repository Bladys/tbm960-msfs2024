# recopie les derniers .blend des voisins, les reunit avec mon module et lance les essais de collision ; ensemble.sh [sans_copie]
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; T="$SP/train/travail"; V="$T/verin/voisins"; U="$W/train/travail/verin/voisins"
B52="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; export BLENDER_SYSTEM_SCRIPTS="" PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8; O="--background --factory-startup --disable-autoexec -noaudio --offline-mode --python-exit-code 7"
if [ "$1" != "sans_copie" ]; then for m in corps bas trappes soute direction phare roue; do f="$T/$m/$m.blend"; [ -f "$f" ] && cp "$f" "$V/$m.blend" && echo "$m $(date -r "$f" +%H:%M)"; done; cp "$T/capot/sortie/moteur0.blend" "$V/capot.blend" && echo "capot $(date -r "$T/capot/sortie/moteur0.blend" +%H:%M)"; fi
cp "$T/verin/verin.blend" "$V/verin.blend"
L=""; for m in verin corps bas phare roue trappes soute direction; do L="$L $U/$m.blend"; done
"$B52" $O --python "$W/train/src/joindre.py" -- "$U/tout.blend" $L < /dev/null 2>&1 | tail -1
"$B52" $O --python "$W/train/src/joindre.py" -- "$U/avec_capot.blend" $L "$U/capot.blend" < /dev/null 2>&1 | tail -1
( "$B52" $O --python "$W/train/src/collisions_train.py" -- "$U/tout.blend" module=verin min=.04 etats=tout < /dev/null > "$V/coll1.txt" 2>&1 ) &
P1=$!
"$B52" $O --python "$W/train/src/collisions_train.py" -- "$U/avec_capot.blend" module=verin min=.04 etats=tout capot=1 fixes=1 < /dev/null > "$V/coll2.txt" 2>&1
wait $P1
echo "=== train"; grep -v "^Blender\|^$\|quit" "$V/coll1.txt" | tail -25; echo "=== avec capot et fixes"; grep -v "^Blender\|^$\|quit" "$V/coll2.txt" | tail -30
