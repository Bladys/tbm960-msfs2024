import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; W=T+"refonte/porte6/"; import bpy, numpy as np, mathutils as mu
bpy.ops.wm.open_mainfile(filepath=W+"sortie/pieces6_porte.blend")
with bpy.data.libraries.load(W+"sortie/mecanisme_essai.blend") as (a,b): b.objects=list(a.objects)
for o in b.objects:
    if o and o.type=="MESH": bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); s=bpy.context.scene; B=lambda q: mu.Vector((q[0],-q[2],q[1]))*.0254
Y=[(9.5,18,-137),(9.5,15,-134),(8,8,-136),(3,6,-125),(-9,18,-137),(12,20,-128),(6,24,-140),(12,4,-122),(10,12,-145),(0,14,-155)]
# points vises : sur S, dans la porte et 60 mm autour, hors glace
sys.path.insert(0,W+"src"); import peau as K, pieces6_porte as M
c=K.C("porte_pilote"); v=M.vitre_poignee(); g=np.stack(np.meshgrid(np.arange(8,75,.16),np.arange(-150,-112.2,.16),indexing="ij"),-1).reshape(-1,2); e=M.entaille(1); P=K.point(g); y=K.point(g)[:,1]
k=(v.proche(g)[1]>-24+0) ; k&=(v.proche(g)[1]>0)|(v.proche(g)[1]<-900); k&=(y>-14.5)&(K.C("avant_g").proche(g)[1]<9e9); g,P=g[k],P[k]; pb=K.C("pare_brise_g").proche(g)[1]>4; g,P=g[pb],P[pb]; m=(P[:,2]>-113.9)&(P[:,1]>-2.8)&(P[:,1]<2.1); g,P=g[~m],P[~m]; mq=(P[:,2]<-147)&(P[:,1]>17); P=P[~mq]; mo=K.C("montant_arriere_g").proche(K.vers_carte(P)[0]); P=P[P[:,2]>-150.5]; qq=K.vers_carte(P)[0]; pl=K.C("plafond_g"); P=P[~((P[:,1]>27.5)&(P[:,0]<15.5))]; P=P[~((P[:,1]>20)&(P[:,2]>-117))]
print("points vises",len(P)); T_=0
for y0 in Y:
    n=0; L=[]
    o=B(y0)
    for p in P:
        d=B(p)-o; d.normalize(); h=s.ray_cast(dg,o,d,distance=4)
        if not h[0]: n+=1; L.append(p)
    L=np.array(L) if L else np.zeros((0,3)); T_+=n; print("oeil",y0,"rayons perdus",n, L[::max(1,len(L)//8)].round(1).tolist())
print("total",T_,"sur",len(P)*len(Y))
