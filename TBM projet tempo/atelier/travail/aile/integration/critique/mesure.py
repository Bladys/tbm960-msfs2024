# -*- coding: utf-8 -*-
"""mesures de la critique : facettes des sections, epaisseurs, marche, spoiler, jours"""
import bpy,sys,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def V(n):
    o=bpy.data.objects[n]; M=np.array(o.matrix_world); c=np.zeros(3*len(o.data.vertices)); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3); c=c@M[:3,:3].T+M[:3,3]; return np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
def F(n): return [tuple(p.vertices) for p in bpy.data.objects[n].data.polygons]
def coupe(n,axe,val):
    """segments de la coupe du maillage par le plan axe=val, chaines en polylignes"""
    v=V(n); segs=[]
    for f in F(n):
        P=[]
        for i in range(len(f)):
            p,q=v[f[i]],v[f[(i+1)%len(f)]]; d0,d1=p[axe]-val,q[axe]-val
            if (d0>0)!=(d1>0): t=d0/(d0-d1); P.append(p+(q-p)*t)
        if len(P)>=2: segs.append((P[0],P[1]))
    return segs
def chaine(segs,tol=2e-3):
    pts=[]; idx={}
    def k(p):
        for i,q in enumerate(pts):
            if np.linalg.norm(p-q)<tol: return i
        pts.append(p); return len(pts)-1
    E=[(k(a),k(b)) for a,b in segs]; E=[e for e in E if e[0]!=e[1]]; adj={}
    for a,b in E: adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    vus=set(); R=[]
    for s in sorted(adj,key=lambda i:len(adj[i])):
        if s in vus: continue
        L=[s]; vus.add(s); c=s
        while True:
            n=[j for j in adj[c] if j not in vus]
            if not n: break
            c=n[0]; vus.add(c); L.append(c)
        ferme=len(L)>2 and L[0] in adj[L[-1]]; R.append((np.array([pts[i] for i in L]),ferme))
    return R
def angles(P,ferme,axes):
    Q=P[:,axes]
    # fond les sommets alignes
    out=[]; n=len(Q)
    for i in range(n if ferme else n-2):
        a,b,c=Q[i%n],Q[(i+1)%n],Q[(i+2)%n]; u,w=b-a,c-b
        if np.linalg.norm(u)<1e-4 or np.linalg.norm(w)<1e-4: continue
        g=math.degrees(math.acos(max(-1,min(1,float(u@w/np.linalg.norm(u)/np.linalg.norm(w)))))); out.append((g,(i+1)%n,np.linalg.norm(u),np.linalg.norm(w)))
    return out
print("== CARENAGES : sections a a=cst")
for n,vals in (("MVOLET_CARENAGE_MOBILE_I",(-184,-188,-192)),("MVOLET_CARENAGE_MOBILE_C",(-178,-182,-186)),("MVOLET_CARENAGE_MOBILE_E",(-172,-175,-178)),("MVOLET_CARENAGE_FIXE_I",(-168,-173,-178)),("MVOLET_CARENAGE_FIXE_C",(-165,-169,-173)),("MVOLET_CARENAGE_FIXE_E",(-160,-164,-168))):
    for a in vals:
        for P,fe in chaine(coupe(n,2,a)):
            if len(P)<6: continue
            g=angles(P,fe,[0,1]); L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); G=sorted([x for x in g if x[0]>3],reverse=True)
            # epaisseur : pour un tube ferme, distance minimale entre brins opposes
            print("%-26s a %7.1f  pts %3d ferme %d  tour %5.1f in  angles>3deg %2d : %s"%(n,a,len(P),fe,L,len(G)," ".join("%.0f"%x[0] for x in G[:14])))
print("== RADOME sections")
for a in (-128,-122,-118,-115):
    for P,fe in chaine(coupe("EQ_RADOME",2,a)):
        if len(P)<6: continue
        g=[x[0] for x in angles(P,fe,[0,1])]; print("a %6.1f pts %d ferme %d angle moyen %.1f max %.1f, segment %.2f in"%(a,len(P),fe,np.mean(g),max(g),np.linalg.norm(np.diff(P,axis=0),axis=1).mean()))
for x in (178,):
    for P,fe in chaine(coupe("EQ_RADOME",0,x)):
        if len(P)<6: continue
        g=angles(P,fe,[2,1]); print("profil x=178 pts %d ferme %d : %s"%(len(P),fe," ".join("(a%.1f y%.1f %.0f)"%(P[i][2],P[i][1],q) for q,i,_,_ in g if q>4)))
print("== RADAR CORPS / QUEUE sections")
for n,a in (("EQ_RADAR_CORPS",-138),("EQ_RADAR_QUEUE",-148),("EQ_RADAR_COLLIER",-136)):
    for P,fe in chaine(coupe(n,2,a)):
        if len(P)<6: continue
        g=[x[0] for x in angles(P,fe,[0,1])]; print(n,a,"pts",len(P),"ferme",fe,"moy %.1f max %.1f"%(np.mean(g),max(g)))
print("== PNEU silhouette (x=76.4) et section")
for P,fe in chaine(coupe("ROUEP_PNEU",0,76.4)):
    if len(P)<6: continue
    g=[x[0] for x in angles(P,fe,[2,1])]; r=np.hypot(P[:,2].mean()-P[:,2],P[:,1].mean()-P[:,1]); print("pts",len(P),"ferme",fe,"rayon %.2f moy angle %.1f max %.1f fleche %.3f in"%(r.max(),np.mean(g),max(g),r.max()*(1-math.cos(math.radians(max(g))/2))))
print("== JANTE silhouette")
for n in ("ROUEP_JANTE_INT",):
    v=V(n); r=np.hypot(v[:,1]+51.08,v[:,2]+161.08); print(n,"r max %.2f"%r.max(),"sommets au rayon max",int((r>r.max()-.02).sum()))
