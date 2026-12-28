# fente d'air pilote : vrai | notre, memes cameras (F-HAHF, N279SF, N964BL)
import os, sys; sys.argv=["x","coind"]; src=open("refonte/retours_copie8/porte/apercu_n.py",encoding="utf8").read().split('if v=="photo"')[0]; exec(src)
L=[]
for f,cal,w0,B,E in (("refonte/porte6/refs/01_fhahf_porte_ouverte_tranche_cadre.jpg","calefh_0",1449,(470,940,560,1110),4.7),("refonte/porte6/refs/08_n279sf_porte_entiere_baie.png","cale08_0",1151,(380,225,460,340),7.),("refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg","cale964_0",1440,(1060,40,1240,240),4.)):
    w=np.load(D+cal+".npy"); I=Image.open(f).convert("RGB"); k=I.width/w0; a=rend(rot(w[:3]),w[3:6],w[6],w[7],w[8],B,E,SS=2); L+=[I.crop(tuple(int(v*k) for v in B)).resize(a.size,Image.LANCZOS),a]
R=Image.new("RGB",(sum(i.width+6 for i in L),max(i.height for i in L))); x=0
for i in L: R.paste(i,(x,0)); x+=i.width+6
R.save(D+os.environ.get("NOM","f0")+"_fente.jpg",quality=92); print(R.size)
