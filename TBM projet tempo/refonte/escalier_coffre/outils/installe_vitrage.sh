# Installe mes changements de l'issue dans pieces_fus_vitrage.py SANS effacer ceux des autres auteurs (hublots, parois) :
# fusion a trois : ma base (derniere version installee par moi), ma copie de travail, le fichier commun actuel.   bash installe_vitrage.sh
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; Z=refonte/escalier_coffre; C="$SF/pieces_fus_vitrage.py"
if cmp -s "$C" $Z/base_vitrage.py; then echo "commun inchange depuis ma derniere installation"; cp $Z/essai_vitrage.py $Z/_fusion.py
else echo "commun change par un autre auteur : fusion"; cp $Z/essai_vitrage.py $Z/_fusion.py; git merge-file -L moi -L base -L commun $Z/_fusion.py $Z/base_vitrage.py "$C" || { echo "CONFLIT : rien n'est installe, voir $Z/_fusion.py"; exit 1; }; fi
"$PY" -X utf8 -m py_compile $Z/_fusion.py && cp $Z/_fusion.py "$C" && cp $Z/_fusion.py $Z/essai_vitrage.py && cp $Z/_fusion.py $Z/base_vitrage.py && rm -f $Z/_fusion.py && echo "installe" && ls -la "$C"
