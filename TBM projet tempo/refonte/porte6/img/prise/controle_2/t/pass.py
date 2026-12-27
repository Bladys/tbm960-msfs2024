import sys; exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_2/t/scene.py").read())
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import collections
tp=pickle.load(open(D+"topo.pkl","rb")); C=tp["C"]; rep=pickle.load(open(D+"rep.pkl","rb")); c0,ax=np.array(rep["c0"]),np.array(rep["ax"])
o=bpy.data.objects["PP_GARNITURE_HAUT"]; me=o.data; me.calc_loop_triangles()
H=lambda p: B(np.array(p,float)*.0254)
# triangles de la prise : faces du bossage (hors ebrasement ordinaire) et creux
def Hb(v): return np.array([v.x,v.z,-v.y])/.0254
import pieces6_prise as PR
zone=[]
for i,t in enumerate(me.loop_triangles):
    if C[i] not in (6278,6350,7607): continue
    P=[Hb(me.vertices[k].co) for k in t.vertices]; m=sum(P)/3
    sm=(m-c0)@ax*25.4
    if -100<sm<130 and np.linalg.norm(m-c0)*25.4<135:
        q,e=K.vers_carte(m[None])
        if e[0]<-11: zone.append(tuple(t.vertices))
used=sorted({k for t in zone for k in t}); num={k:i for i,k in enumerate(used)}
Z=[me.vertices[k].co.copy() for k in used]; ZT=[tuple(num[k] for k in t) for t in zone]
# echantillons denses sur la prise
S=[]
for a,b,c in ZT:
    A_,B_,C_=Z[a],Z[b],Z[c]
    for i in range(5):
        for j in range(5-i):
            u,v=i/4,j/4; S.append(A_+(B_-A_)*u+(C_-A_)*v)
print("zone : %d triangles, %d points"%(len(ZT),len(S)))
def points(ob):
    W=ob.matrix_world; ob.data.calc_loop_triangles(); V=[W@v.co for v in ob.data.vertices]; return V,[tuple(t.vertices) for t in ob.data.loop_triangles]
def minimum(vis,V,T,bv):
    b2=BVHTree.FromPolygons(V,T)
    d=1e9
    for p in vis:
        h=b2.find_nearest(p,.3)
        if h[0] is not None: d=min(d,h[3])
    # sens inverse : sommets de l'autre piece vers la prise
    for p in V:
        h=bv.find_nearest(p,.3)
        if h[0] is not None: d=min(d,h[3])
    return d, len(bv.overlap(b2))
porte(0); W0=base["PP_GARNITURE_HAUT"]
fixes=[x for x in mob if False]
fx=[x for x in bpy.data.objects if x.type=="MESH" and not est_mobile(x) and not x.name.startswith("dec_")]
FX={x.name:points(x) for x in fx}
res=collections.defaultdict(lambda:[1e9,None,0])
for t in [i/40 for i in range(41)]+[.002,.005,.01,.015,.035]:
    A=porte(t); M=o.matrix_world
    zz=[M@p for p in Z]; ss=[M@p for p in S]; bv=BVHTree.FromPolygons(zz,ZT)
    lo=np.min([np.array(p) for p in zz],0)-.12; hi=np.max([np.array(p) for p in zz],0)+.12
    for nm,(V,T) in FX.items():
        a=np.array(V)
        if (a.max(0)<lo).any() or (a.min(0)>hi).any(): continue
        d,n=minimum(ss,V,T,bv); r=res[nm]
        if d<r[0]: r[0],r[1]=d,t
        r[2]=max(r[2],n)
print("--- prise (mobile) contre pieces fixes, porte 0 a 100 %")
for nm,(d,t,n) in sorted(res.items(),key=lambda x:x[1][0])[:8]: print("  %-18s %.1f mm a %.0f %% ; paires croisees %d"%(nm,d*1000,t*100,n))
porte(0); M=o.matrix_world; zz=[M@p for p in Z]; ss=[M@p for p in S]; bv=BVHTree.FromPolygons(zz,ZT)
print("--- porte fermee, contre les pieces de la porte et la glace")
for x in bpy.data.objects:
    if x.type!="MESH" or x.name=="PP_GARNITURE_HAUT" or not (est_mobile(x)) : continue
    V,T=points(x); d,n=minimum(ss,V,T,bv)
    if d<.04: print("  %-22s %.2f mm ; paires croisees %d"%(x.name,d*1000,n))
# tablette
before=set(bpy.data.objects.keys())
f="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/final/projet/model/"; import glob
g=sorted(glob.glob(f+"TBM960_TABLETTE_LOD0*.gltf")); print("tablette",[x.split("/")[-1] for x in g])
try:
    bpy.ops.import_scene.gltf(filepath=g[0])
    new=[bpy.data.objects[k] for k in set(bpy.data.objects.keys())-before]
    bpy.context.view_layer.update()
    acts=[a.name for a in bpy.data.actions]; print("objets",[x.name for x in new][:12],"anims",acts[:8])
    fr=[0]
    for a in bpy.data.actions: fr+= [a.frame_range[0],a.frame_range[1]]
    best=collections.defaultdict(lambda:[1e9,None,0])
    for k in np.linspace(min(fr),max(fr),41):
        bpy.context.scene.frame_set(int(round(k))); bpy.context.view_layer.update()
        for x in new:
            if x.type!="MESH": continue
            V,Tx=points(x); d,n=minimum(ss,V,Tx,bv); r=best[x.name]
            if d<r[0]: r[0],r[1]=d,int(round(k))
            r[2]=max(r[2],n)
    for nm,(d,k,n) in sorted(best.items(),key=lambda x:x[1][0])[:8]: print("  %-18s %.1f mm (image %s) ; paires croisees %d"%(nm,d*1000,k,n))
except Exception as e: print("import tablette impossible",e)
# etiquette
porte(0)
e=bpy.data.objects["PP_ETIQUETTE_PRISE"]; V,T=points(e); g=BVHTree.FromPolygons(*(lambda a:(a[0],a[1]))(points(o)))
gj=[]
ax3=mu.Vector((0,0,0))
for p in e.data.polygons: ax3+=e.matrix_world.to_3x3()@p.normal
ax3.normalize()
def dist_ech(obj_bvh,V,T,n=12):
    D_=[]
    for a,b,c in T:
        for i in range(n+1):
            for j in range(n+1-i):
                u,v=i/n,j/n; p=V[a]+(V[b]-V[a])*u+(V[c]-V[a])*v; q,nn,_,d=obj_bvh.find_nearest(p); nn=nn if nn.dot(ax3)>0 else -nn; D_.append((p-q).dot(nn)*1000)
    return np.array(D_)
d=dist_ech(g,V,T); print("etiquette -> garniture (mm, signe) : mini %.3f mediane %.3f maxi %.3f ; sous 0,3 : %.2f %% des points"%(d.min(),np.median(d),d.max(),100*(d<.3).mean()))
c=sum(V,mu.Vector())/len(V); print("centre etiquette H",np.round(Hb(c),2),"le long du montant par rapport au creux : %.0f mm"%((Hb(c)-c0)@ax*25.4))
pts=np.array([Hb(p) for p in V]); s=(pts-c0)@ax*25.4; print("etiquette de s=%.0f a %.0f mm ; contour du creux s=+-46"%(s.min(),s.max()))
# meme mesure sur la version de sortie/
with bpy.data.libraries.load(W+"sortie/pieces6_porte.blend") as (f_,t_): t_.objects=["PP_ETIQUETTE_PRISE","PP_GARNITURE_HAUT"]
for x in t_.objects: s0=x
e2,g2=t_.objects; V2,T2=points(e2); d2=dist_ech(BVHTree.FromPolygons(*points(g2)),V2,T2); print("etiquette dans sortie/pieces6_porte.blend : mini %.3f mm, sous 0,3 : %.1f %%"%(d2.min(),100*(d2<.3).mean()))
# croisements avec le joint de glace : bossage contre ebrasement ordinaire
porte(0); M=o.matrix_world
jv,jt=points(bpy.data.objects["PP_JOINT_GLACE"]); jb=BVHTree.FromPolygons(jv,jt)
zz=[M@p for p in Z]; bv=BVHTree.FromPolygons(zz,ZT); ov=bv.overlap(jb)
if ov:
    P=np.array([Hb(sum((zz[k] for k in ZT[i]),mu.Vector())/3) for i,_ in ov]); q,e=K.vers_carte(P); s=(P-c0)@ax*25.4
    print("croisements bossage/joint : s de %.0f a %.0f mm, profondeur sous la face cabine %.1f a %.1f mm"%(s.min(),s.max(),-e.max(),-e.min()))
oV,oT=pickle.load(open(D+"ord.pkl","rb")); A0=mat_porte(0); ov_=[A0@H(p) for p in oV]
tri=[t for t in oT if -100<(np.mean([oV[i] for i in t],0)-c0)@ax*25.4<130 and np.linalg.norm(np.mean([oV[i] for i in t],0)-c0)*25.4<135]
bo=BVHTree.FromPolygons(ov_,[tuple(t) for t in tri]); ov2=bo.overlap(jb); print("reference ebrasement ordinaire / joint de glace, meme zone : %d paires"%len(ov2))
# enfoncement du joint : points du joint qui passent devant la surface du bossage
