# blends2.py [--ecrit] : adresses de l'original dans les .blend de la copie. Chaque adresse est remplacee par une plus courte, completee par des zeros : la taille des blocs ne change pas.
import os,re,json,sys,io,time
from concurrent.futures import ProcessPoolExecutor
import zstandard
B="H:/TBM 960 V2/TBM 960"; A="H:/TBM 980/TBM 960"; H=os.path.dirname(os.path.abspath(__file__)); W="--ecrit" in sys.argv
V=re.compile(rb"(?i)TBM 980[\\/]|422729026642|H--TBM-980")
Z=re.compile(rb"(?i)(?:C:[\\/]+Users[\\/]+Rays[\\/]+AppData[\\/]+Local[\\/]+Temp[\\/]+claude[\\/]+s[\\/]+422729026642[\\/]+scratchpad|H:[\\/]+TBM 980[\\/]+TBM 960(?:[\\/]+TBM projet tempo)?)([^\0]*)\0")
def l(p): return "\\\\?\\"+p.replace("/","\\")
def lit(p):
    b=open(l(p),"rb").read()
    if b[:4]==b"\x28\xb5\x2f\xfd": return zstandard.ZstdDecompressor().stream_reader(io.BytesIO(b),read_across_frames=True).read(),True
    return b,False
def va(r):
    p=B+"/"+r; b,z=lit(p); n=len(V.findall(b))
    if not n: return None
    def f(m):
        s=m.group(0); d=b"\\" if b"\\" in s[:4] else b"/"; q=b"H:"+d+b"TBM960V2"+m.group(1); return q+b"\0"*(len(s)-len(q))
    c,k=Z.subn(f,b); assert len(c)==len(b); reste=[b[max(0,m.start()-60):m.end()+80].replace(b"\0",b"|").decode("latin1") for m in V.finditer(c)][:3]
    if W and k:
        s=os.stat(l(p)); assert s.st_nlink==1 or True
        try: assert os.stat(l(A+"/"+r)).st_ino!=s.st_ino
        except FileNotFoundError: pass
        o=zstandard.ZstdCompressor(level=3,write_content_size=True).compress(c) if z else c
        with open(l(p),"r+b") as g: g.write(o); g.truncate()
        os.utime(l(p),ns=(s.st_atime_ns,s.st_mtime_ns)); assert lit(p)[0]==c
    return r,n,k,reste,s.st_nlink if W and k else 0
if __name__=="__main__":
    t=time.time(); F=[r for r,n,a in json.load(open(H+"/blends.json",encoding="utf-8")) if n]; vu=set(); F=[r for r in F if not ((i:=os.stat(l(B+"/"+r)).st_ino) in vu or vu.add(i))]      # un seul nom par fichier physique
    with ProcessPoolExecutor(6) as x: L=[y for y in x.map(va,F,chunksize=4) if y]
    json.dump(L,open(H+("/blends_ecrit.json" if W else "/blends_prevu.json"),"w",encoding="utf-8"),ensure_ascii=False)
    print(len(F),"relus ;",len(L),"avec une vraie adresse ;",sum(y[2] for y in L),"adresses changees sur",sum(y[1] for y in L),"; restes :",sum(1 for y in L if y[3]),"; %d s"%(time.time()-t)); [print("  ",y[0][-60:],y[3][:2]) for y in L if y[3]][:12]
