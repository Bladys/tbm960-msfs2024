w() { bl "$CO/voir.py" "$TR/peau/ens.blend" "$TR/peau/vues" "$@" 2>&1 | grep -i -E "error|Traceback" ; }
AV="avec=$FD/references/avion.blend"
