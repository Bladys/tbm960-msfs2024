# derniers controles d'ensemble : GUID uniques sur tout le paquet, references de fichiers des attachements, sommes des sections cfg en double
import os,re,collections,configparser
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/"
C=collections.defaultdict(set)
for r,_,F in os.walk(S):
    for f in F:
        p=os.path.join(r,f)
        if f.endswith((".cfg",".xml",".fx")):
            t=open(p,encoding="utf-8").read(); q=os.path.relpath(p,S).replace("\\","/")
            if t.startswith("\ufeff"): print("BOM",q)
            if f.endswith(".cfg"):
                sec=re.findall(r"(?m)^\s*\[([^\]]+)\]",t); d=[k for k,n in collections.Counter(s.upper() for s in sec).items() if n>1]
                if d: print("section en double",q,d)
                cur=None; vus=set()
                for i,l in enumerate(t.splitlines(),1):
                    l=l.split(";")[0].strip()
                    m=re.match(r"\[([^\]]+)\]",l)
                    if m: cur=m.group(1).upper(); vus=set(); continue
                    if "=" in l:
                        k=l.split("=")[0].strip().lower()
                        if k in vus: print("cle en double",q,i,cur,k)
                        vus.add(k)
                    elif l: print("ligne sans =",q,i,l[:80])
            if "\t" in t and f.endswith(".cfg"): print("tabulation",q)
            for g in re.findall(r"\{[0-9A-Fa-f]{8}-[0-9A-Fa-f-]{27}\}",t): C[g.upper()].add(q)
print("GUID :",len(C),"en double entre fichiers :",{g:v for g,v in C.items() if len(v)>1})
