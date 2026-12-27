#!/bin/bash
# copie4.sh : attend que la coque ait depose ses formes et ses trois cartes (4096 pour la couleur et le relief, rien de change depuis une minute), puis lance reprend.sh et jours.py. ARRIVEE garde la place dans la file.
U="/h/TBM 980/TBM 960/TBM projet tempo"; cd "$U/cockpit_d/integration" || exit 1; S="$U/cockpit_d/zones/coque/sortie"; PY="$U/venv/Scripts/python.exe"; touch -d "2026-12-25 08:00" travail/repere_coque
pret() {
  for f in ALBD COMP NORM; do [ -s "$S/texture/CKP_COQUE_$f.png" ] || return 1; done
  [ "$S/coque_bas.blend" -nt travail/repere_coque ] || return 1
  ls "$S"/*.neuf "$S"/texture/*.neuf >/dev/null 2>&1 && return 1
  [ -z "$(find "$S" -maxdepth 2 -type f -newermt '-60 seconds')" ] || return 1
  "$PY" -B -c "import sys;from PIL import Image;sys.exit(any(Image.open(sys.argv[1]+'/texture/CKP_COQUE_%s.png'%s).size[0]!=4096 for s in ('ALBD','NORM')))" "H:${S#/h}"
}
until pret; do sleep 20; done
echo "coque deposee, vue a $(date +%H:%M:%S)"; ls -la --time-style=+%H:%M "$S" "$S/texture"
ARRIVEE=0600 DUREE=3600 bash outils/reprend.sh; c=$?; echo "reprend : code $c"
[ $c = 0 ] && { nice -n 8 "$PY" -X utf8 -B outils/jours.py > journaux/jours.txt 2>&1; tail -4 journaux/jours.txt | cut -c1-400; }; date "+fin %H:%M:%S"
