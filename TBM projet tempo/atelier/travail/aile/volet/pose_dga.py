# -*- coding: utf-8 -*-
"""trace sur la photo DGA les lignes du volet calculees d'apres cotes_aile (sorti a 34 deg)"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from retour_dga import *
from PIL import Image,ImageDraw
SRC="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM940_DGA1372_2021_sol_dessus_gauche_volets34_3488.jpg"
def section_plan(R,t,n=61,m=30):
    """section complete du volet dans le plan t du rail R -> points H (repos), et (s,h)"""
    x0=float(R.O[0])+t/25.4; X=np.full(m+n+m-1,x0); 
    for _ in range(5):
        xs=np.linspace(X.min()-.05,X.max()+.05,4); T=np.array([G.section_volet(x,n,m) for x in xs]); S=np.array([[np.interp(x,xs,T[:,i,j]) for j in (0,1)] for i,x in enumerate(X)]); X=G.x_plan((R,t),S[:,1],S[:,0])
    P=np.stack([X,S[:,1],S[:,0]],1); return P,R.sht(P)
M34=G.tourne_volet(34.)
def px(P,deg=34.): return proj(c,G.applique(G.tourne_volet(deg),np.atleast_2d(P)))
def trace(box,k,out,lignes):
    im=Image.open(SRC).convert("RGB").crop(box); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS); d=ImageDraw.Draw(im)
    for L,col,w in lignes:
        q=[((u-box[0])*k,(v-box[1])*k) for u,v in L]
        if len(q)>1: d.line(q,fill=col,width=w)
        else: d.ellipse([q[0][0]-4,q[0][1]-4,q[0][0]+4,q[0][1]+4],outline=col,width=2)
    im.save(O+"ref/"+out,quality=92); print(out,im.size)
if __name__=="__main__":
    L=[]
    for R,ts in ((G.RAIL_I,(33.,-32.,-52.)),(G.RAIL_E,(-33.,22.))):
        for t in ts:
            P,q=section_plan(R,t); s0=76. if R is G.RAIL_I else 70.; b=(t in (-32.,-52.,22.)); 
            g=(q[:,0]>=s0-1) if b else np.ones(len(q),bool); i=np.nonzero(g)[0]; h_=i[i<60]; L.append((px(P[h_]) ,(255,0,0),1)); lo=i[i>=60]; L.append((px(P[lo]),(255,160,0),1))
        # bord arriere de l'echancrure
        T=np.linspace(-32,33,8) if R is G.RAIL_I else np.linspace(-33,22,8); e=[]
        for t in T:
            P,q=section_plan(R,t); i=np.arange(20,60); j=i[np.argsort(q[i,0])]; e.append([np.interp(s0,q[j,0],P[j,k]) for k in range(3)])
        L.append((px(np.array(e)),(255,0,255),1))
        # dessus du rail
        r=471. if R is G.RAIL_I else 290.; a=np.radians(np.linspace(0,44,40))
        for t in (-7.,7.): L.append((px(R.pt(r*np.sin(a),r*np.cos(a),t),0.),(0,255,0),1))
    x=np.linspace(30,202,60); L.append((px(np.array([G.peau(v,float(G.a_bf(v)),"h")[0] for v in x])),(255,0,0),1)); L.append((proj(c,np.array([G.peau(v,float(G.LEVRE(v)),"h")[0] for v in np.linspace(30.6,201.3,60)])),(0,0,0),1))
    trace((690,1505,800,1655),10,"pose_ext.jpg",L); trace((1640,1175,1775,1325),8,"pose_int.jpg",L)
