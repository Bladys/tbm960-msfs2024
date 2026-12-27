# silhouette de face (x mini et maxi a chaque hauteur) : maillage du module contre surface commune sans correction
import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.path[:0]=[A[1],A[2]]; sys.dont_write_bytecode=True
import bpy, numpy as np, surface_aile as S, cotes_aile as G
bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; T=[]
for nom in ("SAUMON_WINGLET","SAUMON_SOMMET","SAUMON_BORD","SAUMON_CADRE","SAUMON_GLACE","SAUMON_BORD_FUITE"):
    o=bpy.data.objects[nom]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); T.append(c[t.reshape(-1,3)])
T=np.concatenate(T)
def coupe(T,y):
    r=[]
    for i,j in ((0,1),(1,2),(2,0)):
        a,b=T[:,i],T[:,j]; m=(a[:,1]-y)*(b[:,1]-y)<0; k=(y-a[m,1])/(b[m,1]-a[m,1]); r.append(a[m,0]+k*(b[m,0]-a[m,0]))
    r=np.concatenate(r); return (r.min(),r.max()) if len(r) else (np.nan,np.nan)
q=np.linspace(240.5,float(S.Q_SOMMET),260); tau=np.linspace(-1,1,161); Q,TT=np.meshgrid(q,tau,indexing="ij"); P=S.brut(Q,TT); n,m=Q.shape; i=np.arange(n*m).reshape(n,m); f=np.concatenate([np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:]],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,3)]); C=P.reshape(-1,3)[f]
L=[]
for y in np.arange(8,23.3,1.0): a,b=coupe(T,y),coupe(C,y); L.append((float(y),round((a[0]-b[0])*25.4,1),round((a[1]-b[1])*25.4,1)))
print("RES hauteur, ecart interieur mm, ecart exterieur mm",L); print("RES maxi : x modele %.3f commune %.3f in ; y modele %.3f commune %.3f in"%(T[...,0].max(),C[...,0].max(),T[...,1].max(),C[...,1].max())); print("RES envergure imposee (cotes)",[ (k,getattr(G,k)) for k in dir(G) if "ENVER" in k or "SPAN" in k or "DEMI" in k][:5])
