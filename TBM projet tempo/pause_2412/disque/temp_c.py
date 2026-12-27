import os,time
from concurrent.futures import ThreadPoolExecutor
T=os.path.join(os.environ["LOCALAPPDATA"],"Temp"); t0=time.time()
def va(e):
    s=n=0; inc=""
    pile=[e.path]
    if e.is_file(follow_symlinks=False): return e.stat().st_size,1,e.name,"",e.stat().st_mtime
    while pile:
        if time.time()-t0>45: inc="incomplet"; break
        try: L=list(os.scandir(pile.pop()))
        except OSError: continue
        for f in L:
            try: a=f.stat(follow_symlinks=False)
            except OSError: continue
            if f.is_symlink() or a.st_file_attributes&0x400: continue
            if f.is_dir(follow_symlinks=False): pile.append(f.path)
            else: s+=a.st_size;n+=1
    return s,n,e.name,inc,e.stat(follow_symlinks=False).st_mtime
with ThreadPoolExecutor(8) as p: L=sorted(p.map(va,[e for e in os.scandir(T) if not e.is_symlink()]),reverse=True)
print(len(L),"elements",round(sum(x[0] for x in L)/1e9,2),"Go")
for s,n,k,i,m in L[:28]: print(f"{s/1e6:8.0f} Mo {n:6d} f. {time.strftime('%d/%m',time.localtime(m))} {k[:70]} {i}")
print([k for s,n,k,i,m in L if any(w in k.lower() for w in("tbm","rays","blend","fspack","edge_","radar"))][:30])
