"""profil de luminance perpendiculaire aux nervures : moyenne le long de la direction des nervures. usage: photo x1 y1 x2 y2 (haut -> bas, bord amont) dx dy (direction des nervures, longueur moyennee) """
import sys,numpy as np; sys.path.insert(0,sys.path[0])
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates
PV="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
F=dict(fhahf554=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg",fhahf651=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237651_3840.jpg",n2pd=PV+"TBM930_N2PD_2018-05-28_arriere_exact_spoiler_leve_5760.jpg")
def profil(ph,p,q,d,n=400,m=30):
    p,q,d=map(lambda v:np.array(v,float),(p,q,d)); x0=int(min(p[0],q[0],p[0]+d[0],q[0]+d[0]))-10; y0=int(min(p[1],q[1],p[1]+d[1],q[1]+d[1]))-10; w=int(abs(q[0]-p[0])+abs(d[0]))+24; h=int(abs(q[1]-p[1])+abs(d[1]))+24
    im=np.asarray(Image.open(F[ph]).convert("L").crop((x0,y0,x0+w,y0+h)),float); s=np.linspace(0,1,n); t=np.linspace(0,1,m); X=p[0]+(q[0]-p[0])*s[:,None]+d[0]*t; Y=p[1]+(q[1]-p[1])*s[:,None]+d[1]*t
    return s,map_coordinates(im,[Y-y0-.5,X-x0-.5],order=3).mean(1)
if __name__=="__main__":
    J=[("fhahf651",(1611.5,1469.5),(1599.5,1509.5),(6,3.9)),("fhahf554",(1597.5,1446.5),(1581.5,1484.5),(3.5,4.6)),("fhahf651",(1870,1609),(1850,1669),(10,4.2)),("fhahf554",(1694,1571),(1668,1612),(7,5.8))]
    im=Image.new("RGB",(1500,1200),"white"); d=ImageDraw.Draw(im)
    for k,(ph,p,q,v) in enumerate(J):
        s,l=profil(ph,p,q,v); y0=k*300; L=(l-l.min())/(l.max()-l.min()); d.line([(40+s[i]*1420,y0+280-250*L[i]) for i in range(len(s))],fill=(200,0,0),width=2); d.text((45,y0+4),f"{ph} {p}->{q} moyenne sur {v}",fill="black")
        mi=[i for i in range(2,len(l)-2) if l[i]==min(l[max(0,i-6):i+7])]; ma=[i for i in range(2,len(l)-2) if l[i]==max(l[max(0,i-6):i+7])]
        LL=np.hypot(q[0]-p[0],q[1]-p[1]); print(ph,p,q,"longueur px",round(LL,1)); print("  creux  :",[round(s[i],3) for i in mi]); print("  cretes :",[(round(s[i],3),int(l[i])) for i in ma])
        for i in mi: d.line([(40+s[i]*1420,y0+20),(40+s[i]*1420,y0+290)],fill=(170,170,255))
    im.save(sys.path[0]+"/../crops/nervures_profils.png")
