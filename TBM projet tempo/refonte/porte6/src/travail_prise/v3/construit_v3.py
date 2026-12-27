# bl construit_v3.py : porte_essai.py, sortie dans v3/ctl (ne touche pas sortie/), etiquette decollee
import glob as _g; _T="H:/TBM 980/TBM 960/TBM projet tempo/"; _v=_g.glob
_g.glob=lambda p,**k: _v(p,**k) or _v(_T+"refonte/porte6/sortie/decors/"+p.rsplit("/",1)[-1])
# bl porte_essai.py : construit pieces(), refait les controles d'entree de construire_fus, enregistre sortie/pieces6_porte.blend, ecrit les mailles pour les images et les mesures
import sys, time; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]
import bpy, numpy as np, pickle
import pieces6_porte as M, pieces_fus_porte_pilote as PO, finitions, jeux_fus as JF, mouvement_fus as MF, geo
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
t=time.time(); L=M.pieces(); print("pieces", len(L), "en %.0f s"%(time.time()-t)); noms=[d["nom"] for d in L]; assert len(set(noms))==len(noms),"noms en double"; R=[]; tot={}
G=set(getattr(MF,"GROUPES",{}))
for d in L:
    p=d["p"]
    if hasattr(p,"data"): o=p
    else:
        me=bpy.data.meshes.new(d["nom"]); V=np.asarray(p.v,float); me.from_pydata(np.c_[V[:,0],-V[:,2],V[:,1]].__mul__(.0254).tolist(),[],[list(map(int,f)) for f in p.f]); fins=[str(x) for x in getattr(p,"m",getattr(p,"fin",[]))] ; o=bpy.data.objects.new(d["nom"],me); bpy.context.scene.collection.objects.link(o)
        ms=sorted(set(fins)) or ["?"]
        for n in ms: me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
        if len(fins)==len(me.polygons): me.polygons.foreach_set("material_index",[ms.index(x) for x in fins])
        me.update()
    o.name=d["nom"]; o["groupe"]=d["os_"]; me=o.data; me.calc_loop_triangles(); n=len(me.loop_triangles); tot[d["os_"]]=tot.get(d["os_"],0)+n
    bad=[m.name for m in me.materials if m.name.split(".")[0] not in finitions.F]; at=d.get("atlas"); de=d.get("detail")
    e=[]
    if G and d["os_"] not in G: e.append("groupe inconnu "+d["os_"])
    if bad: e.append("finitions inconnues %s"%bad)
    if de and de not in JF.DETAILS: e.append("detail "+de)
    if de and at not in JF.JEUX: e.append("atlas %s sans jeu"%at)
    if not de and at not in JF.JEUX and at not in "VLEIJRUMXHN": e.append("atlas %s"%at)
    k=np.zeros(len(me.loops)*3); me.corner_normals.foreach_get("vector",k); k=k.reshape(-1,3); v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); tl=np.array([x.loops for x in me.loop_triangles]); tv=np.array([x.vertices for x in me.loop_triangles]); tm=np.array([me.materials[x.material_index].name.split(".")[0] for x in me.loop_triangles])
    sw=lambda a: np.c_[a[:,0],a[:,2],-a[:,1]]
    R.append((d["nom"],d["os_"],sw(v)/.0254,sw(k),tl,tv,tm)); print("%-20s %-14s %-2s %-10s %6d tri  %s"%(d["nom"],d["os_"],at,de or "-",n,"; ".join(e) or "ok"))
print("total par groupe",tot,"| total",sum(tot.values())); print("decors",[(x["nom"],x["sur"]) for x in M.DECORS]); print("decor sur piece absente",[x["nom"] for x in M.DECORS if x["sur"] not in noms])
C=getattr(finitions,"F"); col={}
for m in bpy.data.materials:
    f=C.get(m.name.split(".")[0])
    if f:
        c=None
        for x in (f if isinstance(f,(tuple,list)) else f.values()):
            if isinstance(x,(tuple,list)) and len(x)>=3: c=x[:3]; break
        if c is None and isinstance(f,(tuple,list)): c=f[:3]
        try: col[m.name.split(".")[0]]=tuple(float(q) for q in c); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*col[m.name.split(".")[0]],1); b.inputs["Roughness"].default_value=.7; m.diffuse_color=(*col[m.name.split(".")[0]],1)
        except Exception as x: print("couleur",m.name,f)
import atlas as AT, glob, os
for d in M.DECORS:
    z=np.array(d["n"],float); z/=np.linalg.norm(z); x=np.array(d["x"],float); x-=(x@z)*z; x/=np.linalg.norm(x); Mx=np.eye(4); Mx[:3,0],Mx[:3,1],Mx[:3,2],Mx[:3,3]=x,np.cross(z,x),z,d["o"]
    q=AT.pose_decor(bpy.data.objects[d["sur"]],d,Mx); q.name="ETIQUETTE_"+d["nom"].upper(); print("inscription",q.name,len(q.data.polygons),"faces",[m.name for m in q.data.materials],[u.name for u in q.data.uv_layers])
    if q.name not in bpy.context.scene.collection.objects and not q.users_collection: bpy.context.scene.collection.objects.link(q)
    g=glob.glob(T+"refonte/avion/**/decors/"+d["nom"]+".png",recursive=True)
    for m in q.data.materials:
        m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
        if g: t=m.node_tree.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(g[0]); t.image.pack(); u=m.node_tree.nodes.new("ShaderNodeUVMap"); u.uv_map="DECOR"; m.node_tree.links.new(u.outputs[0],t.inputs[0]); m.node_tree.links.new(t.outputs[0],b.inputs["Base Color"]); m.node_tree.links.new(t.outputs["Alpha"],b.inputs["Alpha"])
pickle.dump((R,col,[{k:v for k,v in x.items()} for x in M.DECORS]),open(T+"refonte/porte6/src/travail_prise/v3/blend.pkl","wb"))
e_=bpy.data.objects['ETIQUETTE_PP_ETIQUETTE_PRISE']; e_.name='PP_ETIQUETTE_PRISE'; e_['groupe']='PORTE_PILOTE'; import pieces6_prise as PR; bpy.context.view_layer.update(); PR.decolle(e_,bpy.data.objects['PP_GARNITURE_HAUT'])
bpy.ops.wm.save_as_mainfile(filepath=T+"refonte/porte6/src/travail_prise/v3/ctl/gele_pieces6_porte.blend",compress=True); print("enregistre")
