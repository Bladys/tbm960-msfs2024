# les memes vues sur l'avion 0.7.0 : images/avant/avant_*.png et avant_s_*.png (sans sieges)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; export LIMITE=2400
cd "/h/TBM 980/TBM 960/TBM projet tempo"; SO="$R/cabine_meubles/images/avant"; mkdir -p refonte/cabine_meubles/images/avant; L='lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14'; V="$R/cabine_meubles/src/regarde_m.py"
bl "$V" "$J/TBM960_FUSELAGE.blend" "$SO/avant" cams=table,gros,volet,arriere,avant,sol,ecran passes=40 expo=.5 "$L" 2>&1 | grep -E "image|Error|Traceback"
bl "$V" "$J/TBM960_FUSELAGE.blend" "$SO/avant" cams=debout,seuil,loin13 calees=p02av,p07 etat=cabine:1 passes=40 expo=.5 "$L" 2>&1 | grep -E "image|Error|Traceback"
bl "$V" "$J/TBM960_FUSELAGE.blend" "$SO/avant_s" cams=rang_d,soute_b sans=CABINE_SIEGES,CABINE_PIEDS,CABINE_CEINTURES,CABINE_ACCOUDOIRS_SIEGES,CABINE_SURPIQURES passes=40 expo=.5 "$L" 2>&1 | grep -E "image|Error|Traceback"
echo "avant fini $(date +%H:%M:%S)"; cd "/h/TBM 980/TBM 960"
