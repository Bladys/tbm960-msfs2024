cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; Q=refonte/retours_copie6/porte; T="H:/TBM 980/TBM 960/TBM projet tempo"; M="$T/refonte/porte6/montage/fus/modules"
nice -n 15 bash refonte/porte6/montage.sh porte_pilote > $Q/w/montage.log 2>&1
LIMITE=600 bl "$T/$Q/w/sort_c.py" "$M/mod_porte_pilote.blend" "$T/$Q/w/mod.npz" "$T/refonte/porte6/sortie/decors" > $Q/w/sort.log 2>&1
cat $Q/w/montage.log; grep "pieces \|Error\|etiquette_prise\|deroulee" $Q/w/sort.log
