#!/bin/bash
# Lance Blender sans fenetre en attendant son tour (peu de places a la fois : la machine sert aussi a son proprietaire).
# usage : bash b.sh <secondes maxi> --python <script.py> -- <arguments>       (parametre timeout de l'outil : au moins secondes + 300, 600000 ms au plus)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null 2>&1
D="$SP/nez3/places"; mkdir -p "$D"; T=$1; shift; Q=""; T0=$SECONDS
rend() { [ -n "$Q" ] && { rm -f "$Q/pid"; rmdir "$Q" 2>/dev/null; }; }
trap rend EXIT INT TERM
while [ -z "$Q" ]; do
  N=$(cat "$SP/nez3/nombre.txt" 2>/dev/null || echo 3)
  for i in $(seq 1 $N); do
    if mkdir "$D/p$i" 2>/dev/null; then Q="$D/p$i"; echo $$ > "$Q/pid"; break; fi
    a=$(cat "$D/p$i/pid" 2>/dev/null); if [ -n "$a" ] && ! kill -0 "$a" 2>/dev/null; then rm -f "$D/p$i/pid"; rmdir "$D/p$i" 2>/dev/null; fi
  done
  [ -z "$Q" ] && { [ $((SECONDS - T0)) -gt 280 ] && { echo "FILE PLEINE : relance la meme commande"; exit 9; }; sleep 3; }
done
timeout "$T" "$B52" $O "$@" < /dev/null; r=$?; [ $r = 124 ] && echo "TEMPS DEPASSE"; exit $r
