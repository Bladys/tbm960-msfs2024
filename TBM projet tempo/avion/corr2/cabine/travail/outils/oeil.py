# blender : vue de l'interieur par lancer de rayons, faces de dos non dessinees comme dans le simulateur ; vert vif = appret de la peau, magenta = face de dos rencontree d'abord, bleu = dehors
import sys, bpy, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); OUT=A[1]; IN=.0254; VV,TT,OO,MM,o=[],[],[],[],0; noms=[]; mats=[]; col=[]
for ob in bpy.context.scene.objects:
    if ob.type!="MESH": continue
    m=ob.data; ms=[x.name if x else "" for x in m.materials]; m.calc_loop_triangles(); V=np.zeros(3*len(m.vertices)); m.vertices.foreach_get("co",V); V=V.reshape(-1,3); M=np.array(ob.matrix_world); V=(V@M[:3,:3].T+M[:3,3])/IN; V=V[:,[0,2,1]]*[1,1,-1]; T=np.zeros(3*len(m.loop_triangles),int); m.loop_triangles.foreach_get("vertices",T); T=T.reshape(-1,3); mi=np.zeros(len(m.loop_triangles),int); m.loop_triangles.foreach_get("material_index",mi)
    k=[]
    for x in ms:
        if x not in mats:
            mats.append(x); c=(.5,.5,.5); q=bpy.data.materials.get(x)
            if q: c=tuple(q.diffuse_color[:3])
            if q and q.node_tree:
                for n in q.node_tree.nodes:
                    if n.type=="BSDF_PRINCIPLED": c=tuple(n.inputs["Base Color"].default_value[:3])
            col.append(c)
        k.append(mats.index(x))
    k=np.array(k or [0]); mm=k[np.clip(mi,0,len(k)-1)]; vit=np.array([("vitre" in mats[i] or "transp" in mats[i] or mats[i].startswith("verre")) for i in mm]); T,mm=T[~vit],mm[~vit]; VV.append(V); TT.append(T+o); OO+= [len(noms)]*len(T); MM.append(mm); noms.append(ob.name); o+=len(V)
V=np.concatenate(VV); T=np.concatenate(TT); MM=np.concatenate(MM); OO=np.array(OO); B=BVHTree.FromPolygons(V.tolist(),T.tolist()); N=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; col=np.array(col); print("scene",len(T),"triangles")
from collections import Counter
for spec in A[2:]:
    q=dict(s.split("=") for s in spec.split("/")); e=np.array([float(x) for x in q["oeil"].split(",")]); c=np.array([float(x) for x in q["vers"].split(",")]); W=int(q.get("w",700)); H=int(W*float(q.get("r",.7))); fo=.5*W/math.tan(math.radians(float(q.get("champ",70)))/2); f=(c-e)/np.linalg.norm(c-e); r=np.cross(f,[0,1.0,0]); r/=np.linalg.norm(r); u=np.cross(r,f); im=np.zeros((H,W,3)); ev=Vector(e.tolist()); cv,cd,cc=Counter(),Counter(),0; pv={}
    for y in range(H):
        for x in range(W):
            d=f+(x+.5-W/2)/fo*r-(y+.5-H/2)/fo*u; d/=np.linalg.norm(d); dv=Vector(d.tolist()); t=.05; dos=None; hit=None
            for _ in range(12):
                p,n,j,l=B.ray_cast(ev+dv*t,dv,600)
                if p is None: break
                t+=l+2e-4
                if N[j]@d<0: hit=j; break
                if dos is None: dos=j; td=t
            if hit is None: im[y,x]=(.55,.72,.95); cc+=1
            else:
                g=.25+.75*abs(N[hit]@d); b=col[MM[hit]]; im[y,x]=(np.maximum(b,.035)**.45)*g
                if mats[MM[hit]].startswith("primaire_vert"): im[y,x]=(.1,1,.1); cv[noms[OO[hit]]]+=1; pv.setdefault(noms[OO[hit]],[]).append(e+d*t)
            if dos is not None and (hit is None or t-td>.02): im[y,x]=.35*im[y,x]+.65*np.array((1,0,1)); cd[noms[OO[dos]]]+=1
    I=bpy.data.images.new("x",W,H); a=np.ones((H,W,4),np.float32); a[...,:3]=np.clip(im[::-1],0,1); I.colorspace_settings.name="Non-Color"; I.pixels.foreach_set(a.ravel()); I.filepath_raw=OUT+"/"+q["nom"]+".png"; I.file_format="PNG"; I.save()
    print("VUE",q["nom"],W*H,"px ; vert",dict(cv.most_common(6)),"; dos",dict(cd.most_common(8)),"; dehors",cc)
    for k,L in pv.items(): L=np.array(L); print("    vert",k,len(L),np.round(L.min(0),1),np.round(L.max(0),1))
