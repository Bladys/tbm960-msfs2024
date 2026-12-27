# etat de la paroi du trou d'allegement de la platine gauche : rayons, normales
import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np
import pieces_train_verin as P
IN=.0254; bpy.ops.wm.open_mainfile(filepath=W+"/train/travail/verin/verin.blend"); o=bpy.data.objects["ATTACHE_PLATINES"]; me=o.data
I=np.linalg.inv(P.MP); h=lambda v: np.array([v[0],v[2],-v[1]])/IN; c=np.array([P.XT-.04,1.80]); vb,vh=P.VT+P.RA-.02,P.VT+P.RA+.15; print("dessous, dessus",vb,vh)
R=[]
for p in me.polygons:
    q=[I[:3,:3]@h(me.vertices[i].co)+I[:3,3] for i in p.vertices]
    if all(abs(np.hypot(a[0]-c[0],a[2]-c[1])-.6)<.03 and vb-.1<a[1]<vh+.1 for a in q):
        n=I[:3,:3]@np.array([p.normal[0],p.normal[2],-p.normal[1]]); a=np.mean(q,0); R.append((np.degrees(np.arctan2(a[2]-c[1],a[0]-c[0])),n,q,[I[:3,:3]@np.array([me.corner_normals[l].vector[0],me.corner_normals[l].vector[2],-me.corner_normals[l].vector[1]]) for l in p.loop_indices]))
R.sort(key=lambda r:r[0])
for a,n,q,N in R[:16]: print("%.0f"%a,"face",np.round(n,2),"pts",[(round(float(np.degrees(np.arctan2(k[2]-c[1],k[0]-c[0]))),1),round(float(k[1]),3),round(float(np.hypot(k[0]-c[0],k[2]-c[1])),3)) for k in q],"coins",[tuple(np.round(m,2)) for m in N])
