# essai_regime.py livre dans source\ : chemins donnes en clair, ou dossier de travail comme avant
import os
s=open('helice/essai_regime.py',encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r('''python essai_regime.py <dossier TBM projet tempo>
''','''python essai_regime.py <TBM960_HELICE.xml> <engines.cfg> <releves_films.json> <dossier de rpn.py>
''')
r('''T = sys.argv[1]; sys.path.insert(0, os.path.join(T, "atelier", "commun"))''','''if len(sys.argv) > 2: MODELE, MOTEUR, FILMS, COMMUN = sys.argv[1:5]
else: T = sys.argv[1]; MODELE, MOTEUR, FILMS, COMMUN = (os.path.join(T, *x.split("/")) for x in ("avion/projet/model/TBM960_HELICE.xml", "avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/config/engines.cfg", "cockpit/faits/faits_helice_moteur.json", "atelier/commun"))
sys.path.insert(0, COMMUN)''')
r('''X = open(os.path.join(T, "avion", "projet", "model", "TBM960_HELICE.xml"), encoding="utf-8")''','''X = open(MODELE, encoding="utf-8")''')
r('''E = open(os.path.join(T, "avion", "projet", "paquet", "PackageSources", "SimObjects", "Airplanes", "Rays_TBM960_Nez", "common", "config", "engines.cfg"), encoding="utf-8")''','''E = open(MOTEUR, encoding="utf-8")''')
r('''F = json.load(open(os.path.join(T, "cockpit", "faits", "faits_helice_moteur.json"), encoding="utf-8"))''','''F = json.load(open(FILMS, encoding="utf-8"))''')
open('avion/src/essai_regime.py','w',encoding='utf-8',newline='\n').write(s)
