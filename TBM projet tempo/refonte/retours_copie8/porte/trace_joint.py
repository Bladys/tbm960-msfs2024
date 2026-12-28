import sys; sys.argv=["x"]; src=open("refonte/retours_copie8/porte/releve.py",encoding="utf-8").read(); exec(src[:src.index("import peau as K")]); import pieces6_prise as PR, peau as K
from PIL import Image, ImageDraw
v=K.verre("vitre_porte"); c=K.C("vitre_porte"); l=np.arange(0,c.longueur_mm,2.); Ou=K.point(c.a(l)); g=np.linspace(0,v.longueur_mm,900)[:-1]; Jo=K.exterieur(v.a(g),11.); R_=K.C("porte_pilote"); Po=K.point(R_.a(np.linspace(0,R_.longueur_mm,900)[:-1]))
def pr(w,P): R=rot(w[:3]); C=(P-w[3:6])@R.T; return np.stack([w[6]*C[:,0]/C[:,2]+w[7],w[6]*C[:,1]/C[:,2]+w[8]],1)
o=[]
for f,cam,b,k in (("refonte/porte6/refs/01_fhahf_porte_ouverte_tranche_cadre.jpg","calefh_0",(230,160,640,1200),1.1),("refonte/retours_copie8/photos/p14.jpg","cale3_0",(200,300,900,1500),.95)):
    I=Image.open(f).convert("RGB"); I=I.resize((1449,2576),Image.LANCZOS) if "fhahf" in f else I; w=np.load(D+cam+".npy"); I=I.crop(b).resize((int((b[2]-b[0])*k),int((b[3]-b[1])*k)),Image.LANCZOS); d=ImageDraw.Draw(I); T=lambda P:[tuple(z) for z in (pr(w,P)-np.array(b[:2]))*k]
    d.line(T(Ou),fill=(255,60,60),width=2); d.line(T(Jo),fill=(60,200,60),width=2); d.line(T(Po),fill=(70,120,255),width=2)
    for x in range(200,1000,50): p=T(K.point(c.a(np.array([float(x)]))))[0]; d.ellipse((p[0]-3,p[1]-3,p[0]+3,p[1]+3),fill=(255,255,0)); d.text((p[0]+6,p[1]-6),"%d"%(441-x),fill=(255,0,255))
    o.append(I)
q=Image.new("RGB",(o[0].width+o[1].width+6,max(i.height for i in o))); q.paste(o[0],(0,0)); q.paste(o[1],(o[0].width+6,0)); q.save(D+"trace_joint.jpg",quality=90); print(q.size)
