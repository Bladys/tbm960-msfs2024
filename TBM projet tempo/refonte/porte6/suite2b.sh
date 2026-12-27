cd "/h/TBM 980/TBM 960/TBM projet tempo"; S=refonte/porte6
for e in 1.7 1.8; do bash refonte/outils/assemblage.sh base=refonte/porte6/montage lettres=CGSTDP $e > $S/montage/journaux/etape_$e.txt 2>&1; c=$?; grep -E "^(ok|ECHEC|arret|A VOIR| *ECHEC)" $S/montage/journaux/etape_$e.txt | cut -c1-240; echo "etape $e code $c $(date +%H:%M)"; [ $c = 0 ] || [ $e = 1.8 ] || exit 1; done
