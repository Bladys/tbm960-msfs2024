# pese les dossiers du projet sans suivre les raccourcis ; 50 s au plus ; ecrit pese.json
import os, sys, time, json, stat
from concurrent.futures import ThreadPoolExecutor
R=sys.argv[1]; FIN=time.time()+50
def lien(e):
    try: return bool(e.stat(follow_symlinks=False).st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    except OSError: return True
def pese(d):
    n=t=g=0; gros=[]; ext={}; pile=[d]; fini=True
    while pile:
        if time.time()>FIN: fini=False; break
        try: it=list(os.scandir(pile.pop()))
        except OSError: continue
        for e in it:
            if lien(e): continue
            if e.is_dir(follow_symlinks=False): pile.append(e.path); continue
            s=e.stat(follow_symlinks=False).st_size; n+=1; t+=s; x=os.path.splitext(e.name)[1].lower(); ext[x]=ext.get(x,0)+s
            if s>95e6: gros.append((s,e.path))
    return d,n,t,gros,ext,fini
D=[e.path for e in os.scandir(R) if e.is_dir(follow_symlinks=False) and not lien(e)]
with ThreadPoolExecutor(12) as x: L=list(x.map(pese,D))
L.sort(key=lambda r:-r[2]); f=[e for e in os.scandir(R) if e.is_file()]; print(os.path.basename(R),": fichiers a la racine",len(f),"%.2f Go"%(sum(e.stat().st_size for e in f)/1e9))
for d,n,t,g,ext,fi in L[:int(sys.argv[2])]: print("%-30s %7d f %7.2f Go%s  >95Mo:%d  %s"%(os.path.basename(d),n,t/1e9,"" if fi else " (et plus)",len(g)," ".join("%s %.1f"%(k or "-",v/1e9) for k,v in sorted(ext.items(),key=lambda u:-u[1])[:4])))
print("autres",len(L[int(sys.argv[2]):]),"dossiers %.2f Go"%(sum(r[2] for r in L[int(sys.argv[2]):])/1e9))
