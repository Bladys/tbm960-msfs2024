# cherche dans TOUTE la copie (sauf images, sons, tableaux) ce qui vise l'original. Lecture seule. Ecrit cherche.json
import os,re,json,time,collections
from concurrent.futures import ThreadPoolExecutor
B="H:/TBM 960 V2/TBM 960"; H=os.path.dirname(os.path.abspath(__file__)); t0=time.time()
SAUTE={".png",".jpg",".jpeg",".webp",".gif",".wav",".mp3",".mp4",".ktx2",".bin",".npy",".npz",".blend",".pdf",".ttf",".woff2",".glb",".tri",".im",".drap",".pgm",".zip",".dds"}
M=[rb"TBM 980",rb"TBM\\ 980",rb"TBM%20980",rb"422729026642",rb"H--TBM-980",rb"cache_et_journaux",rb"Community2024",rb"rays-aircraft-tbm960-[a-z]+",rb"Rays_TBM960_[A-Za-z]+",rb"Rays/TBM960C?/",rb"TBM~1"]
R1=re.compile(b"|".join(b"("+m+b")" for m in M)); u=lambda s:s.encode("utf-16-le"); R2=re.compile(b"|".join(re.escape(u(s)) for s in ("TBM 980","422729026642","rays-aircraft-tbm960")))
F=[]; pile=[B]
while pile:
    for e in os.scandir(pile.pop()):
        if e.is_dir(follow_symlinks=False): pile.append(e.path)
        elif os.path.splitext(e.name)[1].lower() not in SAUTE: F.append((e.path[len(B)+1:].replace("\\","/"),e.stat().st_size))
F.sort()
def va(x):
    b=open("\\\\?\\"+(B+"/"+x[0]).replace("/","\\"),"rb").read(); c=collections.Counter(M[m.lastindex-1].decode() for m in R1.finditer(b)); n=len(R2.findall(b)) if (b[:2] in(b"\xff\xfe",b"\xfe\xff") or b"\0" in b[:4000]) else 0
    if n: c["UTF16"]+=n
    return (x[0],dict(c)) if c else None
with ThreadPoolExecutor(8) as p: R=[r for r in p.map(va,F) if r]
json.dump(R,open(H+"/cherche.json","w")); print(len(F),"fichiers lus, %.1f Go, %d s"%(sum(s for _,s in F)/1e9,time.time()-t0)); T=collections.Counter(); X=collections.defaultdict(collections.Counter)
for r,c in R:
    for k,v in c.items(): T[k]+=1; X[k][os.path.splitext(r)[1].lower()]+=1
for k,v in T.most_common(): print(k,v,"fichiers",X[k].most_common(14))
