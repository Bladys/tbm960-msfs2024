import numpy as np
exec(open("kar_tri3.py",encoding="utf8").read().split('g=(G,')[0])
RS={"a":(3341,2629),"b":(3370,2615),"c":(3388.5,2614.5),"d":(3458,2627.5),"e":(3421,2665),"f":(3341,2687),"g":(3354,2689.5),"h":(3332,2664)}
GS=[(819.9,709.3),(833.1,713),(836.7,725.1),(847.3,715.8),(860.9,718.9),(874.4,727.1),(883.1,723.2)]
DS=[(1723.8,1461.5),(1780.2,1454.5),(1837.1,1451.8),(1894.7,1451.3)]
print("RIAT (700A left) screws on the tail piece versus p.42 (960 left) screws: miss distance and point")
for n,u in RS.items():
    best=[]
    for g in GS:
        X,e=tri([(R,u,False),(G,g,False)]); best.append((max(e),g,np.round(X,3).tolist()))
    best.sort(key=lambda t:t[0]); print(n,u); [print("     miss %.0f mm with %s at %s"%(m,g,X)) for m,g,X in best[:3]]
print("D-FBNV (940 right) versus p.42 (960 left)")
for u in DS:
    best=[]
    for g in GS:
        X,e=tri([(D,u,True),(G,g,False)]); best.append((max(e),g,np.round(X,3).tolist()))
    best.sort(key=lambda t:t[0]); print(u); [print("     miss %.0f mm with %s at %s"%(m,g,X)) for m,g,X in best[:3]]
print("where the outer boundary of the three photos falls: y sweep")
for y in (.70,.65,.60,.55,.50):
    print("  |y| %.2f  RIAT tip"%y, np.round(R.aty((3512,2638),-y),3), " D-FBNV tip",np.round(D.aty((1637,1463),y),3)," D-FBNV colour change",np.round(D.aty((1671,1463),y),3)," p.42 tip",np.round(G.aty((876.2,726.7),-y),3)," p.42 last screw",np.round(G.aty((883.1,723.2),-y),3))
