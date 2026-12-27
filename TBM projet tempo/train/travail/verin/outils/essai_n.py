import sys
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src")
import bpy, numpy as np, math
import pieces_train_verin as P, atlas as AT
IN=.0254
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
I=np.linalg.inv(P.MP); h=lambda v: np.array([v[0],v[2],-v[1]])/IN; c=np.array([P.XT-.04,1.80]); vb,vh=P.VT+P.RA-.02,P.VT+P.RA+.15
def voir(o,t):
    me=o.data; n=0; print("--",t,"attr",[(a.name,a.domain,a.data_type) for a in me.attributes if "normal" in a.name or "sharp" in a.name], "custom", me.has_custom_normals)
    for p in me.polygons:
        q=[I[:3,:3]@h(me.vertices[i].co)+I[:3,3] for i in p.vertices]
        if all(abs(np.hypot(a[0]-c[0],a[2]-c[1])-.6)<.03 and vb-.1<a[1]<vh+.1 for a in q):
            nn=I[:3,:3]@np.array([p.normal[0],p.normal[2],-p.normal[1]]); N=[I[:3,:3]@np.array([me.corner_normals[l].vector[0],me.corner_normals[l].vector[2],-me.corner_normals[l].vector[1]]) for l in p.loop_indices]
            sh=[bool(me.edges[me.loops[l].edge_index].use_edge_sharp) for l in p.loop_indices]; print("  face",np.round(nn,2),"coins",[tuple(float(x) for x in np.round(m,2)) for m in N],"vives",sh); n+=1
            if n>4: break
soin=[]
o=P.usine(P.platine(), (-.32, P.VT - .42, -.64), (P.XE + .05, .66, 4.28), "essai", 600, P.GRIS, P.MP, .045, cote=1, soin=soin, plan=0, trous=P.trous_platine())
voir(o,"apres coule"); o.data.set_sharp_from_angle(angle=math.radians(38)); voir(o,"apres sharp"); AT.normales_ponderees(o); voir(o,"apres ponderees")
o2=P.reunit("x",o,P.rond(0,1,1,8,P.GRIS)); voir(o2,"apres reunion")
print("=========== aretes")
o=P.usine(P.platine(), (-.32, P.VT - .42, -.64), (P.XE + .05, .66, 4.28), "essai2", 600, P.GRIS, P.MP, .045, cote=1, soin=soin, plan=0, trous=P.trous_platine()); me=o.data
def angles(me):
    E={}
    for p in me.polygons:
        for l in p.loop_indices: E.setdefault(me.loops[l].edge_index,[]).append(p.index)
    return E
E=angles(me); me.set_sharp_from_angle(angle=math.radians(38)); n=[0,0,0,0]
for e,f in E.items():
    a=math.degrees(me.polygons[f[0]].normal.angle(me.polygons[f[1]].normal)) if len(f)==2 else 999; s=me.edges[e].use_edge_sharp; n[(a>38)*2+s]+=1
    if (a>38)!=s and n[(a>38)*2+s]<6: print("angle %.1f vive %s"%(a,s), "aires", [round(me.polygons[i].area/IN**2,4) for i in f])
print("plat/non vive %d, plat/vive %d, angle/non vive %d, angle/vive %d"%tuple(n))
me2=bpy.data.meshes.new("copie"); me2.from_pydata([v.co[:] for v in me.vertices],[],[p.vertices[:] for p in me.polygons]); me2.update(); E=angles(me2); me2.set_sharp_from_angle(angle=math.radians(38)); n=[0,0,0,0]
for e,f in E.items():
    a=math.degrees(me2.polygons[f[0]].normal.angle(me2.polygons[f[1]].normal)) if len(f)==2 else 999; s=me2.edges[e].use_edge_sharp; n[(a>38)*2+s]+=1
print("copie neuve : plat/non vive %d, plat/vive %d, angle/non vive %d, angle/vive %d"%tuple(n))
print("=========== remede")
def compte(me,t):
    E=angles(me); n=[0,0,0,0]
    for e,f in E.items():
        a=math.degrees(me.polygons[f[0]].normal.angle(me.polygons[f[1]].normal)) if len(f)==2 else 999; n[(a>38)*2+me.edges[e].use_edge_sharp]+=1
    print(t,"plat/non vive %d, plat/vive %d, angle/non vive %d, angle/vive %d"%tuple(n))
for quoi in (("custom_normal",),("sharp_edge",),("custom_normal","sharp_edge")):
    m3=me.copy()
    for a in quoi:
        if a in m3.attributes: m3.attributes.remove(m3.attributes[a])
    m3.update(); m3.set_sharp_from_angle(angle=math.radians(38)); compte(m3,"sans %s :"%"+".join(quoi))
