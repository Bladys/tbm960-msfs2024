# bl cab_grain.py : cote reelle (mm) d'un carreau du grain GARNITURE, comme l'exporteur la calcule (fuselage : finaliser_fus + msfs.detaille ; poste : socle/assemble.grain_de + grains.echelle)
import bpy, json, sys, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; CF=json.load(open(T+"refonte/avion/src/fuselage/details.json"))["GARNITURE"]["cote_mm"]; import glob
CC=[(f,json.load(open(f))["GARNITURE"]["cote_mm"]) for f in glob.glob(T+"cockpit_d/**/details.json",recursive=True)]; print("cote_mm fuselage",CF,"poste",CC)
def lis(o):
    me=o.data; me.calc_loop_triangles(); g=lambda c,p,k,t=np.float32:(lambda a:(c.foreach_get(p,a),a.reshape(-1,k) if k>1 else a)[1])(np.empty(len(c)*k,t)); t=g(me.loop_triangles,"loops",3,np.int32); v=g(me.loops,"vertex_index",1,np.int32); co=g(me.vertices,"co",3).astype(float); u=g(me.uv_layers["UVMap" if "UVMap" in me.uv_layers else 0].data,"uv",2).astype(float); X=co[v[t]]*1000; W=u[t]
    a=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1); d1,d2=W[:,1]-W[:,0],W[:,2]-W[:,0]; return a,np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]),g(me.loop_triangles,"material_index",1,np.int32)
def cent(x,w,q): o=np.argsort(x); c=np.cumsum(w[o]); return [round(float(x[o][np.searchsorted(c,c[-1]*k)]),1) for k in q]
bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/sortie/cabine_essai.blend"); sc=bpy.context.scene
for o in bpy.data.objects:
    if o.type=="MESH" and o.get("detail")=="GARNITURE":
        a,b,_=lis(o); g=(a>.01)&(b>0); r=np.sqrt(a[g]/b[g])/25.4          # UV de la piece en pouces
        h=np.abs(r/(1/1.0)-1)>.05; print("%-26s planche %s densite %.2f  hors 5 %%: %4.1f %%  aire %.3f m2  carreau : moyen %.1f mm, centiles 2/50/98"%(o.name,o["atlas"],o.get("densite",1),100*a[g][h].sum()/a[g].sum(),a.sum()/2e6,CF*np.sqrt(a.sum()/b.sum())/25.4),cent(CF*r,a[g],(.02,.5,.98)))
bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/src/poste/coque/sortie/coque_plafond.blend"); n="CKP_COQUE__GARNITURE"; L={}
for o in bpy.data.objects:
    if o.type!="MESH" or n not in o.data.materials: continue
    a,b,m=lis(o); k=m==[x.name if x else "" for x in o.data.materials].index(n); L[o.name]=(a[k],b[k]); 
for t,no in (("tous",list(L)),("sans les parois retirees",[x for x in L if not x.startswith("COQ_PAROI")])):
    A=sum(L[x][0].sum() for x in no); B=sum(L[x][1].sum() for x in no); m=np.sqrt(B/A); c=CC[0][1] if CC else CF; print(n,t,"UVScale %.2f"%(1/(m*c)))
    for x in no: a,b=L[x]; g=(a>.01)&(b>0); print("   %-24s aire %.3f m2 carreau moyen %.1f mm"%(x,a.sum()/2e6,c*m*np.sqrt(a.sum()/b.sum())),cent(c*m*np.sqrt(a[g]/b[g]),a[g],(.02,.5,.98)))
bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/src/poste/coque/sortie/coque_bas.blend"); print("coque_bas :",[(o.name,[m.name for m in o.data.materials]) for o in bpy.data.objects if o.type=="MESH" and n in o.data.materials])
