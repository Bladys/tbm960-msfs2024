import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/portes/src/fuselage")
import numpy as np, bpy
import pieces_fus_porte_cabine as PC
for y in (-13,-11,-10,-9,-8,-7,-6,-5,-4,-2):
    s=np.array([PC.lieu(y,"ar")]); print("y",y,"s %.2f"%s[0],"E_MUR %.2f D_MUR %.2f E_GARNI %.2f"%(PC._sur(PC.E_MUR,s)[0],PC._sur(PC.D_MUR,s)[0],PC._sur(PC.E_GARNI,s)[0]))
# portee du mur de cabine et des pieces de la porte dans le repere (e, d) du montant bas, porte fermee
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/portes/travail/fus0.blend")
from mathutils.bvhtree import BVHTree
P=[]
for o in bpy.data.objects:
    if o.type!="MESH" or "os" not in o: continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254
    if (c.min(0)<[24,-3,-236]).all() and (c.max(0)>[17,-14,-240]).all():
        me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); P.append((o.name,o["os"],BVHTree.FromPolygons(c.tolist(),t.reshape(-1,3).tolist())))
from mathutils import Vector
for y in (-11,-10,-9,-8,-7,-6,-5):
    s=np.array([PC.lieu(y,"ar")])
    for d in (-1.5,-1.9,-2.3,-2.55,-2.8):
        a=PC.pts(s,-3.0,d)[0]; b=PC.pts(s,.6,d)[0]; u=(b-a)/np.linalg.norm(b-a); L=[]; o=Vector(a)
        for n,g,t in P:
            x=Vector(a); k=0
            while k<8:
                h=t.ray_cast(x,Vector(u),4.0)
                if h[0] is None: break
                L.append((round(-3.0+(h[0]-Vector(a)).length,2),n[:20])); x=h[0]+Vector(u)*1e-3; k+=1
        L=[l for l in sorted(L) if l[0]>-1.6][:9]; print("y",y,"d",d,L)
