exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
src=open("coupe_pm.py",encoding="utf8").read(); i=src.index("def pt_paroi"); j=src.index("if __name__"); exec(src[i:j])
print("S5 (carte)",S5.round(2).tolist()); print("S5 H d=-.35\n",K.point(S5,-.35).round(2)); print("longueurs",[round(float(np.linalg.norm(K.point(S5[(k+1)%5:(k+1)%5+1],-.35)-K.point(S5[k:k+1],-.35))),2) for k in range(5)])
from PIL import Image, ImageDraw
for nom,ph in (("c980","t980_pilote_z"),("c330","n330kt")):
    c=np.load("../../outils/cameras/%s.npz"%nom); print(nom,{k:(c[k].shape,c[k].round(2).tolist() if c[k].size<4 else "") for k in c.files})
    if nom!="c980": continue
    im=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/fuselage/recherche/portes/t980_pilote_z.jpg"); print(im.size); s=im.size[0]/float(c["w"]); im=im.resize((im.size[0]*4,im.size[1]*4),3); d=ImageDraw.Draw(im)
    def pj(p): v=(p-c["pos"])@c["R"].T; return (float(c["f"])*v[:,0]/v[:,2]+float(c["cx"]),float(c["f"])*v[:,1]/v[:,2]+float(c["cy"]))
    r=[]
    for q0 in np.arange(-6,9.1,1):
        for d0 in (-2.6,-1.4):
            p,f=pt_paroi(q0,d0); u,v=pj(p[None]); r.append((q0,d0,round(float(u[0]),1),round(float(v[0]),1))); x,y=u[0]*s*4,v[0]*s*4; d.ellipse([x-4,y-4,x+4,y+4],fill="red" if d0<-2 else "blue"); d.text((x+6,y-6),"%g"%q0,fill="red" if d0<-2 else "blue")
    print(r); im.crop((290*4,140*4,580*4,620*4)).save("mes980.png")
