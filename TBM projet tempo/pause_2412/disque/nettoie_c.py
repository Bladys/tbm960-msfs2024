# nettoie_c.py [--ecrit] : temporaire de C:, seulement des familles identifiees, et rien qui ait servi depuis le dernier demarrage du PC
import os,re,sys,stat,time,collections,threading
from concurrent.futures import ThreadPoolExecutor
ICI=os.path.dirname(os.path.abspath(__file__)); ECRIT="--ecrit" in sys.argv; A=os.environ["LOCALAPPDATA"]; T="\\\\?\\"+os.path.join(A,"Temp"); B=time.mktime((2026,12,26,9,37,0,0,0,-1))
GUID=r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}"
GARDE={"blender_a57736","quit.blend","efbsb","claude"}
def famille(e):
    n=e.name; d=e.is_dir(follow_symlinks=False)
    if n in GARDE: return None
    if re.fullmatch(r"kumo(port)?-.+",n) and re.search(r"\d{3,}",n): return "restes de tests kumo"
    if d and n=="EA SPORTS FC 27": return "tampon EA SPORTS FC 27"
    if d and re.fullmatch(r"blender_a\d+",n): return "tampons Blender"
    if not d and re.fullmatch(GUID+r"\.tmp(\.\w+)?",n): return "fichiers .tmp des applications"
    if not d and re.search(r"\.(tmp|log|pyc)$",n,re.I): return "petits .tmp, .log, .pyc"
def recent(a): return a.st_mtime>=B or a.st_ctime>=B
def liens(a): return bool(a.st_file_attributes&0x400)
def lit(p):
    """fichiers, dossiers (du plus profond au moins profond), octets ; None si un lien ou un fichier recent s'y trouve"""
    F=[];D=[p];s=0;pile=[p]
    while pile:
        for e in os.scandir(pile.pop()):
            a=e.stat(follow_symlinks=False)
            if liens(a): return "lien"
            if a.st_mtime>=B: return "recent"
            if e.is_dir(follow_symlinks=False): D.append(e.path); pile.append(e.path)
            else: F.append(e.path); s+=a.st_size
    return F,D[::-1],s
C=collections.defaultdict(lambda:[0,0,0]); S=collections.Counter(); V=threading.Lock(); t0=time.time(); R=[]
def ote(f,p):
    try: f(p)
    except PermissionError: os.chmod(p,stat.S_IWRITE); f(p)
def va(x):
    e,k=x
    try:
        a=e.stat(follow_symlinks=False)
        if liens(a): r="lien"
        elif e.is_dir(follow_symlinks=False): r=lit(e.path)
        else: r="recent" if recent(a) else ([e.path],[],a.st_size)
        if not isinstance(r,str) and k=="tampons Blender" and any(not f.lower().endswith(".exr") for f in r[0]): r="autre contenu"
        if isinstance(r,str):
            with V: S[k+" : "+r]+=1
            return
        if ECRIT:
            for f in r[0]: ote(os.unlink,f)
            for d in r[1]: ote(os.rmdir,d)
        with V: c=C[k]; c[0]+=1; c[1]+=len(r[0]); c[2]+=r[2]
    except OSError as z:
        with V: S[k+" : refus"]+=1; R.append(str(z)[:200])
L=[(e,k) for e in os.scandir(T) for k in[famille(e)] if k]
L+=[(e,"rapports de plantage (.dmp)") for e in os.scandir("\\\\?\\"+os.path.join(A,"CrashDumps")) if e.name.lower().endswith(".dmp")]
for d,_,_ in os.walk(os.path.join(T,"DiagOutputDir")): L+=[(e,"traces de diagnostic (.etl)") for e in os.scandir(d) if e.name.lower().endswith(".etl")]
print(len(L),"elements a examiner",flush=True); fini=threading.Event()
def suivi():
    while not fini.wait(20): print(time.strftime("%H:%M:%S"),sum(c[0] for c in C.values()),"elements,",sum(c[1] for c in C.values()),"fichiers,",round(sum(c[2] for c in C.values())/1e9,2),"Go",flush=True)
threading.Thread(target=suivi,daemon=True).start()
with ThreadPoolExecutor(10) as p: list(p.map(va,L))
fini.set(); O=[("EFFACE" if ECRIT else "A EFFACER (rien n'est touche)")+time.strftime(" %d/%m %H:%M:%S")]
O+=[f"{c[2]/1e6:8.0f} Mo {c[0]:6d} elements {c[1]:8d} fichiers  {k}" for k,c in sorted(C.items(),key=lambda z:-z[1][2])]
O+=[f"laisse : {k} = {v}" for k,v in S.items()]+R[:20]; import shutil
O+=[f"FIN en {time.time()-t0:.0f} s ; total {sum(c[2] for c in C.values())/1e9:.2f} Go ; libre C: {shutil.disk_usage('C:'+chr(92)).free/1e9:.1f} Go"]
print("\n".join(O)); open(os.path.join(ICI,"nettoie_c.txt"),"a",encoding="utf8").write("\n".join(O)+"\n")
