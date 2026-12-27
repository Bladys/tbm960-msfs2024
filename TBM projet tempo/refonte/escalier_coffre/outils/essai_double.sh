# les deux essais complets de la zone en deux Blender seulement : construit et cuit, puis (peinture sans Blender), puis finit et rend toutes les vues.   bash essai_double.sh <prefixe des images> [2048]
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIMITE=14000 ATLAS=${2:-2048}; X=$1; Z=refonte/escalier_coffre; L=$Z/images/double_$X.log; : > $L; I="$R/escalier_coffre/images"; IP="$RP/escalier_coffre/images"; O_="$R/escalier_coffre/outils"; E1="$R/essais/escalier_coffre"; E2="$R/essais/issue"; P1="$RP/essais/escalier_coffre"; P2="$RP/essais/issue"; h() { echo "$1 $(date +%H:%M:%S)" >> $L; }
rm -f "$P1/fus1.blend" "$P2/fus1.blend"
cat > "$IP/_d1.txt" <<F
"$SF/construire_fus.py" "$E1" modules=escalier,coffre nom=fus1.blend
"$SF/construire_fus.py" "$E2" modules=vitrage nom=fus1.blend
"$SF/cuire_fus.py" "$E1" TD
"$SF/cuire_fus.py" "$E2" TDAC
F
bl "$O_/suite.py" "$I/_d1.txt" > $Z/images/_d1.log 2>&1; grep -E "Error|Traceback|assert|triangles|ECHEC|SUITE|^---" $Z/images/_d1.log | tail -n 30 | cut -c1-220 >> $L; h cuit
[ -e "$P1/fus1.blend" ] && [ -e "$P2/fus1.blend" ] && ! grep -q ECHEC $Z/images/_d1.log || { echo "ARRET" >> $L; exit 1; }
peint() { local E="$1" EP="$2" LL=$3 X_="$2/projet/texture" n q NOMS; NOMS=$("$PY" -X utf8 -B -c "import sys; sys.path.insert(0, sys.argv[1]); import jeux_fus as J; print(' '.join(J.JEUX[l]['mat'] for l in sys.argv[2] if l in J.JEUX))" "$SF" "$LL" | tr -d '\r'); for n in $NOMS TBM960_ETIQUETTES; do for q in ALBD COMP NORM; do rm -f "$X_/${n}_$q.png"; done; done
  "$PY" -X utf8 -B "$SF/peindre_fus.py" "$E" "$E/projet/texture" $LL > "$EP/journaux/peint.log" 2>&1; "$PY" -X utf8 -B "$SF/etiquettes_fus.py" "$E" "$E/projet/texture" >> "$EP/journaux/peint.log" 2>&1; grep -E "Error|Traceback" "$EP/journaux/peint.log" | tail -4 | cut -c1-220 >> $L
  for f in "$AP/projet/texture/TBM960_ETIQUETTES_"*.png; do n=$(basename "$f"); [ -e "$X_/$n" ] || cp "$f" "$X_/$n"; done; }
peint "$E1" "$P1" TD; peint "$E2" "$P2" TDAC; h peint
rm -f "$P1/projet/TBM960_FUSELAGE.blend" "$P2/projet/TBM960_FUSELAGE.blend"
bash $Z/outils/finale_vues.sh $X PEROCGML I J "$3" fini; h vues; echo "FIN DOUBLE" >> $L
