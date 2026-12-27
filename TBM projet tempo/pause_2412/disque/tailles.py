# taille des dossiers, sans suivre les raccourcis ; fichiers a plusieurs liens comptes a part
import os,sys,time,collections
from concurrent.futures import ThreadPoolExecutor
R=sys.argv[1]; PROF=int(sys.argv[2]); LIM=float(sys.argv[3]); t0=time.time(); S=collections.Counter(); N=collections.Counter(); X=collections.Counter(); inc=[]
def lien(e):
    try: return e.is_symlink() or bool(e.stat(follow_symlinks=False).st_file_attributes & 0x400)
    except OSError: return True
def va(d):
    pile=[d]
    while pile:
        x=pile.pop()
        if time.time()-t0>LIM: inc.append(x); return
        c=os.path.relpath(x,R).split(os.sep)
        try: L=list(os.scandir(x))
        except OSError: continue
        for e in L:
            if e.is_dir(follow_symlinks=False):
                if not lien(e): pile.append(e.path)
                continue
            try: s=e.stat(follow_symlinks=False).st_size
            except OSError: continue
            for k in range(1,min(PROF,len(c))+1): S[os.sep.join(c[:k])]+=s; N[os.sep.join(c[:k])]+=1
L=[]
for e in os.scandir(R):
    if e.is_dir(follow_symlinks=False) and not lien(e):
        for f in os.scandir(e.path):
            if f.is_dir(follow_symlinks=False) and not lien(f): L.append(f.path)
with ThreadPoolExecutor(8) as p: list(p.map(va,L))
for k,v in S.most_common(int(sys.argv[4])): print(f"{v/1e9:7.2f} Go {N[k]:7d} f. {k}")
print("incomplet:",len(inc),inc[:6],round(time.time()-t0),"s")
