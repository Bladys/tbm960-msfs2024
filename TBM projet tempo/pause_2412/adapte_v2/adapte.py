# adapte.py [--ecrit] : dans la COPIE seulement, remplace l'adresse de l'original et le nom de l'avion d'essai, octet par octet (encodage garde, dates gardees : l'identifiant des animations en depend).
# Refuse d'ecrire dans un fichier dont le n° physique est aussi celui d'un fichier de l'original.
import os,re,json,sys,time,collections,shutil
from concurrent.futures import ThreadPoolExecutor
B="H:/TBM 960 V2/TBM 960"; A="H:/TBM 980/TBM 960"; H=os.path.dirname(os.path.abspath(__file__)); ECRIT="--ecrit" in sys.argv; T="TBM projet tempo/"; t0=time.time()
NOTE=re.compile(r"\.(md|log|jsonl)$",re.I); GD={a.encode():b.encode() for a,b in json.load(open(H+"/guid.json")).items()}; RG=re.compile(b"(?i)"+b"|".join(GD))
def guid(m):
    n=GD[m.group().lower()]; return n.upper() if m.group()==m.group().upper() else n
# jamais touches : paquets compiles et versions gardees, manuel, bibliotheques, traces, journaux des equipes et memoire (temoins)
INTACT=re.compile(r"^(TBM projet tempo/(stable_[^/]+|copie_securite_blender|refs/|venv/Lib|cockpit_d/integration/final/essai/paquet/Packages|paquet/Packages|pause_2412/copie_v2/laisse\.json)|HORS_DU_DOSSIER/equipes_en_pause/wf_|A_LIRE_COPIE\.md)")
VU=re.compile(rb"(?i)[^\r\n]{0,60}(?:TBM(?: |\\ |%20)980[ ]*[\\/\"'`]|422729026642|H--TBM-980)[^\r\n]{0,60}")
def chemins(b):
    n=0
    def r(m,k):
        s=m.group(1); return k(s)
    # 1. acces court (dossier de travail de Claude) -> H:/TBM960V2
    b,k=re.subn(rb"(?i)([A-Z]):([\\/]+)Users[\\/]+Rays[\\/]+AppData[\\/]+Local[\\/]+Temp[\\/]+claude[\\/]+s[\\/]+422729026642[\\/]+scratchpad",lambda m:b"H:"+m.group(2)+b"TBM960V2",b); n+=k
    b,k=re.subn(rb"(?i)/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad",b"/h/TBM960V2",b); n+=k
    b,k=re.subn(rb"(?i)%5BC-c%5D:|file:///C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad",lambda m:b"file:///H:/TBM960V2" if m.group().startswith(b"file") else m.group(),b); n+=k
    # 2. adresse du projet
    for a,c in ((rb"TBM 980([\\/]+)TBM 960",rb"TBM 960 V2\1TBM 960"),(rb"TBM\\ 980([\\/]+)TBM\\ 960",rb"TBM\\ 960\\ V2\1TBM\\ 960"),(rb"TBM%20980([\\/]+)TBM%20960",rb"TBM%20960%20V2\1TBM%20960"),(rb"cache_et_journaux([\\/]+)compilation(?!_v2)",rb"cache_et_journaux\1compilation_v2")):
        b,k=re.subn(a,c,b); n+=k
    b,k=re.subn(rb"H--TBM-980-TBM-960",b"H--TBM-960-V2-TBM-960",b); n+=k          # dossier de Claude de l'original : jamais ecrit par la copie
    return b,n
def noms(b):
    n=0
    for a,c in ((rb"rays-aircraft-tbm960-nez",b"rays-aircraft-tbm960-v2nez"),(rb"RAYS-AIRCRAFT-TBM960-NEZ",b"RAYS-AIRCRAFT-TBM960-V2NEZ"),(rb"Rays_TBM960_Nez",b"Rays_TBM960_V2Nez"),(rb"RAYS_TBM960_NEZ",b"RAYS_TBM960_V2NEZ"),(rb"rays_tbm960_nez",b"rays_tbm960_v2nez"),(rb"RAYS-AIRCRAFT-TBM960-COCKPIT",b"RAYS-AIRCRAFT-TBM960-V2"),(rb"tbm960c/",b"tbm960v/"),(rb"rays-aircraft-tbm960-cockpit",b"rays-aircraft-tbm960-v2"),(rb"Rays_TBM960_Cockpit",b"Rays_TBM960_V2"),(rb"RAYS_TBM960_COCKPIT",b"RAYS_TBM960_V2"),(rb"rays_tbm960_cockpit",b"rays_tbm960_v2"),(rb"TBM960C(?![A-Za-z0-9_])",b"TBM960V"),(rb"TBM 960 Cockpit \(essai\)",b"TBM 960 V2 (ChatGPT)"),(rb"tbm960_cockpit_compilation",b"tbm960_v2_compilation"),(rb"Rays TBM 960 Cockpit Sons 930",b"Rays TBM 960 V2 Sons 930"),(rb'"TBM 960 Cockpit"',b'"TBM 960 V2"'),("Essai du poste détaillé, sons du 930".encode(),"Version de travail ChatGPT, sons du 930".encode()),(rb"6d1f7c1e-2c0b-4d0e-8f63-960c0c960c0c",b"6d1f7c1e-2c0b-4d0e-8f63-960c0c960c02")):
        b,k=re.subn(a,c,b); n+=k
    b,k=RG.subn(guid,b); n+=k
    # les versions gardees (stable_070, stable_copie7) et les paquets deja compiles gardent leur nom
    b,k=re.subn(rb"(stable_[A-Za-z0-9]+[\\/]+rays-aircraft-tbm960-)(v2nez|v2)(?![a-z0-9])",lambda m:m.group(1)+(b"nez" if m.group(2)==b"v2nez" else b"cockpit"),b)
    return b,n
def l(p): return "\\\\?\\"+p.replace("/","\\")
def va(r):
    if INTACT.search(r): return r,"intact",0,0,None
    b=open(l(B+"/"+r),"rb").read(); u=None
    if b[:2]==b"\xff\xfe": u=b; b=b.decode("utf-16").encode("utf-8")
    if b"\0" in b[:8000]: return r,"binaire",0,0,None
    c,n=chemins(b); m=0
    if not NOTE.search(r): c,m=noms(c)
    if c==b: return r,"rien",0,0,VU.findall(c)[:3]
    q=B+"/"+r; s=os.stat(l(q)); reste=VU.findall(c)[:3]
    if ECRIT:
        try: o=os.stat(l(A+"/"+r)).st_ino
        except OSError: o=None
        if o==s.st_ino: return r,"REFUSE : meme fichier que l'original",n,m,reste
        if u: c=b"\xff\xfe"+c.decode("utf-8").encode("utf-16-le")
        if s.st_nlink>1:                                               # lien entre fichiers de la copie : ecrit sur place, les autres noms suivent
            with open(l(q),"r+b") as f: f.write(c); f.truncate()
            os.utime(l(q),ns=(s.st_atime_ns,s.st_mtime_ns))
        else:
            with open(l(q+".neuf"),"wb") as f: f.write(c)
            shutil.copystat(l(q),l(q+".neuf")); os.replace(l(q+".neuf"),l(q))
    return r,"change",n,m,reste
if __name__=="__main__":
    F=sorted(json.load(open(H+"/cherche2.json")))
    with ThreadPoolExecutor(1 if ECRIT else 8) as x: R=list(x.map(va,F))
    json.dump([[a,b,c,d,[z.decode("utf8","replace") for z in (e or [])]] for a,b,c,d,e in R],open(H+("/ecrit.json" if ECRIT else "/prevu.json"),"w",encoding="utf-8"),ensure_ascii=False)
    C=collections.Counter(b for _,b,*_ in R); print("ECRIT" if ECRIT else "ESSAI",dict(C),"adresses",sum(x[2] for x in R),"noms",sum(x[3] for x in R),"%d s"%(time.time()-t0))
    print("binaires :",[x[0] for x in R if x[1]=="binaire"][:40]); Z=[x for x in R if x[4]]; print("restes a regarder :",len(Z),"fichiers"); [print("  ",x[0][-70:],[z.decode("utf8","replace")[:130] for z in x[4][:1]]) for x in Z[:40]]
