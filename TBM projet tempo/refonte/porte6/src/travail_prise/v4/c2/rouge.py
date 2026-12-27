import pickle as _p; ANN,FON,SURF=_p.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v4/c2/ids.pkl","rb"))
import sys; exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v4/c2/scene.py").read())
import bmesh, random
from mathutils.bvhtree import BVHTree
o=bpy.data.objects["PP_GARNITURE_HAUT"]; me=o.data
tp=pickle.load(open(D+"topo.pkl","rb")); C=tp["C"]; me.calc_loop_triangles()
# triangles du creux (composantes ANN et FON)
creux_polys=set(me.loop_triangles[i].polygon_index for i in range(len(me.loop_triangles)) if C[i] in (ANN,FON))
rep=pickle.load(open(D+"rep.pkl","rb")); c0,ax,Mc,Wg,no=(np.array(rep[k]) for k in ("c0","ax","Mc","Wg","no"))
H=lambda p: B(np.array(p,float)*.0254); I=.0254
oeil=np.array([.32,.566,-3.62])/I
n=lambda v: v/np.linalg.norm(v)
# points echantillons sur le creux
random.seed(1); W=o.matrix_world
tris=[t for t in me.loop_triangles if t.polygon_index in creux_polys]
areas=np.array([t.area for t in tris]); rng=np.random.default_rng(3); pick=rng.choice(len(tris),1500,p=areas/areas.sum())
S=[]
for i in pick:
    t=tris[i]; a,b,c=(me.vertices[k].co for k in t.vertices); r1,r2=rng.random(2)
    if r1+r2>1: r1,r2=1-r1,1-r2
    S.append((a+(b-a)*r1+(c-a)*r2, t.normal.copy()))
def arbres(t):
    A=porte(t); L=[]
    for ob in [x for x in s.objects if x.type=="MESH" and not x.name.startswith("dec_glace")]:
        Wm=ob.matrix_world; ob.data.calc_loop_triangles()
        L.append((ob.name,BVHTree.FromPolygons([Wm@v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])))
    return A,L
def visible(A,L,E):
    vu=0; par={}
    for p,nn in S:
        P=A@(W if False else mu.Matrix.Identity(4))@ (base["PP_GARNITURE_HAUT"]@p)
        d=P-E; dist=d.length; d.normalize()
        N=(A.to_3x3()@(base["PP_GARNITURE_HAUT"].to_3x3()@nn)).normalized()
        best=1e9; who=None
        for nm,bv in L:
            h=bv.ray_cast(E,d,dist+.001)
            if h[0] is not None and h[3]<best: best=h[3]; who=nm
        if best>=dist-.0004: vu+=1
    return vu/len(S)*100
res={}
yeux_cab={"oeil pilote":oeil,"oeil pilote +8cm droite":oeil+np.array([-.08,0,0])/I,"oeil pilote +8cm gauche":oeil+np.array([.08,0,0])/I,"oeil pilote +10cm haut":oeil+np.array([0,.10,0])/I,"oeil pilote -10cm bas":oeil+np.array([0,-.10,0])/I,"oeil pilote avance 15cm":oeil+np.array([0,0,.15])/I,"oeil pilote recule 15cm":oeil+np.array([0,0,-.15])/I,
 "copilote":oeil*np.array([-1,1,1]),"rang 2 gauche":oeil+np.array([0,0,-1.0])/I,"rang 2 droit":oeil*np.array([-1,1,1])+np.array([0,0,-1.0])/I,"face cabine 0,5 m":c0+Mc*.5/I,"cabine bas 0,6 m":c0+n(Mc+np.array([0,-.6,0]))*.6/I,"cabine bas arriere":c0+n(Mc+np.array([0,-.5,-.8]))*.6/I,"cabine bas avant":c0+n(Mc+np.array([0,-.5,.8]))*.5/I}
ext={"dehors axe ouverture":c0+no*.46/I,"dehors face a la glace":c0+n(np.array([1.,0,0]))*.6/I,"dehors bas":c0+n(np.array([1.,-.6,0]))*.6/I,"dehors bas arriere":c0+n(np.array([1.,-.4,-.8]))*.6/I,"dehors haut":c0+n(np.array([1.,.5,0]))*.6/I,"dessous (porte_4)":c0+n(.75*no-.66*ax)*.4/I}
for t in (0,.25,.55,1.0):
    A,L=arbres(t)
    print("=== porte",t)
    for k,E in list(yeux_cab.items()):
        print("  %-26s creux visible %5.1f %%"%(k,visible(A,L,H(E))))
    if t in (0,1.0):
        for k,E in ext.items():
            print("  [dehors, porte fermee ref] %-22s %5.1f %%"%(k,visible(A,L,A@H(E))))
# image rouge
porte(0)
red=bpy.data.materials.new("rouge"); red.use_nodes=True; nt=red.node_tree; nt.nodes.clear(); e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(1,0,0,1); u=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0],u.inputs[0])
me.materials.append(red); ir=len(me.materials)-1
for p in creux_polys: me.polygons[p].material_index=ir
bpy.ops.wm.save_as_mainfile(filepath=D+"rouge.blend",compress=True)
