import bpy,sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
import numpy as np; bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/sortie/mecanisme_essai.blend"); import pieces6_mecanisme as Z, peau as K
with bpy.data.libraries.load(T+"refonte/porte6/sortie/pieces6_porte.blend") as (a,b): b.objects=[n for n in a.objects if not n.endswith("_D")]
def lit(o): me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); return np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254
def lth(c): q=K.vers_carte(c,"S"); q=np.asarray(q[0] if isinstance(q,tuple) else q)[:,:2]; S=K.point(q,0.); N=K.point(q,10.)-S; h=-((c-S)*N).sum(1)/np.linalg.norm(N,axis=1)*25.4; l,t=K.C("porte_pilote").proche(q); return l,t*(1 if abs(t).max()>25 else 25.4),h
for n in("PP_GARNITURE_HAUT","PP_GARNITURE_BAS","PP6_MONTANT_G","PP6_PAROI_BASSE_G","PP6_JOINT_PORTE"):
    c=lit(bpy.data.objects[n]); l,t,h=lth(c); print(n)
    if n=="PP_GARNITURE_BAS":
        for k in range(2060,2700,10):
            m=(l>=k)&(l<k+10)&(t>-9)&(t<0)
            if m.any() and (k<2220 or k>2560): print("   niche",k,"h %.1f..%.1f"%(h[m].min(),h[m].max()))
    for k in range(0,2911,150):
        m=(l>=k)&(l<k+150)&(abs(t)<14); 
        if m.any(): i=(h[m]).argmax(); print("  l %d  h max %.1f (t %.1f)  t le plus pres du bord a h>5 : %s"%(k,h[m][i],t[m][i],[round(v,1) for v in ((t[m&(h>5)].min(),t[m&(h>5)].max()) if (m&(h>5)).any() else ())]))
