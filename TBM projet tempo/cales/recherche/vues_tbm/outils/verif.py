"""superpose un modele filaire de cale (triangle equilateral arrondi) sur les deux photos F-HAHF."""
import sys,numpy as np; sys.path.insert(0,sys.path[0])
from cam import *
from PIL import Image,ImageDraw
PV="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
F=dict(fhahf554=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg",fhahf651=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237651_3840.jpg")
def section(S,r,n=8):
    """contour (u avant, v haut) en mm, triangle equilateral de cote vif S, coins rayon r"""
    V=np.array([[-S/2,0],[S/2,0],[0,S*np.sqrt(3)/2]]); P=[]
    for i,(c,a0) in enumerate(zip(V,(150,-90,30))):
        g=V.mean(0); k=c+(g-c)/np.linalg.norm(g-c)*2*r; t=np.radians(np.linspace(a0,a0+120,n)); P+= [k+r*np.array([np.cos(q),np.sin(q)]) for q in t]
    return np.array(P+[P[0]])
def bloc(x0,x1,ac,yg,S=198,r=22,lac=0,dz=58,dp=58,bande=(25,.0),L=None,face=1):
    """x0 bout interieur, x1 bout exterieur (po), ac position du centre au bout x1, yg sol. -> courbes 3D"""
    mm=1/25.4; C=[]; sec=section(S,r); t=np.linspace(0,2*np.pi,49); A=lambda x:ac+np.tan(np.radians(lac))*(x-x1)
    for x in (x0,x1): C.append((np.c_[np.full(len(sec),x),yg+sec[:,1]*mm,A(x)+sec[:,0]*mm],(0,255,0)))
    for i in (3,11,19): C.append((np.array([[x0,yg+sec[i,1]*mm,A(x0)+sec[i,0]*mm],[x1,yg+sec[i,1]*mm,A(x1)+sec[i,0]*mm]]),(0,200,0)))
    for x in (x1,x0): C.append((np.c_[np.full(49,x),yg+(dz+dp/2*np.sin(t))*mm,A(x)+dp/2*np.cos(t)*mm],(255,60,255)))
    m=S/2; h=bande[0]/2; q=[(m-h),(m+h)]                                      # bande centree au milieu du cote vif avant
    P=[(x,yg+s*np.sin(np.pi/3)*mm,A(x)+face*(S/2-s*np.cos(np.pi/3))*mm) for x,s in ((x0,q[0]),(x1,q[0]),(x1,q[1]),(x0,q[1]),(x0,q[0]))]; C.append((np.array(P),(255,255,0)))
    return C
def dessine(ph,box,k,blocs,out,g=.55):
    im=Image.open(F[ph]).convert("RGB").crop(box).resize(((box[2]-box[0])*k,(box[3]-box[1])*k),Image.BICUBIC).point([min(255,int(255*(i/255)**g)) for i in range(256)]*3); d=ImageDraw.Draw(im)
    for X,c in sum(blocs,[]):
        P=(proj(ph,X)-[box[0],box[1]])*k; d.line([tuple(p) for p in P],fill=c,width=1)
    im.save(out); print(out,im.size)
if __name__=="__main__":
    O=sys.path[0]+"/../crops/"; L=300/25.4
    yG=-51.69-60/25.4; yD=-49.70-60/25.4
    G=[bloc(80.35-L,80.35,-148.65,yG,lac=-.9),bloc(77.96-L,77.96,-169.25,yG,face=-1)]
    Dt=[bloc(-70.47,-70.47-L,-151.45,yD,lac=1.5),bloc(-70.47,-70.47-L,-170.3,yD,lac=5,face=1)]
    dessine("fhahf554",(1660,1560,1930,1645),7,G,O+"verif_554_G.png"); dessine("fhahf651",(1830,1595,2110,1690),7,G,O+"verif_651_G.png")
    dessine("fhahf554",(1570,1435,1800,1505),8,Dt,O+"verif_554_D.png",.65); dessine("fhahf651",(1585,1455,1785,1525),8,Dt,O+"verif_651_D.png",.65)
