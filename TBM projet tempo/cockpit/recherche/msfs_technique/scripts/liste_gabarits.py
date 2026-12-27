# Relève le nom de chaque gabarit et de chaque fonction de paramètres du kit installé (lecture seule)
import re,os,json,sys
racine="C:/MSFS 2024 SDK/ModelBehaviorDefs"
sortie=sys.argv[1]
res={}
for base,_,fs in os.walk(racine):
    for f in fs:
        if not f.lower().endswith(".xml"): continue
        p=os.path.join(base,f).replace("\\","/")
        t=open(p,encoding="utf-8",errors="replace").read()
        t=re.sub(r"<!--.*?-->","",t,flags=re.S)
        rel=p[len(racine)+1:]
        for genre,nom in re.findall(r'<(Template|ParametersFn)\s+Name\s*=\s*"([^"]+)"',t):
            res.setdefault(rel.split("/")[0],{}).setdefault(nom,[]).append([genre,rel])
json.dump(res,open(sortie,"w",encoding="utf-8"),ensure_ascii=False,indent=0)
for k,v in res.items(): print(k,len(v))
