import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import pieces_train_trappes as T, mathutils.geometry as g
o=T.delaunay_2d_cdt
def f(v,e,c,t,eps):
    r=o(v,e,c,t,eps); vide=[(i,tuple(round(x,4) for x in r[0][i])) for i,q in enumerate(r[3]) if not q]
    print("DBG n",len(v),"aretes",len(e),"sorties",len(r[0]),"vides",vide); 
    for i,p in vide:
        d=sorted((((v[k][0]-p[0])**2+(v[k][1]-p[1])**2)**.5,k,tuple(round(x,4) for x in v[k])) for k in range(len(v)))[:4]; print("DBG   voisins",d)
        for a,b in e:
            A,B=v[a],v[b]; import math
            L=math.dist(A,B); s=((p[0]-A[0])*(B[0]-A[0])+(p[1]-A[1])*(B[1]-A[1]))/L/L; q=(A[0]+s*(B[0]-A[0]),A[1]+s*(B[1]-A[1]))
            if -.01<s<1.01 and math.dist(q,p)<.002: print("DBG   sur arete",a,b,[round(x,4) for x in A],[round(x,4) for x in B])
    return r
T.delaunay_2d_cdt=f
try: T.porte(1)
except Exception as ex: print("DBG",repr(ex))
