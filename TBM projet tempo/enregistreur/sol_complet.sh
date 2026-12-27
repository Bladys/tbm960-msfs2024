# sol_complet.sh : essais au sol, decollages et atterrissages avec les reglages charges, puis comparaison au manuel. ESSAIS=liste (par defaut tout)
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur"; L="lat=16.26821 lon=-61.54755 cap=100.84"; M66="p1=187 p2=187 p3=47 p4=47 p5=169 p6=169"; PY=../venv/Scripts/python.exe
dit() { grep "refus\|chargement\|termine\|interrompu\|perdu" | tr -d '\r' | cut -c1-200; }
for e in ${ESSAIS:-moteur frein inversion tire dec66 dec74 att71 att62 sol}; do echo "== $e $(date +%H:%M:%S)"
case $e in
moteur) ./Essais2.exe moteur essais_jeu $L $M66 carb=1000 2>&1 | dit; nice -n 10 timeout 60 $PY -X utf8 -W ignore -B loi_moteur.py $(ls -t essais_jeu/moteur_Rays*.csv | head -1) 2>/dev/null | cut -c1-200;;
frein) ./Essais2.exe frein essais_jeu $L $M66 carb=1000 pointfixe=1 2>&1 | dit; nice -n 10 timeout 80 $PY -X utf8 -W ignore -B analyse_sol.py $(ls -t essais_jeu/frein_Rays*.csv | head -1) 2>/dev/null | cut -c1-240;;
inversion) ./Essais2.exe inversion essais_jeu $L $M66 carb=1000 2>&1 | dit; nice -n 10 timeout 60 $PY -X utf8 -W ignore -B loi_moteur.py $(ls -t essais_jeu/inversion_Rays*.csv | head -1) 2>/dev/null | cut -c1-200;;
tire) bash tire.sh 2>&1 | tail -12 | cut -c1-200;;
dec66) ./Essais2.exe decollage essais_jeu $L $M66 carb=940 vr=${VR66:-85} 2>&1 | dit; nice -n 10 timeout 60 $PY -X utf8 -W ignore -B ../vol/confronte.py $(ls -t essais_jeu/decollage_Rays*.csv | head -1) 2>/dev/null | cut -c1-200;;
dec74) ./Essais2.exe decollage essais_jeu $L p1=187 p2=187 p3=0 p4=0 p5=111 p6=111 carb=1954 vr=${VR74:-90} 2>&1 | dit; nice -n 10 timeout 60 $PY -X utf8 -W ignore -B ../vol/confronte.py $(ls -t essais_jeu/decollage_Rays*.csv | head -1) 2>/dev/null | cut -c1-200;;
att71) ./Essais2.exe atterrissage essais_jeu $L p1=187 p2=187 p3=0 p4=0 p5=111 p6=111 carb=1670 vapp=85 ${ATT71:-frein=.8} 2>&1 | dit; nice -n 10 timeout 60 $PY -X utf8 -W ignore -B ../vol/confronte.py $(ls -t essais_jeu/atterrissage_Rays*.csv | head -1) 2>/dev/null | cut -c1-200;;
att62) ./Essais2.exe atterrissage essais_jeu $L $M66 carb=600 vapp=80 ${ATT62:-frein=.8} 2>&1 | dit; nice -n 10 timeout 60 $PY -X utf8 -W ignore -B ../vol/confronte.py $(ls -t essais_jeu/atterrissage_Rays*.csv | head -1) 2>/dev/null | cut -c1-200;;
sol) ./Essais2.exe sol essais_jeu $L $M66 carb=1000 2>&1 | dit; nice -n 10 timeout 90 $PY -X utf8 -W ignore -B analyse_sol.py $(ls -t essais_jeu/sol_Rays*.csv | head -1) json=mesures_sol_960.json 2>/dev/null | cut -c1-240;;
esac; done; date +%H:%M:%S
