# sort.py : mod_porte_pilote.blend -> pieces pour vp.py ; couleurs = finitions du projet, decors = images
import bpy,sys,os,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"avion/src/fuselage"]
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); import re,json
# ETIQ : pose les decors comme a la reunion
sys.path.insert(0,T+"porte6"); import construire6, atlas as AT; from formes import repere
for o in bpy.data.objects:
    if o.type=="MESH": pass
for d in json.load(open(A[0].replace(".blend",".json"),encoding="utf-8"))["decors"]:
    o=bpy.data.objects.get(d["sur"])
    if o is None or o.get("atlas")=="C": continue
    q=AT.pose_decor(o,d,repere(d["o"],d["n"],d["x"])); q.name="ETIQUETTE_"+d["nom"].upper(); q["decor"]=d["nom"]; q["os"]=o.get("os",""); q["atlas"]="E"
src=open(T+"avion/src/fuselage/finitions.py",encoding="utf-8").read(); R=[]; vus={}
def fin(n):
    if n not in vus:
        m=re.search(r'["\']%s["\']\s*:\s*\(\(([^)]*)\),\s*([.\d]+),\s*([.\d]+)'%re.escape(n),src); vus[n]=(tuple(float(x) for x in m[1].split(","))+(1.,),float(m[2]),float(m[3])) if m else ((.6,.0,.6,1.),.6,0.)
        if not m: print("finition inconnue",n)
    return vus[n]
for o in bpy.data.objects:
    if o.type!="MESH": continue
    me=o.data; W=np.array(o.matrix_world); me.calc_loop_triangles(); t=me.loop_triangles; n=len(t)
    if not n: continue
    co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)@W[:3,:3].T+W[:3,3]; vi=np.zeros(n*3,int); t.foreach_get("vertices",vi); li=np.zeros(n*3,int); t.foreach_get("loops",li); mi=np.zeros(n,int); t.foreach_get("material_index",mi)
    N=np.zeros(len(me.loops)*3); me.corner_normals.foreach_get("vector",N); N=N.reshape(-1,3)[li]@np.linalg.inv(W[:3,:3]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; q=lambda X:np.stack([X[...,0],X[...,2],-X[...,1]],-1); P=q(co[vi]).reshape(n,3,3); N=q(N).reshape(n,3,3)
    ch=o.get("os","")
    if o.get("atlas")=="C" and not re.search("^PP6_.*_D$",o.name): continue
    if "decor" in o:
        u=np.zeros(len(me.loops)*2); me.uv_layers["DECOR"].data.foreach_get("uv",u); U=u.reshape(-1,2)[li].reshape(n,3,2)*[1,-1]+[0,1]; R.append(dict(nom="N|"+o.name,P=P,N=N,U=U,col=np.ones(4),ru=.5,cat=1,alb=A[2]+"/"+o["decor"]+".png",os=ch)); continue
    for k in np.unique(mi):
        g=mi==k; nm=me.materials[k].name if len(me.materials) else "?"; c,ru,mt=fin(nm.split(".")[0]); R.append(dict(nom="N|"+o.name+"|"+nm,P=P[g],N=N[g],col=np.array(c),ru=ru,me=mt,os=ch))
np.savez(A[1],pieces=np.array(R,object)); print("pieces",len(R),"triangles",sum(len(r["P"]) for r in R)); 
for r in R:
    if any(x in r["nom"] for x in ("HAUT","CAPOT","LIMITES","HANDLE","PRISE")): print(r["nom"],len(r["P"]),r["P"].reshape(-1,3).min(0).round(3),r["P"].reshape(-1,3).max(0).round(3))
