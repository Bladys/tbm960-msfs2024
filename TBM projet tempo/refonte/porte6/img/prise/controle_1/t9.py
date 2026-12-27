exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/prise/controle_1/t8.py",encoding="utf-8").read().split("c=K.C(")[0])
from PIL import Image,ImageDraw
c=K.C("vitre_porte"); absc=np.arange(300,545,3.0); ds=np.arange(-80,8,.25); prof=[]
for L in absc:
    q0=c.a(np.array([L]))[0]; n=c.normale(np.array([L]))[0]; q=q0+n*(ds[:,None]/25.4); S=K.point(q)*25.4; M=K.normale(q); edge=np.nan
    for s,m_,d in zip(S,M,ds):
        t=ray(s+m_*60,-m_)
        if t is not None and 60-t>-6.5: edge=d; break
    prof.append(edge)
prof=np.array(prof)
for L,p in zip(absc,prof): print("%d:%.1f"%(L,p),end="  ")
im=Image.new("RGB",(1300,500),"white"); g=ImageDraw.Draw(im)
pts=[(40+(L-300)*5,450+p*8) for L,p in zip(absc,prof) if not np.isnan(p)]; g.line(pts,fill="black",width=3)
for p_ in pts: g.ellipse([p_[0]-3,p_[1]-3,p_[0]+3,p_[1]+3],fill="red")
g.text((10,10),"bord libre : d (mm, vers la glace vers le haut) en fonction de l'abscisse 300..545",fill="black"); im.save(D+"profil_bord_libre.png")
