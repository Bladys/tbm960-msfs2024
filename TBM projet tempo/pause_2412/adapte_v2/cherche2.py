# deuxieme passage, plus large et sans tenir compte des majuscules, en 6 processus. Lecture seule. Ecrit cherche2.json : {fichier: [motifs]}
import os,re,json,time,collections,uuid,sys
from concurrent.futures import ProcessPoolExecutor
B="H:/TBM 960 V2/TBM 960"; H=os.path.dirname(os.path.abspath(__file__))
SAUTE={".png",".jpg",".jpeg",".webp",".gif",".wav",".mp3",".mp4",".ktx2",".bin",".npy",".npz",".blend",".pdf",".ttf",".woff2",".glb",".tri",".im",".drap",".pgm",".zip",".dds"}
M=[rb"tbm(?: |\\ |%20)980",rb"422729026642",rb"h--tbm-980",rb"cache_et_journaux",rb"rays-aircraft-tbm960-(?:nez|cockpit)",rb"rays_tbm960_(?:nez|cockpit)",rb"tbm960c(?![a-z0-9_])",rb"tbm 960 cockpit",rb"tbm960_cockpit_compilation",rb"6d1f7c1e-2c0b-4d0e",rb"a8f67d28efc5|8a4345dc8b7c3e2e"]
G=json.load(open(H+"/guid.json")); R=re.compile(b"(?i)"+b"|".join(b"("+m+b")" for m in M)); RG=re.compile(b"(?i)"+b"|".join(g.strip("{}").encode() for g in G))
def va(x):
    b=open("\\\\?\\"+(B+"/"+x).replace("/","\\"),"rb").read(); s={M[m.lastindex-1].decode() for m in R.finditer(b)}
    if RG.search(b): s.add("guid")
    if b[:2]==b"\xff\xfe": s.add("UTF16") if re.search("(?i)tbm 980|422729026642|rays-aircraft-tbm960",b.decode("utf-16","replace")) else 0
    return x,sorted(s)
if __name__=="__main__":
    t0=time.time(); F=[]; pile=[B]
    while pile:
        for e in os.scandir(pile.pop()):
            if e.is_dir(follow_symlinks=False): pile.append(e.path)
            elif os.path.splitext(e.name)[1].lower() not in SAUTE and not e.name.endswith(".neuf"): F.append(e.path[len(B)+1:].replace("\\","/"))
    F.sort()
    with ProcessPoolExecutor(7) as p: L={a:s for a,s in p.map(va,F,chunksize=60) if s}
    json.dump(L,open(H+"/"+(sys.argv[1] if len(sys.argv)>1 else "cherche2.json"),"w")); c=collections.Counter(k for s in L.values() for k in s)
    print(len(F),"fichiers lus,",len(L),"concernes,",int(time.time()-t0),"s"); print(c.most_common())
