# projection de points de T dans une autre photo calee, sur l'agrandissement d'une vue
from photo import *
from PIL import ImageDraw
def camera(nom):
    v=CAM[nom]; R_,t_,f_,C_=np.array(v["R"]),np.array(v["t"]),v["f"],np.array(v["c"]); M=K.etat(1.0,v["compression"],v["braquage"],0.0)["JAMBE"]@K.T2H
    def p(P):
        P=np.atleast_2d(np.asarray(P,float)); c=(P@M[:3,:3].T+M[:3,3])@R_.T+t_; return np.stack([C_[0]+f_*c[:,0]/c[:,2],C_[1]+f_*c[:,1]/c[:,2]],1)
    return p
def vue(nom,g,pts,sortie,boite=None):
    v=VUES[nom]; im=Image.open(TR+"/"+v["fichier"]).convert("RGB"); e=v["w"]/im.width; p=camera(v["photo"]); b=boite or (0,0,im.width,im.height); a=im.crop(b).resize((int((b[2]-b[0])*g),int((b[3]-b[1])*g)),Image.LANCZOS); c=a.copy(); d=ImageDraw.Draw(c)
    for (P,col,n) in pts:
        q=(p(P)-[v["x0"],v["y0"]])/e; q=(q-[b[0],b[1]])*g
        if len(q)>1: d.line([tuple(x) for x in q],fill=col,width=1)
        for x in q[:1]: d.line((x[0]-7,x[1],x[0]+7,x[1]),fill=col,width=1); d.line((x[0],x[1]-7,x[0],x[1]+7),fill=col,width=1); d.text((x[0]+8,x[1]-10),n,fill=col)
    o=Image.new("RGB",(a.width*2+8,a.height),(255,255,255)); o.paste(a,(0,0)); o.paste(c,(a.width+8,0)); o.save(TR+"/travail/phare/vues/"+sortie,quality=93); print(sortie,o.size,"image source",im.size,"echelle",e)
if __name__=="__main__":
    N=K.NERVURE_PHARE; R=(255,40,40); V=(0,255,60); J_=(255,230,0)
    cadre=[(-.21,y,z) for y,z in ((16.2,1.6),(18.75,1.6),(18.75,2.92),(16.2,2.92),(16.2,1.6))]
    pts=[(cadre,J_,"nervure")]+[([(-.55,y,2.60)],R,"K%.2f"%y) for y in N["trous_y"]]+[([(-.55,y,2.60)],V,"P%.2f"%y) for y in (18.17,16.57)]+[([(-.55,y,2.17)],(0,220,255),"z2.17") for y in N["trous_y"]]
    an=lambda x,y,z,r:[(x,y+r*math.cos(t),z+r*math.sin(t)) for t in np.radians(range(0,361,15))]
    pts+=[(an(K.PHARE_T[0],K.PHARE_T[1],K.PHARE_T[2]-.3,2.4),(255,0,255),"")]
    print({n:np.round(camera("n961")([(-.55,17.92,2.6)]),1).tolist() for n in ("n961",)})
    vue("lksn93",float(sys.argv[1]) if len(sys.argv)>1 else 3,pts,"n961_a.jpg"); vue("hx0frf",2,pts,"n961_b.jpg")
