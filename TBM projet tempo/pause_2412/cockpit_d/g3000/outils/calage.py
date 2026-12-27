# recale les textes fixes de 10_bande.js : compare la boite d'encre du vrai ecran et la notre, corrige x, y, taille, etirement
import json, re, sys, numpy as np
from PIL import Image
B='H:/TBM 980/TBM 960/TBM projet tempo/'; F=B+'cockpit_d/g3000/greffons/src/10_bande.js'
exec(open(B+'cockpit_d/g3000/outils/ecarts.py',encoding='utf-8').read().split('n=0; T=[]')[0])
src=open(F,encoding='utf-8').read()
rx=re.compile(r'\[("[^"]*"(?: \+ z)*(?: \+ "[^"]*")?|z), (\d+(?:\.\d+)?), (\d+(?:\.\d+)?), (\d+(?:\.\d+)?), (\d+(?:\.\d+)?)\]')
E=[(m.start(),m.end(),m.group(1),*(float(m.group(i)) for i in range(2,6))) for m in rx.finditer(src)]
def nom(s): return s.replace('"','').replace(' + z','0').replace('\\u00b0','°').replace('\\u2212','−').replace('z','0')
Z=json.load(open(B+'cockpit_d/g3000/outils/etiquettes_zones.json',encoding='utf-8')); R=[]
for t,z,m in Z:
    C=[e for e in E if nom(e[2])==t and abs(e[3]-z[0])<14 and z[1]-4<=e[4]<=z[3]+4]
    if not C: continue
    e=C[0]; a=boite(A,z,m); b=boite(N,z,m); T,K,X,Y=e[5],e[6],e[3],e[4]
    ra,rb=a[3]-a[1],b[3]-b[1]; f=ra/rb
    if t in ('TRQ','FUEL QTY','OXY PSI','T/O') or not 0.88<f<1.0: f=0.927 if T<20 else 0.935
    t2=T*f; w=(a[2]-a[0])/(b[2]-b[0]); k2=K*w*T/t2; x2=a[0]-(b[0]-X)*w; y2=Y+(a[1]-b[1])-(0.729*(T-t2)) if t in ('TRQ','FUEL QTY','OXY PSI','T/O') else a[3]-(b[3]-Y)
    R.append((e[0],e[1],'[%s, %.1f, %.1f, %.1f, %.3f]'%(e[2],x2,y2,t2,k2),t))
for s,f,n,t in sorted(R,reverse=True): src=src[:s]+n+src[f:]
print(len(R),'textes recales sur',len(E)); print(sorted((r[3],r[2]) for r in R)[:80])
open(F,'w',encoding='utf-8',newline='\n').write(src)
