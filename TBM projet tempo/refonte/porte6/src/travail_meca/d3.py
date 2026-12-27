import bpy,sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
import numpy as np; bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/sortie/mecanisme_essai.blend"); import pieces6_mecanisme as Z, mouvement_fus as KM, peau as K; Z.applique_mouvement(); M=KM.etat(pilote=1.)
def lit(n): me=bpy.data.objects[n].data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); return np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254
for n in("PP_CORDON_BAS","PP_CORDON"):
    c=lit(n); d=(np.c_[c,np.ones(len(c))]@M[n].T)[:,:3]; print(n,"ferme",c.min(0).round(2),c.max(0).round(2),"ouvert",d.min(0).round(2),d.max(0).round(2))
print("attache tige",Z.MV.TIGE)
# profondeur sous S des pieces de la porte et du cadre
for n in("PP_FERRURES_PORTE","PP_TRANCHE_CLAIRE","PP_TRANCHE_SOMBRE","PP_CAISSON","PP_PENE_AR","PP_PENE_HAUT","PP_PENE_AV","PP_PENE_BAS","PP_FERRURES_CADRE","PP_GACHES","PP_SEUIL"):
    c=lit(n); m=K.vers_carte(c,"S"); q=np.asarray(m[0]) if isinstance(m,tuple) else np.asarray(m); q=q[:,:2]; S=K.point(q,0.); h=np.linalg.norm(c-S,axis=1)*25.4; Nn=K.point(q,10.)-S; h*=-np.sign(((c-S)*Nn).sum(1)); i=h.argmin(); l,t=K.C("porte_pilote").proche(q); mm=h<4; print("%-20s sous S : min %.1f mm (l %.0f, t %.1f) ; sommets a moins de 4 mm : %d"%(n,h[i],l[i],t[i]*25.4 if abs(t).max()<20 else t[i],mm.sum()), sorted(set((l[mm]//40*40).astype(int)))[:20])
