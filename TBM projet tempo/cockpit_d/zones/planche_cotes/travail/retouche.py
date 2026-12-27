# -*- coding: utf-8 -*-
"""retouche.py : reporte dans monte.blend deux corrections deja faites dans src/ (rebord des socles, passage de la tige), sans changer les coordonnees de texture."""
import sys, os, math
Z="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/"; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); sys.dont_write_bytecode=True
import bpy, bmesh, numpy as np
from mathutils import Vector
import repere as R
bpy.ops.wm.open_mainfile(filepath=Z+"travail/monte.blend",load_ui=False); a,b=np.load(Z+"travail/av.npz"),np.load(Z+"travail/ap.npz")
for nom,k in (("GAU_033_FIXE","frein"),("DRO_006_FIXE","statique")):
    me=bpy.data.objects[nom].data; mm=np.array([v.co[:] for v in me.vertices])*1000; D=np.linalg.norm(mm[:,None]-a[k][None],axis=2); j=D.argmin(1); print(nom,len(mm),"ecart d'appariement max",D.min(1).max()); assert D.min(1).max()<.01
    for v,i in zip(me.vertices,j): v.co=Vector((b[k][i]*.001).tolist())
    me.update()
o=bpy.data.objects["PLC_NOIR_BAS"]; B=R.PLANS["bas"]; M=o.matrix_world; uvn=lambda p: B.uv(R.blender_vers_h(np.array([M@p])))[0]
bm=bmesh.new(); bm.from_mesh(o.data); n0=len(bm.faces); c=(316.6,-41.97); r=6.6
Mi=M.inverted(); loc=lambda u,v: Mi@Vector(R.h_vers_blender(np.array(B.p(u,v,-3.5))).reshape(-1).tolist())
nor=[math.radians(22.5*(2*i)) for i in range(8)]
def dans(f,m=0.0):
    q=[uvn(x.co) for x in f.verts]; 
    if any(abs(x[2]+3.5)>.05 for x in q): return False
    P=[(x[0],x[1]) for x in q]
    for t in nor:
        if min((x-c[0])*math.cos(t)+(y-c[1])*math.sin(t) for x,y in P)>r*math.cos(math.radians(22.5))-1e-3+m: return False
    for (x0,y0),(x1,y1) in zip(P,P[1:]+P[:1]):      # face entierement d'un cote de l'octogone
        nx,ny=-(y1-y0),x1-x0; l=math.hypot(nx,ny) or 1; s=(c[0]-x0)*nx/l+(c[1]-y0)*ny/l
        if s<-r-m: return False
    return True
for t in nor:
    d=r*math.cos(math.radians(22.5)); p0=loc(c[0]+d*math.cos(t),c[1]+d*math.sin(t)); p1=loc(c[0]+(d+1)*math.cos(t),c[1]+(d+1)*math.sin(t)); F=[f for f in bm.faces if dans(f)]; g=list({e for f in F for e in f.edges})+list({v for f in F for v in f.verts})+F
    bmesh.ops.bisect_plane(bm,geom=g,plane_co=p0,plane_no=(p1-p0).normalized(),dist=1e-7)
def centre(f): x=np.mean([uvn(v.co) for v in f.verts],0); return abs(x[2]+3.5)<.05 and all((x[0]-c[0])*math.cos(t)+(x[1]-c[1])*math.sin(t)<r*math.cos(math.radians(22.5)) for t in nor)
D=[f for f in bm.faces if centre(f)]; A=sum(f.calc_area() for f in D)*1e6; bmesh.ops.delete(bm,geom=D,context="FACES"); print("ote",len(D),"faces, aire mm2 %.1f (attendu %.1f)"%(A,2*math.sqrt(2)*r*r)); assert abs(A-2*math.sqrt(2)*r*r)<1
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); print("faces",n0,"->",len(bm.faces),"nulles",sum(f.calc_area()<1e-10 for f in bm.faces)); bm.to_mesh(o.data); bm.free(); o.data.update()
f=Z+"travail/monte.blend"; bpy.ops.wm.save_as_mainfile(filepath=f+".neuf",copy=True,check_existing=False); os.replace(f+".neuf",f); print("monte.blend retouche",flush=True)
