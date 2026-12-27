import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.path[:0]=[A[0],A[1]]; sys.dont_write_bytecode=True
import numpy as np, pieces_aile_saumon as Z
C=Z.contour_winglet(); S=Z.S
for face,sg,k in (("ext",1,1),("int",-1,0)):
    L=[(q,v,abs(v)-float(np.ravel(S._long(np.array([q]))[k])[0])) for q,v in C if v*sg>9.5 and q>245 and q<252]
    print("RES",face,[(round(a,3),round(b,3),round(c,4)) for a,b,c in L])
q=np.arange(247.5,249.3,.1); a,b=S._long(q); print("RES long dessus",[(round(x,1),round(float(y),3)) for x,y in zip(q,a)]); P=Z.pt(q,b); print("RES bdf ext a",[(round(float(p[1]),2),round(float(p[2]),3)) for p in P]); P=Z.pt(q,-a); print("RES bdf int a",[(round(float(p[1]),2),round(float(p[2]),3)) for p in P])
