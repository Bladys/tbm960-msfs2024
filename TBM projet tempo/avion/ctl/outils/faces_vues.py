"""Pour chaque teinte claire vue du dehors au fond d'une fente (resultat de tour.py), dit quelles faces sont touchees, a quelle profondeur sous la peau et sur quelle surface."""
import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"avion/src/fuselage")
import bpy, numpy as np, collections
from mathutils import Vector
import surface_fuselage as S
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; z=np.load(A[1]); R,nom=z["R"],z["nom"]; VEUT=A[2].split(",")
for i,n in enumerate(nom):
    if n not in VEUT: continue
    o=bpy.data.objects[n.split("|")[0]]; me=o.data; P=R[R[:,4]==i]; F=collections.defaultdict(list); M=o.matrix_world.inverted()
    th=np.arctan2(P[:,0],P[:,1]-S.Y0); d=S.rayon(th,P[:,2])-np.hypot(P[:,0],P[:,1]-S.Y0)
    for k,q in enumerate(P):
        ok,loc,no,f=o.closest_point_on_mesh(M@Vector((q[0]*IN,-q[2]*IN,q[1]*IN)));
        F[f].append(k)
    print("VUES ===",n,len(P),"touches ; profondeur sous la peau %.2f..%.2f, mediane %.2f"%(d.min(),d.max(),np.median(d)),"vues",sorted(set(P[:,3].astype(int))))
    for f,k in sorted(F.items(),key=lambda t:-len(t[1]))[:int(A[3]) if len(A)>3 else 12]:
        p=me.polygons[f]; c=p.center; nn=p.normal; k=np.array(k); V=np.array([me.vertices[v].co for v in p.vertices])/IN; e=V.max(0)-V.min(0)
        print("VUES   face %6d x%3d %-18s centre (%.1f, %.1f, %.1f) taille (%.2f, %.2f, %.2f) aire %.2f normale (%.2f, %.2f, %.2f) prof %.2f..%.2f"%(f,len(k),me.materials[p.material_index].name,c.x/IN,c.z/IN,-c.y/IN,e[0],e[2],e[1],p.area/IN**2,nn.x,nn.z,-nn.y,d[k].min(),d[k].max()))
