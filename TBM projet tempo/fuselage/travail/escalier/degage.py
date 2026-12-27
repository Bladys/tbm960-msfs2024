# distance entre une forme simplifiee (points + rayon, repere H) et les voisins fermes : json {nom: [[x,y,a,r],...]}
import sys, json; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/"
A=sys.argv[sys.argv.index("--")+1:]; J=json.load(open(T+A[0])); bpy.ops.wm.open_mainfile(filepath=T+"voisins.blend"); L=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.get("module")=="escalier": continue
    m=o.matrix_world; V=[(q[0]/.0254,q[2]/.0254,-q[1]/.0254) for q in (m@v.co for v in o.data.vertices)]
    if not V: continue
    B=np.array(V)
    if B[:,2].max()<-201 or B[:,2].min()>-190 or B[:,0].max()<17 or B[:,1].max()<-19 or B[:,1].min()>15: continue
    L.append((o.name,BVHTree.FromPolygons(V,[tuple(p.vertices) for p in o.data.polygons])))
print("DEGAGE",len(L),"voisins")
for n,P in J.items():
    R={}
    for x,y,a,r in P:
        for nom,t in L:
            h=t.find_nearest(Vector((x,y,a)),3.0)
            if h[0] is not None:
                d=h[3]-r
                if nom not in R or d<R[nom][0]: R[nom]=(d,(round(x,2),round(y,2),round(a,2)),tuple(round(c,2) for c in h[0]))
    for nom,(d,p,q) in sorted(R.items(),key=lambda kv:kv[1][0])[:7]: print("DEGAGE %-14s %-24s jeu %.2f  en %s, voisin %s"%(n,nom,d,p,q))
