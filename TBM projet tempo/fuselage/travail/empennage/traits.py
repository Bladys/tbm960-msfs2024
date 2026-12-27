# traits.py <blend> : ajoute au fichier un objet TRAITS qui montre les lignes peintes (joints en ruban noir, rivets en disque), pour les juger sur les rendus
import bpy, sys, json, numpy as np; IN=.0254
f=sys.argv[sys.argv.index("--")+1]; bpy.ops.wm.open_mainfile(filepath=f); SC=bpy.context.scene; L=json.loads(SC["lignes"]); V,F=[],[]
if "TRAITS" in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects["TRAITS"])
ref=next(o for o in bpy.data.objects if o.name=="QUEUE_DERIVE")
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"); sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
def boule(p,r):
    n=len(V); V.extend([p+r*np.array(d) for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]); F.extend([(n+a,n+b,n+c) for a,b,c in ((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))])
def tube(a,b,r):
    d=b-a; l=np.linalg.norm(d)
    if l<1e-6: return
    d/=l; u=np.cross(d,[0.3,.9,.2]); u/=np.linalg.norm(u); v=np.cross(d,u); n=len(V)
    for p in (a,b):
        for t in range(6): V.append(p+r*(np.cos(t*np.pi/3)*u+np.sin(t*np.pi/3)*v))
    for t in range(6): F.append((n+t,n+(t+1)%6,n+6+(t+1)%6,n+6+t))
for d in L:
    P=np.array(d["P"],float)
    if d["genre"]=="joint":
        for a,b in zip(P[:-1],P[1:]): tube(a,b,.035)
    else:
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(1,int(round(l[-1]/d["pas"]))); t=np.linspace(0,l[-1],n+1)
        for q in np.stack([np.interp(t,l,P[:,i]) for i in range(3)],1): boule(q,.06)
import geo
q=geo.Piece().ajoute(np.array(V),F,[[(0,0)]*len(f) for f in F],"interieur_noir"); r=bpy.data.objects["QUEUE_JOINTS"]; o=geo.objet(q,"TRAITS"); print("materiaux joints",[m.name for m in r.data.materials],"traits",[m.name for m in o.data.materials])
if len(o.data.materials)==0: o.data.materials.append(r.data.materials[0])
for k in r.keys(): o[k]=r[k]
for c in list(o.users_collection): c.objects.unlink(o)
r.users_collection[0].objects.link(o); o.parent=r.parent; o.matrix_world=r.matrix_world.copy()
bpy.ops.wm.save_mainfile(filepath=f); print("traits",len(L),"lignes")
