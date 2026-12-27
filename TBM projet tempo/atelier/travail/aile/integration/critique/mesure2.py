# -*- coding: utf-8 -*-
import bpy,sys,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def V(n):
    o=bpy.data.objects[n]; M=np.array(o.matrix_world); c=np.zeros(3*len(o.data.vertices)); o.data.vertices.foreach_get("co",c); c=c.reshape(-1,3); c=c@M[:3,:3].T+M[:3,3]; return np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
def F(n): return [tuple(p.vertices) for p in bpy.data.objects[n].data.polygons]
B={}
def bvh(n):
    if n not in B: B[n]=BVHTree.FromPolygons([tuple(p) for p in V(n)],F(n))
    return B[n]
def tir(n,o,d,m=50):
    h=bvh(n).ray_cast(Vector(o),Vector(d),m); return None if h[0] is None else (np.array(h[0]),h[2],h[3])
G=[o.name for o in bpy.data.objects if o.type=="MESH" and o.get("cote","") in ("","g")]
def premier(o,d,noms,m=50):
    r=None
    for n in noms:
        h=tir(n,o,d,m)
        if h and (r is None or h[2]<r[1]): r=(n,h[2],h[0],h[1])
    return r
print("== MARCHE : la peau passe devant la bande")
N=["AILE_MARCHE","AILE_EXTRADOS","AILE_BOUDIN_1","AILE_VIS_BOUDIN_1"]; pas=.25; S=0; T=0; P=[]; E=[]
for x in np.arange(29.9,47.2,pas):
    for a in np.arange(-144,-132,pas):
        hm=tir("AILE_MARCHE",(x,0,a),(0,-1,0)); he=tir("AILE_EXTRADOS",(x,0,a),(0,-1,0))
        if hm:
            T+=1
            if he: E.append(he[2]-hm[2])
            if he and he[2]<hm[2]: S+=1; P.append((x,a,hm[2]-he[2]))
P=np.array(P); E=np.array(E); print("points de bande %d, peau au-dessus %d = %.1f in2 ; hauteur bande-peau : mediane %.4f, min %.4f, max %.4f"%(T,S,S*pas*pas,np.median(E),E.min(),E.max()))
if len(P): print("zone x %.1f..%.1f a %.1f..%.1f, depassement max %.3f in"%(P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max(),P[:,2].max()))
print("== SPOILER au neutre : hauteur du bord arriere et du bord avant par rapport a la peau")
for x in np.arange(151,196,5):
    r=[]
    for a in np.arange(-163.5,-171,-.02):
        hs=tir("SPOILER_PLAQUE",(x,10,a),(0,-1,0)); he=tir("AILE_EXTRADOS",(x,10,a),(0,-1,0)); r.append((a,hs[0][1] if hs else None,he[0][1] if he else None))
    s=[q for q in r if q[1] is not None and (q[2] is None or q[1]>q[2]-.3)]
    if not s: print(x,"rien"); continue
    a0,a1=s[0][0],s[-1][0]
    av=[q for q in r if q[0]>a0 and q[2] is not None]; ar=[q for q in r if q[0]<a1 and q[2] is not None]
    pav=av[-1] if av else None; par=ar[0] if ar else None
    # peau extrapolee
    def ext(L,a):
        L=[q for q in L][:40]
        A_=np.array([[q[0],q[2]] for q in L]); c=np.polyfit(A_[:,0],A_[:,1],1); return np.polyval(c,a)
    print("x %.0f spoiler a %.2f..%.2f ; jour av %.2f, jour ar %.2f ; saillie av %+.3f, saillie ar %+.3f in"%(x,a0,a1,(pav[0]-a0) if pav else -1,(a1-par[0]) if par else -1,s[0][1]-ext(av[::-1],a0),s[-1][1]-ext(ar,a1)))
print("== JOUR AILERON dessus / dessous (in)")
for x in (204,210,216,222,228,234,238):
    for nom,d,o,av,ar in (("dessus",(0,-1,0),12,"AILE_EXTRADOS","AILERON_CORPS_G"),("dessous",(0,1,0),-15,"AILE_INTRADOS","AILERON_CORPS_G")):
        L=[]
        for a in np.arange(-158,-172,-.02):
            h1=tir(av,(x,o,a),d); h2=tir(ar,(x,o,a),d); L.append((a,h1[2] if h1 else None,h2[2] if h2 else None))
        a1=[q for q in L if q[1] is not None]; fin=a1[-1] if a1 else None
        if not fin: print(x,nom,"?"); continue
        s=[q for q in L if q[0]<fin[0] and q[2] is not None and abs(q[2]-fin[1])<.12]; print("x %d %s : peau finit a %.2f, aileron a %.2f, jour %.2f, marche %+.3f"%(x,nom,fin[0],s[0][0] if s else 0,(fin[0]-s[0][0]) if s else -1,(fin[1]-s[0][2]) if s else 0))
print("== JOUR VOLET dessous / dessus")
for x in (45,60,95,130,165,190):
    for nom,d,o,av,ar in (("dessous",(0,1,0),-40,"AILE_INTRADOS","VOLET_CORPS"),("dessus",(0,-1,0),20,"AILE_EXTRADOS","VOLET_CORPS")):
        L=[]
        for a in np.arange(-160,-190,-.03):
            h1=tir(av,(x,o,a),d); h2=tir(ar,(x,o,a),d); L.append((a,h1[2] if h1 else None,h2[2] if h2 else None))
        a1=[q for q in L if q[1] is not None]; fin=a1[-1] if a1 else None
        if not fin: print(x,nom,"?"); continue
        s=[q for q in L if q[0]<fin[0] and q[2] is not None and abs(q[2]-fin[1])<.25]; print("x %d %s : peau finit a %.2f, volet a %.2f, jour %.2f, marche %+.3f"%(x,nom,fin[0],s[0][0] if s else 0,(fin[0]-s[0][0]) if s else -1,(fin[1]-s[0][2]) if s else 0))
print("== PORTE BASSE / PORTE JAMBE vues de l'exterieur : premier objet touche (materiau)")
def mat(n,i): 
    o=bpy.data.objects[n]; s=o.material_slots; k=o.data.polygons[i].material_index; return s[k].material.name if s else "-"
for (y0,y1,aa,lab) in ((-39.8,-42.2,(-156,-160,-164,-168),"haut porte basse"),(-56,-57.2,(-155,-160,-168),"bas porte basse"),(-46.5,-48.3,(-153,-157,-162),"bas porte jambe"),(-19,-20.2,(-150,-155,-162),"haut porte jambe")):
    for a in aa:
        L=[]
        for y in np.arange(y0,y1,-.05):
            r=premier((120,y,a),(-1,0,0),["PORTE_BASSE_PANNEAU","PORTE_BASSE_JOINT","PORTE_BASSE_CAISSON","PORTE_BASSE_VIS","PORTE_JAMBE_PANNEAU","PORTE_JAMBE_JOINT","PORTE_JAMBE_CAISSON","PORTE_JAMBE_DOUBLEUR"],60)
            t=(r[0]+":"+mat(r[0],r[3])) if r else "vide"
            if not L or L[-1][0]!=t: L.append([t,y,y])
            L[-1][2]=y
        print(lab,"a",a," | ".join("%s %.2f..%.2f"%tuple(q) for q in L))
