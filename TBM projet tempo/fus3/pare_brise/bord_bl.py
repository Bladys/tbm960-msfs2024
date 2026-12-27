import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.dont_write_bytecode=True; sys.path.insert(0,A[0])
import file_attente, bpy, numpy as np
import surface_fuselage as S, cotes_fuselage as F, tolerie as T, pieces_fus_vitrage as V
bpy.ops.wm.open_mainfile(filepath=A[1]); np.set_printoptions(precision=3,suppress=True,linewidth=220)
def pts(o): me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/F.IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1)
k,c=F.contour("vitre_droite"); C=V.courbe(c,.05); o=bpy.data.objects["VITRE_DROITE_JOINT"]; X=pts(o).reshape(-1,4,3)
for q in range(4):
    U=k.de_points(X[:,q]); d=T.distance(U,C)*np.where(T.dedans(U,C),-1,1); g=(X[:,q,2]<-143.5)&(X[:,q,1]>14)&(X[:,q,1]<26); print("point",q,"e min %.3f max %.3f"%(d.min(),d.max())," arriere :",[(round(float(y),1),round(float(e),3)) for y,e in zip(X[g,q,1],d[g])])
P=[o for o in bpy.data.objects if o.name.startswith("PEAU_AV_D")][0]; me=P.data; Y=pts(P); U=k.de_points(Y); d=T.distance(U,C)*np.where(T.dedans(U,C),-1,1); g=(d<.2)&(Y[:,2]<-143.5)&(Y[:,1]>14)&(Y[:,1]<26)&(Y[:,0]<-20); i=np.nonzero(g)[0]; i=i[np.argsort(Y[i,1])]
E=k.normale(U); z=((Y-k.point(U))*E).sum(1); print("tole pres du bord arriere (y, e, hauteur) :",[(round(float(Y[j,1]),2),round(float(d[j]),3),round(float(z[j]),3)) for j in i][:60])
print("contour commun, bord arriere :",[(round(float(p[1]),2),round(float(p[2]),2)) for p in k.point(c) if p[2]<-143.5])
