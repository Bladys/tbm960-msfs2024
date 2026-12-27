import sys,os; sys.dont_write_bytecode=True
import bpy,json
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; proj,T,src=a[0],a[1],a[2]
bpy.ops.wm.open_mainfile(filepath=os.path.join(proj,"TBM960_ENSEMBLE.blend"),load_ui=False)
sys.path[:0]=[src]
def arbre(n):
    o=bpy.data.objects[n]; M=o.matrix_world; V=[(M@v.co)/.0254 for v in o.data.vertices]; return BVHTree.FromPolygons(V,[tuple(p.vertices) for p in o.data.polygons]),V
cap,_=arbre("CAPOT_INF"); it,_=arbre("CAPOT_INF_INT"); old,Vo=arbre("PEAU_FEUILLURE"); pe,_=arbre("PEAU_AV_V")
def bilan(nom,V,F):
    t=BVHTree.FromPolygons([Vector(v) for v in V],F)
    for m,b in (("CAPOT_INF",cap),("PEAU_AV_V",pe),("CAPOT_INF_INT",it)):
        o=t.overlap(b); C=[sum((Vector(V[i]) for i in F[k]),Vector())/len(F[k]) for k,_ in o]
        q=[c for c in C if c.z<-20]
        print("FEUIL",nom,"x",m,"faces qui se coupent",len(o),"dont dessous",len(q),"x",(round(min(c.x for c in q),2),round(max(c.x for c in q),2)) if q else "-","a",(round(min(-c.y for c in q),2),round(max(-c.y for c in q),2)) if q else "-")
    d=[]
    for v in V:
        v=Vector(v)
        if v.z<-20:
            p,n,i,l=cap.find_nearest(v)
            if p is not None: d.append(((v-p).dot(n),v))
    d.sort(key=lambda q:-q[0]); print("FEUIL",nom,"depassement le plus grand hors de la peau du capot, dessous :",[(round(e,3),round(v.x,2),round(-v.y,2),round(v.z,2)) for e,v in d[:4]])
o=bpy.data.objects["PEAU_FEUILLURE"]; bilan("dans le .blend",[tuple(v) for v in Vo],[tuple(p.vertices) for p in o.data.polygons])
try:
    import pieces_fus_peau as P
    p=P.feuillure(); V=[(float(x),float(-z),float(y)) for x,y,z in np.asarray(p.v)]; bilan("source actuelle",V,[tuple(f) for f in p.f])
except Exception as e:
    import traceback; print("FEUIL erreur",repr(e)[:300]); traceback.print_exc()
print("FEUIL OK")
