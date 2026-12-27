# captures.sh dossier etat... : une capture PNG 1464 x 984 par etat, par Edge sans fenetre (profil sur H:)
D="$1"; shift; mkdir -p "$D"; E="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"; P="H:/TBM 980/TBM 960/TBM projet tempo/tablette/travail_pages/profil_edge${PROFIL}"
for e in "$@"; do
  q="etat=$e"; case "$e" in *=*) q="$e";; esac; n=$(echo "$e" | tr '&=' '__')
  timeout 40 "$E" --headless=new --disable-gpu --no-first-run --no-default-browser-check --disable-sync --disable-extensions --hide-scrollbars --mute-audio --user-data-dir="$P" --window-size=1464,984 --force-device-scale-factor=1 --virtual-time-budget=9000 --screenshot="$(cygpath -m "$D")/$n.png" "http://127.0.0.1:8964/?fige=1&$q" >/dev/null 2>&1
done
ls "$D" | wc -l
