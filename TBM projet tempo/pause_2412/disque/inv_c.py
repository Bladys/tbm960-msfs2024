# inventaire du Temp de C: par famille de noms : taille, nombre, dates, types de fichiers
import os,re,time,collections,json
from concurrent.futures import ThreadPoolExecutor
T=os.path.join(os.environ["LOCALAPPDATA"],"Temp"); t0=time.time()
def fam(n):
    if re.fullmatch(r"[a-z0-9]{8}\.[a-z0-9]{3}",n): return "XXXXXXXX.xxx"
    if re.fullmatch(r"[0-9a-fA-F-]{36}(\.tmp|\.\w+)?",n): return "GUID"+os.path.splitext(n)[1]
    return re.sub(r"[0-9a-f]{6,}|\d+","#",n,flags=re.I)[:46]
def va(e):
    s=n=0; r=0; x=collections.Counter()
    try: a=e.stat(follow_symlinks=False)
    except OSError: return e.name,0,0,0,x,1
    if e.is_symlink() or a.st_file_attributes&0x400: return e.name,0,0,a.st_mtime,x,2
    if e.is_file(follow_symlinks=False): x[os.path.splitext(e.name)[1].lower()]+=1; return e.name,a.st_size,1,a.st_mtime,x,0
    pile=[e.path]; m=a.st_mtime
    while pile:
        if time.time()-t0>50: r=3; break
        try: L=list(os.scandir(pile.pop()))
        except OSError: r=1; continue
        for f in L:
            try: b=f.stat(follow_symlinks=False)
            except OSError: continue
            if f.is_symlink() or b.st_file_attributes&0x400: r=2; continue
            if f.is_dir(follow_symlinks=False): pile.append(f.path)
            else: s+=b.st_size; n+=1; m=max(m,b.st_mtime); x[os.path.splitext(f.name)[1].lower()]+=1
    return e.name,s,n,m,x,r
with ThreadPoolExecutor(12) as p: L=list(p.map(va,list(os.scandir(T))))
json.dump([(a,b,c,d,dict(e),f) for a,b,c,d,e,f in L],open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"inv_c.json"),"w",encoding="utf8"))
F=collections.defaultdict(lambda:[0,0,0,0,collections.Counter(),set()])
for a,s,n,m,x,r in L:
    f=F[fam(a)]; f[0]+=s; f[1]+=1; f[2]+=n; f[3]=max(f[3],m); f[4]+=x; f[5].add(r)
print(len(L),"elements",round(sum(x[1] for x in L)/1e9,2),"Go",round(time.time()-t0),"s")
for k,v in sorted(F.items(),key=lambda z:-z[1][0])[:60]: print(f"{v[0]/1e6:7.0f} Mo {v[1]:5d} el. {v[2]:6d} f. {time.strftime('%d/%m',time.localtime(v[3]))} {k} {sorted(v[5])} {[a+':'+str(b) for a,b in v[4].most_common(4)]}")
