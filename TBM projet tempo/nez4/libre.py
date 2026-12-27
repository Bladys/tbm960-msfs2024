# cherche la place libre d'un boitier de 5,9 x 3,3 x 3,2 in contre la face avant de la cloison pare-feu (s 67,2 a 70,7)
import bpy, sys, numpy as np
f=sys.argv[sys.argv.index("--")+1]; bpy.ops.wm.open_mainfile(filepath=f); N=[]
S0,S1=66.6,70.55; g=.25; X=np.arange(-26,26,g); Y=np.arange(-24,17,g); O=np.zeros((len(Y),len(X)),bool); qui={}
for o in bpy.data.objects:
    if o.type!="MESH" or not o.data.polygons: continue
    m=o.data; v=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",v); v=v.reshape(-1,3); M=np.array(o.matrix_world); v=v@M[:3,:3].T+M[:3,3]; v=v/.0254; x,y,a=v[:,0],v[:,2],-v[:,1]; s=-3.85-a
    if s.max()<S0 or s.min()>S1 or o.name.startswith(("CLOISON_PAREFEU","PORTE","VIS_PORTE","CAPOT","VIS_CAPOT","VIROLE","AMORCE")): continue
    m.calc_loop_triangles(); T=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",T); T=T.reshape(-1,3); P=np.stack([x,y,s],1)[T]
    k=(P[:,:,2].max(1)>S0)&(P[:,:,2].min(1)<S1); P=P[k]
    for A in P:
        n=int(max(1,np.ceil(max(np.linalg.norm(A[1]-A[0]),np.linalg.norm(A[2]-A[0]))/(g*.8)))); n=min(n,60)
        i,j=np.meshgrid(np.arange(n+1),np.arange(n+1)); w=(i+j)<=n; u=(i[w]/n)[:,None]; t=(j[w]/n)[:,None]; q=A[0]+u*(A[1]-A[0])+t*(A[2]-A[0]); q=q[(q[:,2]>S0)&(q[:,2]<S1)]
        ix=np.round((q[:,0]+26)/g).astype(int); iy=np.round((q[:,1]+24)/g).astype(int); b=(ix>=0)&(ix<len(X))&(iy>=0)&(iy<len(Y)); O[iy[b],ix[b]]=True
        for c in set(zip(iy[b]//4,ix[b]//4)): qui.setdefault(c,set()).add(o.name)
C=np.cumsum(np.cumsum(np.pad(O,((1,0),(1,0))),0),1)
def vide(w,h):
    a,b=int(w/g),int(h/g); S=C[b:,a:]-C[:-b,a:]-C[b:,:-a]+C[:-b,:-a]; return [(X[i]+w/2,Y[j]+h/2) for j,i in zip(*np.nonzero(S==0))]
for w,h in ((6.3,3.7),(3.7,6.3),(5.2,3.0),(3.0,5.2)):
    L=vide(w,h); print(w,"x",h,":",len(L),"places"); vus=[]
    for x,y in L:
        if abs(x)<9.5 and y<-8: continue
        if all(abs(x-p)+abs(y-q)>2.5 for p,q in vus): vus.append((x,y))
    print("   ",[(round(p,1),round(q,1)) for p,q in vus][:30])
for j in range(len(Y)-1,-1,-4): print("%6.1f "%Y[j]+"".join("#" if O[max(0,j-3):j+1,i:i+2].any() else "." for i in range(0,len(X),2)))
