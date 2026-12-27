"""Tout ce qu'on voit du dehors, portes fermees : rayons paralleles de seize directions autour du fuselage, tires au hasard dans une grille ; garde chaque premier objet touche dont la finition n'est ni peinture, ni vitre, ni noire."""
import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/peau_livree/src"); import file_attente
import bpy, math, time, numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); MT={}; T0=time.time()
def mat(o,i):
    m=MT.get(o.name)
    if m is None: e=o.evaluated_get(dg).data; q=np.empty(len(e.polygons),int); e.polygons.foreach_get("material_index",q); m=MT[o.name]=([x.name if x else "?" for x in e.materials] or ["?"],q)
    return m[0][m[1][i]]
rng=np.random.default_rng(5); R=[]; nom=[]; ix={}; nr=0; pas=.42
for v in range(16):
    t=math.radians(22.5*v); inc=math.radians((-28,28)[v%2]); d=Vector((-math.sin(t)*math.cos(inc),math.sin(inc),-math.cos(t)*math.cos(inc)))       # Blender : x, -a, y
    u=Vector((math.cos(t),0,-math.sin(t))); w=d.cross(u)
    for s in np.arange(-31,31,pas):
        for q in np.arange(-374,-74,pas):
            j=rng.random(2)-.5; c=Vector((0,-(q+j[1]*pas),4))*1.0; o=(c+u*float(s+j[0]*pas)-d*60)*IN; nr+=1; r,loc,_,f,ob,_=sc.ray_cast(dg,o,d,distance=200*IN)
            if not r: continue
            m=mat(ob,f); k=ob.name+"|"+m
            if k not in ix: ix[k]=len(nom); nom.append(k)
            R.append((loc.x/IN,loc.z/IN,-loc.y/IN,v,ix[k]))
    print("vue",v,nr,"%.0f s"%(time.time()-T0),flush=True); np.savez(A[1],R=np.array(R,np.float32),nom=np.array(nom))
print("RAYONS",nr,len(R))
