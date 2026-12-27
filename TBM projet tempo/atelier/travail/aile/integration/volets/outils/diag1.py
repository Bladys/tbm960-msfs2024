import sys; W=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode=True; sys.path[:0]=[W+"/commun",W+"/aile"]
import chemin, famille as FA, file_attente, bpy, bmesh, numpy as np, cotes_aile as G, mouvement as MO
np.set_printoptions(suppress=True,precision=2,linewidth=220)
import formes as FO, tolerie as T, mouv_aile_mecavolet as V
for p in ((112.28,-16.79,-173.94),(112.55,-17.09,-177.57),(112.41,-17.01,-175.49)): print("rail C sht", np.array(G.RAILS["C"].sht(np.array(p))).round(1))
R=V.RC
def aire(C): x,y=np.array(C).T; return .5*float(np.sum(x*np.roll(y,-1)-y*np.roll(x,-1)))
for nom,Rk in (("C",V.RC),("I",V.RI),("E",V.RE)):
    for n,c in Rk["poches"].items():
        d=FO.rentre(c,2.0 if nom=="C" else 2.4); a=np.array(c); b=np.array(d); ea=np.roll(a,-1,0)-a; eb=np.roll(b,-1,0)-b; inv=[i for i in range(len(a)) if (ea[i]@eb[i])<=0]; print(nom,n,"pts",len(a),"aire",round(aire(c)),round(aire(d)),"aretes retournees",[(i,a[i].round(1).tolist(),float(np.linalg.norm(ea[i]).round(2))) for i in inv])
    print(nom,"bande dans le contour ?",[int(i) for i in np.nonzero(~T.dedans(np.array(Rk["bande"]),np.array(Rk["contour"])))[0]][:20], "d min bande-contour", float(np.min(T.distance(np.array(Rk["bande"]),np.array(Rk["contour"])))), {n: float(np.min(T.distance(np.array(c),np.array(Rk["bande"])))) for n,c in Rk["poches"].items()})
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1])
o=bpy.data.objects["MVOLET_RAIL_C"]; bm=bmesh.new(); bm.from_mesh(o.data); M=o.matrix_world; print("RAIL_C faces",len(bm.faces),"bords non fermes",sum(len(e.link_faces)!=2 for e in bm.edges))
import mathutils
from mathutils.bvhtree import BVHTree
def h(v): w=M@v; return np.array([w.x,w.z,-w.y])/.0254
tr=BVHTree.FromBMesh(bm); rng=np.random.default_rng(1); mal=[]
for f in bm.faces:      # point pres de la face, cote interieur : nombre de traversees impair attendu
    c=f.calc_center_median(); n=f.normal
    if n.length<.5: continue
    p=c-n*3e-5; k=[]
    for d in (mathutils.Vector((.31,.77,.55)),mathutils.Vector((-.62,.21,-.75)),mathutils.Vector((.11,-.9,.42))):
        q=p.copy(); m=0
        while True:
            r=tr.ray_cast(q,d)
            if r[0] is None or m>60: break
            m+=1; q=r[0]+d.normalized()*1e-6
        k.append(m%2)
    if sum(k)<2: mal.append((np.array(G.RAILS["C"].sht(h(c))).round(1).tolist(), float((f.calc_area()/.0254**2).__round__(4)), np.array(M.to_3x3()@n).round(2).tolist()))
print("faces tournees a l'envers :",len(mal)); [print("  ",m) for m in mal[:40]]
bm.free()
o=bpy.data.objects["MVOLET_ECROU_I"]; bm=bmesh.new(); bm.from_mesh(o.data); M=o.matrix_world; vus=set(); print("ECROU_I : parties (s,h,t)")
for v in bm.verts:
    if v in vus: continue
    pile=[v]; vus.add(v); P=[]
    while pile:
        x=pile.pop(); P.append(h(x.co))
        for e in x.link_edges:
            y=e.other_vert(x)
            if y not in vus: vus.add(y); pile.append(y)
    q=G.RAILS["I"].sht(np.array(P)); print("  ",len(P),q.min(0).round(1),q.max(0).round(1))
print("ECR",V.ECR["I"],V.ECR["E"])
