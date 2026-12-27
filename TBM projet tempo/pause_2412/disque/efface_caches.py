# efface_caches.py compilation|vs|edge|c [--ecrit] : seulement les dossiers de cette liste, controles un par un
import os,sys,shutil,hashlib,time,stat
ICI=os.path.dirname(os.path.abspath(__file__)); ECRIT="--ecrit" in sys.argv; T=os.path.join(os.environ["LOCALAPPDATA"],"Temp"); K=r"D:\cache_et_journaux"
G=os.path.normpath(os.path.join(ICI,"..","..","cockpit_d","g3000","essai")); JOURNAL=os.path.join(ICI,"efface_caches.txt")
def dis(*a):
    l=time.strftime("%d/%m %H:%M:%S ")+" ".join(map(str,a)); print(l)
    if ECRIT:
        with open(JOURNAL,"a",encoding="utf8") as f: f.write(l+"\n")
def lit(d):
    s=n=0; L=[]; pile=[d]
    while pile:
        for e in os.scandir(pile.pop()):
            a=e.stat(follow_symlinks=False)
            if e.is_symlink() or a.st_file_attributes&0x400: raise SystemExit("ARRET : raccourci "+e.path)
            if e.is_dir(follow_symlinks=False): pile.append(e.path)
            else: s+=a.st_size; n+=1; L.append((os.path.relpath(e.path,d),a.st_size))
    return s,n,hashlib.md5(repr(sorted(L)).encode()).hexdigest()[:8]
def droit(f,p,x): os.chmod(p,stat.S_IWRITE); f(p)
quoi=sys.argv[1]; L=[]
if quoi=="compilation": L=[os.path.join(K,"compilation",x) for x in("rays_essai_matieres_compilation","tbm960_cockpit_compilation","tbm960_compilation")]
elif quoi=="vs": V=os.path.join(K,"temp_visual_studio"); L=[os.path.join(V,x) for x in sorted(os.listdir(V))]
elif quoi=="edge": L=[os.path.join(G,"profil_edge"+x) for x in["","_1","_2","_3","_4","_5","_6","_7"]]
elif quoi=="c": L=[os.path.join(T,x) for x in"3aruhvzb.44b echimny0.m43 hmar5vt1.bgy hbpjbe5s.0ul 1d4u5gky.drb hy1ywbne.lpx 143hzsph.x5x feiy04sq.0r2 jon5eomi.ui3".split()]
else: raise SystemExit("?")
modele=None; tot=nb=0; P=[]
for d in L:
    if not os.path.isdir(d): dis("absent",d); continue
    s,n,h=lit(d)
    if quoi in("vs","c") and n:
        if not os.path.isfile(os.path.join(d,"InstallCleanup.exe")) or n!=1040: raise SystemExit("ARRET : contenu inattendu "+d)
        modele=modele or h
        if h!=modele: raise SystemExit("ARRET : contenu different "+d)
    P.append((d,s,n)); tot+=s; nb+=n
dis(quoi,":",len(P),"dossiers,",nb,"fichiers,",round(tot/1e9,2),"Go,","empreinte",modele,"" if ECRIT else "(lecture seule)")
if ECRIT:
    for d,s,n in P:
        try: shutil.rmtree(d,onerror=droit); dis("efface",round(s/1e9,2),"Go",n,"f.",d)
        except Exception as x: dis("REFUS",d,x)
    dis("FIN",quoi,"; libre "+", ".join(q+" "+str(round(shutil.disk_usage(q+chr(92)).free/1e9,1))+" Go" for q in("C:","D:","H:")))
