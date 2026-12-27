import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.dont_write_bytecode=True; sys.path.insert(0,A[0])
import file_attente, bpy, numpy as np
import surface_fuselage as S, cotes_fuselage as F
from mathutils.bvhtree import BVHTree
for n in ("pare_brise_g","pare_brise_d"):
    k,c=F.contour(n); X=k.point(c); g=(X[:,1]>18)&(X[:,1]<26.5)&(np.abs(X[:,0])>18.5)&(X[:,2]<-112); q=X[g]; e=q[:,2]-(-87.38-1.474*q[:,1]); p=np.polyfit(q[:,1],q[:,2],1); r=q[:,2]-np.polyval(p,q[:,1]); print("AV5",n,len(q),"points du bord arriere ; ecart a la droite a=-87.38-1.474y : moyen %.2f min %.2f max %.2f ; droite propre a=%.2f%+.3fy, rectitude %.2f in ; %d points par glace"%(e.mean(),e.min(),e.max(),p[1],p[0],np.abs(r).max(),len(c)))
for n in ("vitre_droite","vitre_pilote"): k,c=F.contour(n); X=k.point(c); print("AV5",n,len(c),"points ; a de %.2f a %.2f"%(X[:,2].min(),X[:,2].max()))
bpy.ops.wm.open_mainfile(filepath=A[1])
def pts(o): me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/F.IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1)
O={o.name:o for o in bpy.data.objects if o.type=="MESH"}; V=pts(O["VITRE_PB_VIS"])
for n in ("PP_GARNITURE_HAUT","VITRE_PILOTE_CADRE_INT"):
    o=O[n]; B=BVHTree.FromPolygons(pts(o).tolist(),[tuple(p.vertices) for p in o.data.polygons]); d=np.array([B.find_nearest(v.tolist())[3] for v in V]); i=int(d.argmin()); print("DIST VITRE_PB_VIS a",n,"distance minimale %.2f in, au point %s"%(d[i],np.round(V[i],2).tolist()))
for n in ("VITRE_PB_JOINT","VITRE_DROITE_JOINT","VITRE_PILOTE_JOINT"): print("STATIONS",n,len(O[n].data.vertices)//3)
