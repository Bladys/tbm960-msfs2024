# renomme.py [--ecrit] : dans la COPIE, dossiers et fichiers qui portent l'ancien nom de l'avion. Jamais dans les versions gardees ni les paquets compiles.
import os,re,sys,collections
B="H:/TBM 960 V2/TBM 960"; W="--ecrit" in sys.argv
N=[("rays-aircraft-tbm960-nez","rays-aircraft-tbm960-v2nez"),("rays-aircraft-tbm960-cockpit","rays-aircraft-tbm960-v2"),("Rays_TBM960_Nez","Rays_TBM960_V2Nez"),("Rays_TBM960_Cockpit","Rays_TBM960_V2")]
def l(p): return "\\\\?\\"+p.replace("/","\\")
def nom(f):
    for a,b in N: f=f.replace(a,b)
    return "TBM960V" if f=="TBM960C" else f
C=[]
for q,D,F in os.walk(B,topdown=True):
    q=q.replace("\\","/"); r=q[len(B)+1:]
    D[:]=[d for d in D if not d.startswith("stable_") and not d.startswith("wf_") and not (d=="Packages" and q.endswith("/paquet")) and not (r=="TBM projet tempo" and d in("venv","copie_securite_blender"))]
    C+=[(q,x) for x in D+F if nom(x)!=x]
print(len(C),"noms a changer",collections.Counter(x for _,x in C).most_common(12))
for q,x in sorted(C,key=lambda k:-k[0].count("/")):                     # le plus profond d'abord
    d=q+"/"+nom(x); assert not os.path.exists(l(d)),d
    if W: os.rename(l(q+"/"+x),l(d))
if W: print("fait")
