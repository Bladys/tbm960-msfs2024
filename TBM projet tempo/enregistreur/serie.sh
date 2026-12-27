# serie.sh : train en vol (essai court), puis parties choisies du vol d'essai (PARTIES, 1,2,3,8 par defaut), puis analyse. Options en plus passees a l'outil.
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur"; PARTIES=${PARTIES:-1,2,3,8}; L="lat=16.26821 lon=-61.54755 cap=100.84 altitude=5000 p1=187 p2=187 p3=47 p4=47 p5=169 p6=169 carb=1000"
[ "${TRAIN:-1}" = 1 ] && ./Essais2.exe train essais_jeu $L court=1 tenue=12 2>&1 | grep "poignee\|refus" | tr -d '\r'
./Essais2.exe vol essais_jeu $L parties=$PARTIES "$@" 2>&1 | grep "refus\|chargement\|termine\|interrompu" | tr -d '\r'
F=$(ls -t essais_jeu/vol_Rays*.csv | head -1); nice -n 10 timeout 80 ../venv/Scripts/python.exe -X utf8 -W ignore -B ../vol/polaire.py "$F" cd0=.0261 k=.0506 2>/dev/null
nice -n 10 timeout 60 ../venv/Scripts/python.exe -X utf8 -W ignore -B ../vol/reponses.py "$F" 2>/dev/null
nice -n 10 timeout 80 ../venv/Scripts/python.exe -X utf8 -W ignore -B ../vol/confronte.py "$F" 2>/dev/null
date +%H:%M:%S
