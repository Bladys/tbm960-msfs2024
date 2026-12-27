# place libre entre le chant avant de la porte fermee et le montant : pour chaque (y, a), premiere matiere rencontree en allant vers le dehors depuis x = 22,9 ; et premiere matiere vers le nez / vers l'arriere depuis a = -196,8
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/"; bpy.ops.wm.open_mainfile(filepath=T+"voisins.blend"); L=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.get("module")=="escalier": continue
    V=[(q[0]/.0254,q[2]/.0254,-q[1]/.0254) for q in (o.matrix_world@v.co for v in o.data.vertices)]
    if not V: continue
    B=np.array(V)
    if B[:,2].min()>-194 or B[:,2].max()<-199 or B[:,0].max()<21 or B[:,1].min()>14 or B[:,1].max()<-16: continue
    L.append((o.name.replace("PC_",""),str(o.get("os")),BVHTree.FromPolygons(V,[tuple(p.vertices) for p in o.data.polygons])))
A=np.arange(-197.6,-196.05,.1); Y=np.arange(10.5,-14.01,-.5); G=np.full((len(Y),len(A)),np.nan); N={}
for i,y in enumerate(Y):
    for j,a in enumerate(A):
        for dy in (-.2,0,.2):
            for n,g,t in L:
                q=t.ray_cast(Vector((22.9,y+dy,a)),Vector((1,0,0)),4.)
                if q[0] is not None and not (G[i,j]<=q[0][0]): G[i,j]=q[0][0]; N[i,j]=n
print("CREUX  a      "+" ".join("%6.1f"%a for a in A))
for i,y in enumerate(Y): print("CREUX y %5.1f "%y+" ".join("%6.2f"%v for v in G[i])," | ",N.get((i,3),"-")[:14],N.get((i,8),"-")[:14],N.get((i,12),"-")[:14])
np.save(T+"creux2.npy",G)
