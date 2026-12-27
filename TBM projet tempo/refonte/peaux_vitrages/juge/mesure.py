import sys, bpy, numpy as np, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--")+1:]; F = A[0]; OUT = A[1]; OLD = A[2]; IN=.0254
base = lambda n: n[:-4] if len(n)>4 and n[-4]=="." and n[-3:].isdigit() else n
def H(p): return np.stack([p[:,0]/IN, p[:,2]/IN, -p[:,1]/IN],1)
def lire():
    D={}
    for o in bpy.data.objects:
        if o.type!="MESH": continue
        me=o.data; me.calc_loop_triangles()
        p=np.array([o.matrix_world@v.co for v in me.vertices]) if len(me.vertices) else np.zeros((0,3))
        t=np.array([t.vertices[:] for t in me.loop_triangles])
        mats=[m.name for m in me.materials if m]
        D[o.name]=dict(p=p,t=t,mat=mats,mod=o.get("module"),o=o)
    return D
bpy.ops.wm.open_mainfile(filepath=F); N=lire()
rep={"objets":{}}
for n,d in N.items():
    p=d["p"]
    if not len(p): continue
    h=H(p)
    rep["objets"][n]=dict(mod=d["mod"],mat=d["mat"],tri=int(len(d["t"])),lo=np.round(h.min(0),2).tolist(),hi=np.round(h.max(0),2).tolist())
# peaux
peau=[n for n,d in N.items() if d["mod"] in("peau","karman") and d["mat"] and d["mat"][0].startswith("TBM960_FUSELAGE_") and len(d["t"])]
V=[];T=[];own=[];k=0
for n in peau:
    d=N[n]; V.append(d["p"]); T.append(d["t"]+k); k+=len(d["p"]); own+= [n]*len(d["t"])
V=np.concatenate(V); T=np.concatenate(T)
B=BVHTree.FromPolygons(V.tolist(),T.tolist())
def dist(pts):
    s=[];o=[]
    for q in pts:
        loc,nor,i,dd=B.find_nearest(Vector(q))
        s.append((Vector(q)-loc).dot(nor)/IN); o.append(dd/IN)
    return np.array(s),np.array(o)
rep["bandes"]={}
for n,d in N.items():
    if not d["mat"] or not any(x in d["mat"][0] for x in ("TOLE","COUTURES","BANDES","IMMAT")): continue
    if d["mod"] not in ("peau","karman","vitrage","immat"): continue
    p=d["p"]; t=d["t"]
    if not len(t): continue
    # echantillons : sommets, milieux d'aretes et centres
    q=np.concatenate([p, p[t].mean(1), (p[t[:,0]]+p[t[:,1]])/2,(p[t[:,1]]+p[t[:,2]])/2,(p[t[:,2]]+p[t[:,0]])/2])
    s,a=dist(q)
    near=a<.3
    if near.sum()==0: rep["bandes"][n]=dict(mat=d["mat"],loin=True); continue
    s2=s[near]
    bad_in=(s2<-.003); bad_fl=(s2>.03)
    hq=H(q[near])
    rep["bandes"][n]=dict(mat=d["mat"][0],mod=d["mod"],n=int(near.sum()),hors=int((~near).sum()),mediane=float(np.median(s2)),mini=float(s2.min()),maxi=float(s2.max()),
        sous=int(bad_in.sum()),flotte=int(bad_fl.sum()),
        ex_sous=np.round(hq[bad_in][np.argsort(s2[bad_in])][:4],1).tolist(), ex_fl=np.round(hq[bad_fl][np.argsort(-s2[bad_fl])][:4],1).tolist())
# angles entre faces voisines des peaux, normales
from collections import defaultdict
rep["angles"]={}
for n in peau:
    me=N[n]["o"].data
    fn=[p.normal.copy() for p in me.polygons]
    E=defaultdict(list)
    for i,p in enumerate(me.polygons):
        for e in p.edge_keys: E[e].append(i)
    ang=[]
    for e,l in E.items():
        if len(l)==2: ang.append((np.degrees(fn[l[0]].angle(fn[l[1]],0)),e))
    a=np.array([x[0] for x in ang]) if ang else np.zeros(1)
    worst=sorted(ang,reverse=True)[:5]
    M=N[n]["o"].matrix_world
    rep["angles"][n]=dict(p90=float(np.percentile(a,90)),p99=float(np.percentile(a,99)),maxi=float(a.max()),
        pires=[[round(float(w[0]),1),np.round(H(np.array([M@me.vertices[w[1][0]].co]))[0],1).tolist()] for w in worst])
# ancien
bpy.ops.wm.open_mainfile(filepath=OLD); O=lire()
mods=("peau","vitrage","karman","immat")
on={base(n) for n,d in O.items() if d["mod"] in mods}; nn={base(n) for n,d in N.items() if d["mod"] in mods}
rep["noms_perdus"]=sorted(on-nn); rep["noms_neufs"]=sorted(nn-on)
rep["tri_mod_ancien"]={m:int(sum(len(d["t"]) for d in O.values() if d["mod"]==m)) for m in mods}
rep["tri_mod_neuf"]={m:int(sum(len(d["t"]) for d in N.values() if d["mod"]==m)) for m in mods}
json.dump(rep,open(OUT,"w"),indent=0)
print("RESULTAT",rep["tri_mod_ancien"],rep["tri_mod_neuf"]); print("RESULTAT perdus",rep["noms_perdus"]); print("RESULTAT neufs",rep["noms_neufs"])
