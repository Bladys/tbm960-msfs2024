# -*- coding: utf-8 -*-
import bpy,sys,math,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; CAM=json.load(open(A[1],encoding="utf8"))
def V(n):
    o=bpy.data.objects[n]; M=np.array(o.matrix_world); c=np.zeros(3*len(o.data.vertices)); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3); c=c@M[:3,:3].T+M[:3,3]; return np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
def F(n): return [tuple(p.vertices) for p in bpy.data.objects[n].data.polygons]
B={}
def bvh(n):
    if n not in B: B[n]=BVHTree.FromPolygons([tuple(p) for p in V(n)],F(n))
    return B[n]
def tir(n,o,d,m=60):
    h=bvh(n).ray_cast(Vector(o),Vector(d),m); return None if h[0] is None else (np.array(h[0]),h[2],h[3])
def proj(cam,P):
    c=CAM[cam]; R=np.array(c["R"],float); p=R@(np.asarray(P,float)-np.array(c["pos"],float)); return np.array([c["cx"]+c["f"]*p[0]/p[2],c["cy"]+c["f"]*p[1]/p[2]])
print("== camera DGA : px par pouce")
for x,a in ((172,-168.5),(205,-166.5),(215,-166.1),(160,-179),(190,-168.0)):
    h=tir("AILE_EXTRADOS",(x,20,a+1),(0,-1,0)); y=h[0][1] if h else 0; P=np.array([x,y,a]); p=proj("dga",P)
    print("x %.0f a %.1f y %.2f px (%.0f,%.0f) : dx %s dy(vertical) %s da(corde) %s"%(x,a,y,p[0],p[1],np.round(proj("dga",P+[1,0,0])-p,2),np.round(proj("dga",P+[0,1,0])-p,2),np.round(proj("dga",P+[0,0,1])-p,2)))
print("== PORTES : contour exterieur (aretes vives > 45 deg cote exterieur)")
def contour(n,cote=1):
    me=bpy.data.objects[n].data; v=V(n); ar={}
    fn=[]
    for f in me.polygons:
        P=v[list(f.vertices)]; k=np.zeros(3)
        for i in range(1,len(P)-1): k+=np.cross(P[i]-P[0],P[i+1]-P[0])
        fn.append(k/(np.linalg.norm(k)+1e-12))
        for i in range(len(f.vertices)):
            e=tuple(sorted((f.vertices[i],f.vertices[(i+1)%len(f.vertices)]))); ar.setdefault(e,[]).append(f.index)
    E=[]
    for e,L in ar.items():
        ex=[abs(fn[i][0])>.7 and fn[i][0]*cote>0 for i in L]
        if len(L)==2 and ex[0]!=ex[1]: E.append(e)
        if len(L)==1 and ex[0]: E.append(e)
    adj={}
    for a,b in E: adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    vus=set(); R=[]
    for s in adj:
        if s in vus: continue
        L=[s]; vus.add(s); c=s
        while True:
            w=[j for j in adj[c] if j not in vus]
            if not w: break
            c=w[0]; vus.add(c); L.append(c)
        R.append(v[L])
    return sorted(R,key=len,reverse=True)
for n in ("PORTE_JAMBE_PANNEAU","PORTE_BASSE_PANNEAU"):
    for P in contour(n)[:1]:
        Q=P[:,[2,1]]; N=len(Q); L=[]
        for i in range(N):
            a,b,c=Q[i-1],Q[i],Q[(i+1)%N]; u,w=b-a,c-b
            if np.linalg.norm(u)<1e-3 or np.linalg.norm(w)<1e-3: continue
            g=math.degrees(math.acos(max(-1,min(1,float(u@w/np.linalg.norm(u)/np.linalg.norm(w)))))); L.append((g,b,np.linalg.norm(u),np.linalg.norm(w)))
        print(n,"sommets du contour",N," angles>6deg :"," ".join("%.0f(a%.1f,y%.1f;%.1f)"%(g,b[0],b[1],l1) for g,b,l1,l2 in L if g>6))
print("== joint noir de la porte basse : debord vers l'exterieur")
for a in (-168.0,-167.0,-166.0,-164.0,-156.0,-153.0):
    r=[]
    for y in (-40.6,-40.7,-40.8,-40.9,-41.0,-41.2):
        hp=tir("PORTE_BASSE_PANNEAU",(100,y,a),(-1,0,0)); hj=tir("PORTE_BASSE_JOINT",(100,y,a),(-1,0,0)); r.append("y%.1f panneau %s joint %s"%(y,"%.3f"%hp[0][0] if hp else "-","%.3f"%hj[0][0] if hj else "-"))
    print("a",a," | ".join(r))
print("== vis de la porte basse : saillie hors du panneau")
v=V("PORTE_BASSE_VIS"); me=bpy.data.objects["PORTE_BASSE_VIS"].data
comp=list(range(len(v)))
def tr(i):
    while comp[i]!=i: comp[i]=comp[comp[i]]; i=comp[i]
    return i
for f in me.polygons:
    for i in f.vertices[1:]: comp[tr(i)]=tr(f.vertices[0])
G={}
for i in range(len(v)): G.setdefault(tr(i),[]).append(i)
for g in list(G.values()):
    P=v[g]; c=P.mean(0); h=tir("PORTE_BASSE_PANNEAU",(100,c[1],c[2]),(-1,0,0)); hs=[tir("PORTE_BASSE_PANNEAU",(100,p[1],p[2]),(-1,0,0)) for p in P]; sa=[p[0]-q[0][0] for p,q in zip(P,hs) if q]
    print("vis centre y %.2f a %.2f, diam %.2f, saillie min %.3f max %.3f (%d sommets)"%(c[1],c[2],np.ptp(P[:,1]),min(sa),max(sa),len(P)))
print("== GLACE / CADRE : contour de l'ouverture")
def bords(n):
    me=bpy.data.objects[n].data; v=V(n); ar={}
    for f in me.polygons:
        for i in range(len(f.vertices)):
            e=tuple(sorted((f.vertices[i],f.vertices[(i+1)%len(f.vertices)]))); ar[e]=ar.get(e,0)+1
    E=[e for e,k in ar.items() if k==1]; adj={}
    for a,b in E: adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    vus=set(); R=[]
    for s in adj:
        if s in vus: continue
        L=[s]; vus.add(s); c=s
        while True:
            w=[j for j in adj[c] if j not in vus]
            if not w: break
            c=w[0]; vus.add(c); L.append(c)
        R.append(v[L])
    return sorted(R,key=len,reverse=True)
for n in ("SAUMON_GLACE",):
    for P in bords(n)[:2]:
        N=len(P); L=[]
        for i in range(N):
            a,b,c=P[i-1],P[i],P[(i+1)%N]; u,w=b-a,c-b
            if np.linalg.norm(u)<1e-3 or np.linalg.norm(w)<1e-3: continue
            g=math.degrees(math.acos(max(-1,min(1,float(u@w/np.linalg.norm(u)/np.linalg.norm(w)))))); L.append((g,b,np.linalg.norm(u)))
        print(n,"bord",N,"sommets, angles>14 :"," ".join("%.0f(x%.1f,y%.1f,a%.1f;%.2f)"%(g,b[0],b[1],b[2],l) for g,b,l in L if g>14))
    m=bpy.data.objects[n].material_slots
    for s in m:
        k=s.material; print("materiau",k.name,{i.name:(list(i.default_value) if hasattr(i.default_value,"__len__") else round(i.default_value,3)) for q in k.node_tree.nodes if q.type=="BSDF_PRINCIPLED" for i in q.inputs if i.name in ("Base Color","Metallic","Roughness","IOR","Alpha","Transmission Weight","Specular IOR Level","Coat Weight")})
print("== rectangle noir sous le spoiler (aileron 15) : SPOILER_PLAQUE vers x 172")
v=V("SPOILER_PLAQUE"); s=(v[:,0]>169)&(v[:,0]<175); print(np.round(v[s],2).tolist()[:24])
print("== VISSERIE : segments")
for n in ("AILE_VIS_BOUDIN_1","AILE_PLAQUES","AILE_PLAQUES_VIS","EQ_PURGE_EXT","SAUMON_VIS_COUPELLES","MVOLET_VIS_E","EQ_RADOME_VIS","EQ_BOUCHON_ANNEAU"):
    o=bpy.data.objects[n]; f=[len(p.vertices) for p in o.data.polygons]; print(n,"n-gones max",max(f),"faces",len(f),"mats",[s.material.name for s in o.material_slots])
