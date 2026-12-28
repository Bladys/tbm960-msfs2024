# lit l'interieur des .blend de la copie (decompresses en memoire) : adresses absolues vers l'original. Lecture seule. A lancer avec le Python de Blender (zstandard).
import os,re,json,time,sys,io,collections
from concurrent.futures import ProcessPoolExecutor
import zstandard
B="H:/TBM 960 V2/TBM 960"; H=os.path.dirname(os.path.abspath(__file__))
R=re.compile(rb"[A-Za-z]:[\\/][^\0]{0,60}?(?:TBM 980|422729026642)[^\0]{0,300}"); C=re.compile(rb"TBM 980|422729026642|H--TBM-980")
def va(p):
    try:
        b=open(p,"rb").read()
        if b[:4]==b"\x28\xb5\x2f\xfd": b=zstandard.ZstdDecompressor().stream_reader(io.BytesIO(b),read_across_frames=True).read()
        elif b[:2]==b"\x1f\x8b": import gzip; b=gzip.decompress(b)
        elif b[:7]!=b"BLENDER": return p,None,["entete "+repr(b[:8])]
        return p,len(C.findall(b)),sorted({m.group().decode("utf8","replace")[:200] for m in R.finditer(b)})[:40]
    except Exception as e: return p,None,[repr(e)[:200]]
if __name__=="__main__":
    t=time.time(); F=[]
    for d,s,f in os.walk(B): F+=[os.path.join(d,x).replace("\\","/") for x in f if x.lower().endswith(".blend")]
    with ProcessPoolExecutor(6) as x: L=list(x.map(va,F,chunksize=4))
    json.dump([[p[len(B)+1:],n,a] for p,n,a in L],open(H+"/blends.json","w"),ensure_ascii=False)
    K=[l for l in L if l[1]]; print(len(F),"fichiers .blend lus en %d s ;"%(time.time()-t),len(K),"contiennent l'adresse de l'original ; illisibles :",[l for l in L if l[1] is None][:5])
    c=collections.Counter(re.sub(r"[^/\\]*$","",a) for l in K for a in l[2]); print(c.most_common(25)); print([l[0] for l in K if "projet tempo" not in l[0]])
