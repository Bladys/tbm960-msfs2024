# coherence.py <dossier TBM projet tempo> : l'avion d'essai correspond-il a sa source, au changement de noms pres ? Lecture seule.
import sys,os,io
T=sys.argv[1]; os.environ["TBM960_COPIE"]="final"; sys.dont_write_bytecode=True; sys.path.insert(0,T+"/cockpit_d/integration/outils"); os.chdir(T+"/cockpit_d/integration")
import essai as E
print(E.PAQUET,E.OBJET,E.PAGES,E.DE[-60:],E.VERS[-60:]); faux=[];manque=[];lies=0;n=0
for r in E.fichiers(E.DE):
    if not E.garde(r): continue
    a=E.DE+"/"+r; b=E.VERS+"/"+E.nom(r); n+=1
    if not os.path.exists(b): manque.append(E.nom(r)); continue
    if r.lower().endswith(E.TEXTES):
        if E.texte(r,open(a,"rb").read())!=open(b,"rb").read(): faux.append(E.nom(r))
    else: lies+=os.path.samefile(a,b); 
print(n,"fichiers ;",lies,"partages ; differents :",len(faux),sorted(faux)[:40],"; manquants :",manque[:10])
