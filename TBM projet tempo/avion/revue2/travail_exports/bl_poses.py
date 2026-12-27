import bpy,sys,json,numpy as np,time
A=sys.argv[sys.argv.index('--')+1:]
OUT=A[1];T0=time.time()
bpy.ops.wm.open_mainfile(filepath=A[0])
sc=bpy.context.scene
C=bpy.data.objects.get('COMMANDES')
props={k:C[k] for k in C.keys() if isinstance(C[k],(int,float))}
print('PROPS',props,'image',sc.frame_current,[c.name for c in bpy.data.collections][:60],flush=True)
objs=[o for o in sc.objects if o.type=='MESH']
info=[]
vl=bpy.context.view_layer
for o in objs:
    par=[];p=o.parent
    while p: par.append(p.name);p=p.parent
    info.append(dict(nom=o.name,col=[c.name for c in o.users_collection],parents=par,mats=[s.material.name if s.material else None for s in o.material_slots],hr=o.hide_render,hv=o.hide_viewport,vis=o.visible_get(),npoly=len(o.data.polygons),aire=0))
json.dump(dict(props=props,frame=sc.frame_current,objs=info),open(OUT+'/bl_objets.json','w'),indent=0)
rs=np.random.RandomState(1)
def pose(d,frame=None):
    for k,v in d.items():
        if k in C.keys(): C[k]=type(C[k])(v)
    C.update_tag()
    if frame is not None: sc.frame_set(frame)
    else: sc.frame_set(sc.frame_current)
    vl.update()
def prendre(nom,NB=60):
    dg=bpy.context.evaluated_depsgraph_get();P=[];K=[];NN=[]
    for k,o in enumerate(objs):
        e=o.evaluated_get(dg)
        try: me=e.to_mesh()
        except Exception as x: continue
        if me is None or len(me.polygons)==0: e.to_mesh_clear();continue
        me.calc_loop_triangles();nt=len(me.loop_triangles)
        t=np.empty(nt*3,np.int32);me.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3)
        v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float)
        M=np.array(o.evaluated_get(dg).matrix_world);v=v@M[:3,:3].T+M[:3,3]
        a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]];cr=np.cross(b-a,c-a);ar=np.linalg.norm(cr,axis=1)
        if ar.sum()<=0: e.to_mesh_clear();continue
        info[k]['aire']=float(ar.sum()/2)
        n=int(min(400,max(NB,ar.sum()/2*150)));i=rs.choice(nt,n,p=ar/ar.sum());r=rs.rand(n,2);s=np.sqrt(r[:,:1]);r2=r[:,1:]
        P.append((1-s)*a[i]+s*(1-r2)*b[i]+s*r2*c[i]);NN.append(cr[i]/np.maximum(ar[i][:,None],1e-12));K.append(np.full(n,k));e.to_mesh_clear()
    np.savez_compressed(OUT+'/bl_%s.npz'%nom,P=np.concatenate(P).astype(np.float32),N=np.concatenate(NN).astype(np.float32),K=np.concatenate(K));print(nom,sum(map(len,P)),'%.0f s'%(time.time()-T0),flush=True)
PO=['PORTE_CABINE','PORTE_PILOTE','COFFRE_AVANT','PRISE_DE_PARC','ISSUE_SECOURS','PORTE_OXYGENE','PORTE_GAUCHE','PORTE_DROITE','BOUCHON_HUILE']
base=dict(props)
for v in (0,25,50,75,100):
    d=dict(base);d.update({k:v for k in PO});d.update(TRAIN=100,AMORTISSEUR=0,BRAQUAGE=0,ROTATION_ROUE=0,ROTATION_HELICE=0,DIRECTION=0,PROFONDEUR=0,COMPENSATEUR_DIRECTION=0,COMPENSATEUR_PROFONDEUR=0)
    pose(d,70);prendre('ouv%d'%v)
json.dump(dict(props=props,frame=sc.frame_current,objs=info),open(OUT+'/bl_objets.json','w'),indent=0)
for t in (0,25,50,75):
    d=dict(base);d.update({k:0 for k in PO});d.update(TRAIN=t,AMORTISSEUR=0,BRAQUAGE=0,ROTATION_ROUE=0,ROTATION_HELICE=0)
    pose(d,70);prendre('train%d'%t,40)
d=dict(base);d.update({k:0 for k in PO});d.update(TRAIN=100,AMORTISSEUR=100,BRAQUAGE=20,ROTATION_ROUE=0,ROTATION_HELICE=0,DIRECTION=20,PROFONDEUR=-10,COMPENSATEUR_DIRECTION=5,COMPENSATEUR_PROFONDEUR=5)
pose(d,4);prendre('gouv',40)
print('FIN %.0f s'%(time.time()-T0),flush=True)
