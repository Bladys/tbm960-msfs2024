# liste exacte des fichiers a envoyer (chemins relatifs a H:/TBM 980/TBM 960), separes par NUL. Usage : liste.py sources|avion
import json, os, re, sys, glob
A="H:/TBM 980/TBM 960"; T="TBM projet tempo"; G=A+"/"+T+"/pause_2412/github/"; quoi=sys.argv[1]; out=[]; ecarte={}
NON=re.compile(r"^(pause_2412/(sources|github/(choix|perso|fouille|cherche_id))|pause_2312|racine_scratchpad|sauve|atelier_essai|cockpit_d/pilote_auto/doc/|cockpit_d/references|refonte/retours_copie8/(sauve|pause_2812)/)|/wav/|recherche_simbrief\.md$|FTSiM-TBM-WAV")
RES=re.compile(r"(^|/)(con|prn|aux|nul|com[0-9]|lpt[0-9])(\.[^/]*)?(/|$)",re.I); reserves=[]          # noms reserves par Windows : git refuse de les lire et annule tout l'ajout
def met(p,raison=None):
    if RES.search(p): reserves.append(p); return
    s=os.path.getsize(A+"/"+p)
    if s>95e6: ecarte[p]=s
    else: out.append((p,s))
if quoi=="sources":
    for f,_ in json.load(open(G+"choix2.json",encoding="utf-8")):
        if not NON.search(f) and os.path.exists(A+"/"+T+"/"+f) and not f.startswith(("refonte/avion/projet/","cockpit_d/integration/final/projet/")): met(T+"/"+f)
    for f in os.listdir(A):
        if os.path.isfile(A+"/"+f) and f.lower().endswith((".md",".html",".cmd",".blend")): met(f)
    for d in ("source","integration"):
        for r,_,fs in os.walk(A+"/"+d):
            for f in fs:
                if "__pycache__" not in r and not f.endswith((".pyc",".exe",".dll")): met(os.path.relpath(os.path.join(r,f),A).replace("\\","/"))
    for m in ("cockpit_d/zones/*/sortie/*.blend","refonte/porte6/montage/fus/fus1.blend","refonte/porte6/montage/fus/modules/*.blend","refonte/avion/projet/*.blend","refonte/porte6/refs/video_n1253c/FICHE.md"):
        for p in glob.glob(A+"/"+T+"/"+m): met(os.path.relpath(p,A).replace("\\","/"))
else:
    b=T+"/cockpit_d/integration/final/projet"; wav=0
    for r,ds,fs in os.walk(A+"/"+b):
        for f in fs:
            p=os.path.relpath(os.path.join(r,f),A).replace("\\","/")
            if f.endswith((".exe",".dll",".ktx2",".pyc")): continue
            if "TBM960_Sons930" in p and f.lower().endswith(".wav"): wav+=1; continue
            met(p)
    print("sons FTSiM laisses de cote :",wav)
out=sorted(dict(out).items()); open(G+quoi+".lst","wb").write(b"\0".join(p.encode() for p,_ in out)); e={}
for p,s in out: x=os.path.splitext(p)[1].lower(); n,t=e.get(x,(0,0)); e[x]=(n+1,t+s)
print(quoi,len(out),"fichiers %.0f Mo ; trop gros :"%(sum(s for _,s in out)/1e6),[(k[-60:],round(v/1e6)) for k,v in ecarte.items()]); print({k:(n,round(t/1e6,1)) for k,(n,t) in sorted(e.items(),key=lambda u:-u[1][1])[:12]})
print("noms reserves par Windows, non envoyes :",reserves)
