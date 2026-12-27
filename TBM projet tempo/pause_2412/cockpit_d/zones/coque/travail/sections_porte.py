from coupe import charge, segments
import numpy as np
E=charge()
def poly(n,a,tol=1e-3):
    v,t=E[n]; S=segments(v,t,2,a)
    if not len(S): return []
    S=S[:,:,:2]; P=[]; S=[s for s in S if np.linalg.norm(s[0]-s[1])>1e-6]
    L=[]
    while S:
        c=[S[0][0],S[0][1]]; S=S[1:]; ch=True
        while ch:
            ch=False
            for i,s in enumerate(S):
                for q,r in ((0,1),(1,0)):
                    if np.linalg.norm(s[q]-c[-1])<tol: c.append(s[r]); S.pop(i); ch=True; break
                    if np.linalg.norm(s[q]-c[0])<tol: c.insert(0,s[r]); S.pop(i); ch=True; break
                if ch: break
        L.append(np.array(c))
    return L
if __name__=="__main__":
    for a in (-117.3,-118.5,-120,-122,-124,-126,-128,-130,-132,-134,-136,-138,-140):
        for n in ("PP_ACCOUDOIR",):
            for c in poly(n,a): print(a,n," ".join("%.2f,%.2f"%tuple(p) for p in c))
    print()
    for a in (-116.5,-118,-121,-124.5,-126,-128,-130,-132,-134,-136,-138,-140,-142,-144):
        for n in ("PP_GARNITURE_BAS",):
            for c in poly(n,a): 
                if len(c)>6: print(a,n," ".join("%.1f,%.1f"%tuple(p) for p in c[::max(1,len(c)//34)]))
