# -*- coding: utf-8 -*-
import bpy,sys,json,math
sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun')
import chemin, famille as FA, numpy as np, mouvement as K
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def H(n):
    o=bpy.data.objects[n]; m=np.array(o.matrix_world); c=np.zeros(3*len(o.data.vertices)); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3)@m[:3,:3].T+m[:3,3]; return np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
def F(n): return [tuple(p.vertices) for p in bpy.data.objects[n].data.polygons]
def arbre(n): return BVHTree.FromPolygons([tuple(p) for p in H(n)],F(n))
print("== EPAULE de la fourche : hauteur du dessus selon x (tir vertical, maximum sur a -163..-157)")
t=arbre("JAMBE_FOURCHE")
for x in np.arange(74.5,81.2,.5):
    b=None
    for a in np.arange(-163.2,-157,.1):
        h=t.ray_cast(Vector((x,-30,a)),Vector((0,-1,0)),40)
        if h[0] is not None and (b is None or h[0][1]>b[0]): b=(round(h[0][1],2),round(a,1))
    print("x %.1f dessus %s"%(x,b))
print("== CARENAGES mobiles : l'arriere est-il ferme ? tirs vers l'avant depuis l'arriere, au milieu de la section")
for k in "ICE":
    n="MVOLET_CARENAGE_MOBILE_"+k; v=H(n); a0=v[:,2].min(); ar=v[v[:,2]<a0+4]; x0,x1=ar[:,0].min(),ar[:,0].max(); y0,y1=ar[:,1].min(),ar[:,1].max(); t=arbre(n); nb=tot=0; prof=[]
    for x in np.linspace(x0+.2*(x1-x0),x1-.2*(x1-x0),9):
        for y in np.linspace(y0+.25*(y1-y0),y1-.15*(y1-y0),9):
            h=t.ray_cast(Vector((x,y,a0-5)),Vector((0,0,1)),60); tot+=1
            if h[0] is None: nb+=1
            else: prof.append(h[0][2]-a0)
    print(n,"a min %.2f ; largeur au bout %.2f, hauteur %.2f ; tirs qui traversent sans rien toucher %d/%d ; profondeurs mediane %s"%(a0,x1-x0,y1-y0,nb,tot,round(float(np.median(prof)),2) if prof else None))
    for d in (0.3,1,2,3,5,8): s=v[abs(v[:,2]-(a0+d))<.45]; print("   a %.1f : largeur hors tout %.2f"%(a0+d,(s[:,0].max()-s[:,0].min()) if len(s) else -1),end="")
    print()
print("== SPOILER : montee du bord arriere selon l'aileron")
nom=[o.name for o in bpy.data.objects if o.type=="MESH" and "SPOILER" in o.name and "PANNEAU" in o.name or o.name in ("SPOILER_CORPS","SPOILER_PLAQUE")]; print(nom)
