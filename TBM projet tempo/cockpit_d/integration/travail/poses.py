"""Chaque ligne de ESSAI_COPIE_4.md : les pieces nommees sont-elles dans le cadre d'une des cameras de la ligne ?"""
import sys,re,numpy as np
sys.path.insert(0,"cockpit_d/jeu"); import vise_cockpit as V
dec=np.array([0,0,-1.10]); f="cockpit_d/integration/ESSAI_COPIE_4.md"
def place(cam,n):
    C,d,fov,_=V.camera(cam); X=np.vstack(V.points(V.nom[n]))+dec; r=np.cross(d,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,d); F=409.5/np.tan(np.radians(fov)/2); q=(X.min(0)+X.max(0))/2-C; z=q@d
    return None if z<=0 else (728+F*(q@r)/z,409.5-F*(q@u)/z,z)
P="0.09 0.56 -4.32 0.002 0.518 -3.997 18"
t=open(f,encoding="utf-8").read(); print("@@",t.count("@@")); t=t.replace("pose @@","pose "+P); open(f,"w",encoding="utf-8",newline="\n").write(t)
for l in t.split("\n"):
    m=re.match(r"\| (\d+)",l)
    if not m: continue
    N=[n for n in re.findall(r"`([A-Z]{3}_\d{3}[A-Z0-9_]*)`",l) if True]; cams=re.findall(r"`((?:vue [A-Z_]+)|(?:pose [-\d. ]+))`",l)
    for n in N:
        if n not in V.nom: print(m.group(1),n,"ABSENT DU MODELE"); continue
        R=[]
        for c in cams:
            a=c.split() if c.startswith("vue") else [c]
            try: p=place(a,n)
            except Exception as e: R.append((c[:26],"erreur %s"%e)); continue
            R.append((c[:26],p and tuple(int(v) if i<2 else round(float(v),2) for i,v in enumerate(p)),bool(p and 0<p[0]<1456 and 0<p[1]<819)))
        ok=any(r[-1] is True for r in R)
        if not ok or n=="CEN_006_IMMAT": print(m.group(1),n,"ok" if ok else "HORS CADRE",R)
    for c in cams:
        if c.startswith("vue") and 'Title = "%s"'%c[4:] not in open(V.B+"common/config/cameras.cfg",encoding="utf-8").read(): print(m.group(1),c,"VUE INCONNUE")
