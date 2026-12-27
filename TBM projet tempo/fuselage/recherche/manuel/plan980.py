import warnings; warnings.filterwarnings('ignore')
from porte980 import rdp, chains
import numpy as np
# vue de dessus fig 4.3.1 (page 325): x page = lateral, y page = longitudinal
C=chains(325,(135,170,240,420),0.25)
allp=np.array([p for w,f,s in C for p in s if 150<p[0]<230 and 170<p[1]<420])
top=allp[:,1].min(); bot=allp[:,1].max(); print('pointe y',top,'fin y',bot,'long pt',bot-top)
k=10.736/(bot-top); print('m/pt',k)
xc=None
for w,f,s in sorted(C,key=lambda a:min(p[1] for p in a[2])):
    xs=[p[0] for p in s]; ys=[p[1] for p in s]
    if f: continue
    if max(xs)<150 or min(xs)>228: continue
    q=rdp(s,.25)
    print(round(w,2),'y(m de pointe)',round((min(ys)-top)*k,3),round((max(ys)-top)*k,3),'x',round(min(xs),2),round(max(xs),2),len(q),' '.join(f'{(b-top)*k:.2f}:{a:.1f}' for a,b in q[:14]))
