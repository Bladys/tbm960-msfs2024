import sys
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src"); sys.dont_write_bytecode=True
from collections import Counter
import pieces_train_phare as P
from geo import *
def ouverts(p):
    v=[tuple(round(float(x),7) for x in q) for q in p.v]; c=Counter()
    for f in p.f:
        for i in range(len(f)): c[frozenset((v[f[i]],v[f[(i+1)%len(f)]]))]+=1
    return sum(1 for k,n in c.items() if n!=2)
for l,(C,w) in P.ALPHABET.items():
    a=extrusion(C[0],.034,.041,C[1:],"mastic_noir"); g=[[(x*100,y*100) for x,y in c] for c in C]; b=extrusion(g[0],3.4,4.1,g[1:],"mastic_noir"); print(l,"points",sum(map(len,C)),"triangles",len(a.f),"aretes ouvertes",ouverts(a),"| agrandi x100 :",len(b.f),ouverts(b))
for i,l in enumerate(P.WAT): print("WAT"[i],ouverts(extrusion(l[0],0,.03,(),"x")))
for n,p in (("platine",P.platine()),("optique",P.optique(0)),("support",P.support()),("corps",P.corps()),("fils",P.fils())): print(n,len(p.v),len(p.f),"aretes ouvertes ou multiples",ouverts(p))
