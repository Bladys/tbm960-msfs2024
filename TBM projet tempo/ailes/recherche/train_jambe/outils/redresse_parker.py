import sys; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils')
from roue_parker import *
from PIL import Image, ImageDraw
D='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/'
def plan(p,box,u0,v0,E,Rpo,nom,ppi=90):
    # redresse le dessin dans le plan v0 (perpendiculaire a l'axe) : vue de face graduee, 1 cercle gris par pouce, rayons tous les 20 deg
    W=int(2*Rpo*ppi); im=Image.new('RGB',(W,W),'white'); dr=ImageDraw.Draw(im); c=W/2; k=ppi/E
    for r in np.arange(1,Rpo+1): dr.ellipse([c-r*ppi,c-r*ppi,c+r*ppi,c+r*ppi],outline=(150,190,255) if r%1==0 else 'white'); dr.text((c+r*ppi-12,c+2),'%d'%r,fill=(60,90,200))
    for a in range(0,360,20): dr.line([c,c,c+W*np.cos(np.radians(a)),c+W*np.sin(np.radians(a))],fill=(230,230,230))
    for ch in chaines(segments(p,box)):
        u,v=redresse(ch); q=[(c+(x-u0)*k,c-(y-v0)*k) for x,y in zip(u,v)]
        if len(q)>1: dr.line(q,fill=(0,0,0),width=2)
    im.save(D+'docs/'+nom); print(nom,im.size)
if __name__=='__main__':
    plan(166,(828,462,1045,735),417.07,368.4,12.6,5.3,'redresse_disque_159-02700.png',95)
    plan(264,(350,832,560,1070),443.62,-62.5,10.174,5.5,'redresse_roue40-489_cote_frein.png',95)
    plan(264,(695,620,912,860),443.62,212.3,10.174,5.2,'redresse_roue40-489_demi_exterieure.png',95)
    plan(166,(318,764,540,1022),417.09,-66.2,12.6,6.4,'redresse_frein30-311_corps.png',80)
