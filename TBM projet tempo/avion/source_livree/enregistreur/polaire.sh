# polaire.sh [options de Essais2] : traine au ralenti et reponse en tangage et en lacet de notre avion, environ 2 min ; puis analyse
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur"; PARTIES=${PARTIES:-2,8}
./Essais2.exe vol essais_jeu lat=16.26821 lon=-61.54755 cap=100.84 p1=187 p2=187 p3=47 p4=47 p5=169 p6=169 carb=1000 altitude=5000 parties=$PARTIES "$@" 2>&1 | tail -1 | tr -d '\r'
F=$(ls -t essais_jeu/vol_Rays*.csv | head -1); echo "$F"; nice -n 10 timeout 60 ../venv/Scripts/python.exe -X utf8 -W ignore -B ../vol/polaire.py "$F" cd0=.0261 k=.0506 2>/dev/null
nice -n 10 timeout 60 ../venv/Scripts/python.exe -X utf8 -W ignore -B ../vol/reponses.py "$F" 2>/dev/null
