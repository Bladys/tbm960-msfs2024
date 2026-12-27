import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np, cotes_train as K
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); IN=.0254
o=bpy.data.objects["ATTACHE_PLATINES"]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
v=set()
for p in me.polygons:
    if me.materials[p.material_index].name=="cadmium_jaune": v|=set(p.vertices)
q=c[sorted(v)]; q=q[q[:,0]>0]; print("OR x",q[:,0].min().round(3),q[:,0].max().round(3)); m=q[q[:,0]<3.6]; A=np.array(K.ARBRE); ce=(q.min(0)+q.max(0))/2; print("OR centre dy da",(ce-A).round(3), "rayon",np.hypot(*(q[:,1:]-ce[1:]).T).max().round(3))
# points des platines a moins de 1.9 in de l'axe de l'arbre, par tranches de x
r=np.hypot(c[:,1]-A[1],c[:,2]-A[2])
for a in np.arange(3.0,5.2,.2):
    m=(c[:,0]>=a)&(c[:,0]<a+.2)&(r<2.2)
    if m.any(): 
        d=c[m]-A; print("OR x %.1f-%.1f : r min %.2f ; dy %.2f..%.2f ; da %.2f..%.2f (n %d)"%(a,a+.2,r[m].min(),d[:,1].min(),d[:,1].max(),d[:,2].min(),d[:,2].max(),m.sum()))
