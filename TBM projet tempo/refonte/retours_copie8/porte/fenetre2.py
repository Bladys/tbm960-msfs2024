# bord visible de NOTRE glace (joint noir, piece PP_JOINT_GLACE) pose sur les photos du vrai + notre rendu dans le meme angle
import os, sys; sys.argv=["x","coind"]; src=open("refonte/retours_copie8/porte/apercu_n.py",encoding="utf8").read().split('if v=="photo"')[0]; exec(src)
sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]; import peau as K; from PIL import ImageDraw
def pr(w,X): c=(X-w[3:6])@rot(w[:3]).T; return np.stack([w[6]*c[:,0]/c[:,2]+w[7],w[6]*c[:,1]/c[:,2]+w[8]],1)
c_=K.verre("vitre_porte"); L_=c_.longueur_mm if not callable(c_.longueur_mm) else c_.longueur_mm(); G=np.asarray(K.exterieur(c_.a(np.linspace(0,L_,1600)[:-1]),12.0)); G=G[0] if isinstance(G,tuple) or G.ndim==3 else G; print("verre",G.shape,G.min(0).round(1),G.max(0).round(1))
no_=int(os.environ["Q"]); nom,f,cal,w0=(("p14","refonte/retours_copie8/photos/p14.jpg","cale3_0",1171),("n964","refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg","cale964_0",1440),("fh","refonte/porte6/refs/01_fhahf_porte_ouverte_tranche_cadre.jpg","calefh_0",1449))[no_]
w=np.load(D+cal+".npy"); I=Image.open(f).convert("RGB"); H0=I.height*w0/I.width; q=pr(w,G); a,b=q.min(0)-60,q.max(0)+60; B=(max(int(a[0]),0),max(int(a[1]),0),min(int(b[0]),w0),min(int(b[1]),int(H0))); E=1100/(B[3]-B[1]); r=rend(rot(w[:3]),w[3:6],w[6],w[7],w[8],B,E); k=I.width/w0; ph=I.crop(tuple(int(v*k) for v in B)).resize(r.size,Image.LANCZOS)
for im in (ph,r):
    d=ImageDraw.Draw(im)
    for x,y in (q-[B[0],B[1]])*E: d.ellipse((x-1.3,y-1.3,x+1.3,y+1.3),fill=(0,230,60))
R=Image.new("RGB",(ph.width*2+6,ph.height)); R.paste(ph,(0,0)); R.paste(r,(ph.width+6,0)); R.save(D+"fen2_%s.jpg"%nom,quality=92); print(nom,B,round(E,2),R.size)
