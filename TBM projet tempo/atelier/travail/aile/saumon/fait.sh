# assemble, construit et controle le module (a lancer apres avoir lu env.sh)
"$PY" "$TR/saumon/etude/assemble.py" "$FD" "$TR/saumon/etude" && bl "$CO/construire.py" "$TR/saumon" brut modules=saumon nom=saumon.blend 2>&1 | grep -v "^  File\|^$" | tail -${1:-9} | cut -c1-1100 && bl "$CO/controle.py" "$TR/saumon/saumon.blend" saumon 2>&1 | tail -${2:-14} | cut -c1-300
