import sys,math,pickle
T="H:/TBM 980/TBM 960/TBM projet tempo/"; W=T+"refonte/porte6/"; D=W+"src/travail_prise/v5/c2/"; sys.dont_write_bytecode=True; sys.path.insert(0,W+"src")
import bpy, numpy as np, mathutils as mu, peau as K
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=D+"neuf.blend")
with bpy.data.libraries.load(W+"sortie/mecanisme_essai.blend") as (f,t): t.objects=[n for n in f.objects]
s=bpy.context.scene
FIX=("PP_CADRE","PP_CADRE_JOINT","PP_CADRE_VIS","PP_CORDON","PP_CORDON_BAS","PP_FERRURES_CADRE","PP_GACHES","PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_SEUIL","PP_BAGUE_PICOTS")
for o in t.objects:
    if o is None or o.type!="MESH": continue
    s.collection.objects.link(o); o["cat"]="fixe" if o.name.split(".")[0] in FIX else "mobile"
B=lambda v: mu.Vector((v[0],-v[2],v[1]))
for n,(P,F,N) in pickle.load(open(W+"src/travail_prise/decor.pkl","rb")).items():
    me=bpy.data.meshes.new("dec_"+n); me.from_pydata([tuple(B(p*.0254)) for p in P],[],F); me.polygons.foreach_set("use_smooth",[True]*len(F)); me.update(); o=bpy.data.objects.new("dec_"+n,me); s.collection.objects.link(o); o["cat"]="fixe" if n in ("tole_fuselage","hublot") else "mobile"
def est_mobile(o):
    if "cat" in o: return o["cat"]=="mobile"
    g=o.get("groupe","") or ""
    return g.startswith("PP_") or g=="PORTE_PILOTE" or o.name.startswith("ETIQUETTE_")
obs=[o for o in s.objects if o.type=="MESH"]
mob=[o for o in obs if est_mobile(o)]; base={o.name:o.matrix_world.copy() for o in obs}
def mat_porte(t):
    R=[K.ouvre(np.array([p],float),t)[0] for p in ((0,0,0),(1,0,0),(0,1,0),(0,0,1))]; h=lambda p: B(np.array(p)*.0254); o0=h(R[0])
    X=[(h(R[i])-o0)/.0254 for i in (1,2,3)]
    A=mu.Matrix((X[0],-X[2],X[1])).transposed().to_4x4(); A.translation=o0; return A
def porte(t):
    A=mat_porte(t)
    for o in mob: o.matrix_world=A@base[o.name]
    bpy.context.view_layer.update(); return A
