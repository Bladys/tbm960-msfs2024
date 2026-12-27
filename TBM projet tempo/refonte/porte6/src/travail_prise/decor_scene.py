# $PY decor_scene.py : tole exterieure et glaces autour de la porte, SEULEMENT pour les images de la prise (jamais livrees)
import sys,pickle; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, peau as K
L={}
def plein(boucles,d,maille=(60,60)):
    X,F=K.remplit(boucles,maille); P=K.exterieur(X,d); N=-K.normale(X,K._CX); F=[[int(i) for i in f if i>=0] for f in F]; return P,F,N
st=lambda c,p: c.a(c.stations(p))
po=K.C("porte_pilote"); v=K.verre("vitre_porte"); pb=K.verre("pare_brise_g")
r=[]; s0,s1,a0,a1=16.,72.,-200.,-100.
for u in np.linspace(0,1,25)[:-1]: r.append((s0+(s1-s0)*u,a0))
for u in np.linspace(0,1,40)[:-1]: r.append((s1,a0+(a1-a0)*u))
for u in np.linspace(0,1,25)[:-1]: r.append((s1+(s0-s1)*u,a1))
for u in np.linspace(0,1,40)[:-1]: r.append((s0,a1+(a0-a1)*u))
L["tole_porte"]=plein([st(po.decale(-3),18),st(v.decale(6),18)],0.); L["joint_ext"]=plein([st(v.decale(6),18),st(v,18)],.6)
L["glace"]=plein([st(v.decale(5),18)],1.); L["glace_int"]=plein([st(v.decale(5),18)],9.2)
L["tole_fuselage"]=plein([np.array(r),st(po,18)]+[st(K.verre(n),18) for n in ("F1",)],0.); L["hublot"]=plein([st(K.verre("F1"),18)],1.)
pickle.dump(L,open(T+"refonte/porte6/src/travail_prise/decor.pkl","wb")); print({k:len(x[1]) for k,x in L.items()})
