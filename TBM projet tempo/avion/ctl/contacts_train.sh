. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"
timeout 200 "$B52" $O --python "$W/avion/src/joindre.py" -- "$W/avion/ctl/nez1.blend" "$W/avion/travail/train1.blend" "$W/avion/travail_m/moteur1.blend" < /dev/null > "$SP/avion/ctl/joindre.log" 2>&1
timeout 1500 "$B52" $O --python "$W/avion/src/collisions_train.py" -- "$W/avion/ctl/nez1.blend" capot=1 fixes=1 etats=tout < /dev/null > "$SP/avion/ctl/collisions.log" 2>&1
timeout 600 "$B52" $O --python "$W/avion/src/espaces_train.py" -- "$W/avion/ctl/nez1.blend" < /dev/null > "$SP/avion/ctl/espaces.log" 2>&1
