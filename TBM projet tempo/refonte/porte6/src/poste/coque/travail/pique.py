import sys,os; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/coque/src"); sys.argv=sys.argv[:1]
import plafond_scene as PS, rendu, numpy as np, peau as K; from collections import Counter
S=PS.scene(); S.G; h=PS.h
for nom,o,c in (("levre",h(-2,22,-138),h(-1,29.4,-130.2)),("joint_g",h(3,23,-150),h(12.2,30.5,-150)),("joint_ar",h(3,23,-160),h(9,31.8,-171))):
    KK=np.asarray(rendu.regarde(o,c,.05),float); I,_,_,z=S.lance(S.C==0,KK,600,600); P=(np.array(o)+0)/.0254
    fw,r,tg=KK[3:6],KK[6:9],KK[9]; hh=np.cross(r,fw); y,x=np.mgrid[:600,:600]; D=fw+r*(((x+.5)/300-1)*tg)[...,None]+hh*((1-(y+.5)/300)*tg)[...,None]; Q=P+D*z[...,None]/.0254; q,e=K.vers_carte(Q.reshape(-1,3)); e=e.reshape(600,600)
    print(nom,"vides",int((I<0).sum()))
    for k,n in Counter(S.M[I[I>=0]].tolist()).most_common(9): p=S.pieces[k]; m=np.zeros_like(I,bool); m[I>=0]=S.M[I[I>=0]]==k; print("  ",p["module"],p["noeud"],p["mat"],n,"e",e[m].min().round(1),e[m].max().round(1), "fac",np.round(p["fac"][:3],3))
