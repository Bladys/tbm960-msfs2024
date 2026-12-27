# suite de ecarts.py : ecart radial des cercles (levre, joint, glace), et zones du support dans les pixels de la photo
from ecarts import *
import compare_sup as CS
def radial(a0,a1,r0,r1,ppr=400,na=160,maxi=.06):
    """profils radiaux photo et rendu entre deux angles : decalage radial moyen"""
    A=np.radians(np.linspace(a0,a1,na)); r=np.arange(r0,r1,1/ppr); RR,AA=np.meshgrid(r,A); P=np.stack([(RR*np.cos(AA)).ravel(),(RR*np.sin(AA)).ravel(),np.zeros(RR.size)],1)
    a=gaussian_filter(echant(P).reshape(na,-1,3).mean(2),(2,3)); b=gaussian_filter(rendu(P,"face").reshape(na,-1,3).mean(2),(2,3)); ga,gb=np.gradient(a,axis=1),np.gradient(b,axis=1); m=int(maxi*ppr); L=[]
    for i in range(0,na,8):
        x,y=ga[i:i+8].mean(0),gb[i:i+8].mean(0); C=[(float((x[m:-m]*y[m-d:len(y)-m-d]).sum()/np.sqrt((x[m:-m]**2).sum()*(y[m-d:len(y)-m-d]**2).sum()+1e-9)),d/ppr) for d in range(-m+1,m)]; L.append(max(C)[1])
    return float(np.median(L)),float(np.percentile(L,20)),float(np.percentile(L,80))
for n,(a0,a1) in {"a droite de l'image":(-25,25),"haut droit":(25,65),"haut":(65,115),"haut gauche":(115,155),"a gauche de l'image":(155,205),"bas gauche":(205,255),"bas droit":(285,335)}.items():
    print("RADIAL collier, bord exterieur %-20s mediane %+.3f in (%.3f a %.3f)"%(n,*radial(a0,a1,2.30,2.54)), "| levre interieure %+.3f"%radial(a0,a1,2.14,2.34)[0], "| bord de la glace %+.3f"%radial(a0,a1,1.84,2.04)[0])
def zone_px(nom,f0,suffixe=""):
    M_=.30 if "boulon" in nom_z else .10; v=CS.MV[nom]; x0,y0,x1,y1=f0; g=2.0; mp=M_*136.7+3; x0-=mp; y0-=mp; x1+=mp; y1+=mp; W_,H_=int((x1-x0)*g),int((y1-y0)*g); X,Y=np.meshgrid(x0+(np.arange(W_)+.5)/g,y0+(np.arange(H_)+.5)/g); q=np.stack([X.ravel(),Y.ravel()],1); a=CS.photo(q).reshape(H_,W_,3)
    im=np.asarray(Image.open(CS.S+"vues/r_%s%s.png"%(nom,suffixe)).convert("RGB"),float); e=v["w"]/im.shape[1]; b=np.clip(lit(im,(q[:,0]-v["x0"])/e-.5,(q[:,1]-v["y0"])/e-.5),0,255).reshape(H_,W_,3); ppi=136.7*g; return ecart(a,b,ppi,maxi=M_,s=1.6)
v=CS.MV["support"]; u=lambda x: v["x0"]+x*v["w"]/662.; w=lambda y: v["y0"]+y*v["h"]/504.          # coordonnees lues dans la planche c_support reduite (panneau de 662 x 504)
Z={"patte gauche et ecrou carre":(395,195,460,315),"patte droite et tete cruciforme":(500,195,555,310),"pied gauche du berceau":(250,215,385,302),"patte droite du berceau":(585,200,640,320),"bras, bout droit":(540,285,590,385),"coulure et ecrou frein":(450,300,565,425),"rivet":(280,340,340,385),"angle plaque-bras":(200,270,275,400),"bas de la plaque":(165,440,240,480),"boulon haut, ecrou":(25,80,120,215),"boulon bas, ecrou":(25,345,120,480),"boulon bas, tete":(222,360,268,455)}
for nom_z,(a,b,c,d) in Z.items(): e=zone_px("support",(u(a),w(b),u(c),w(d)),sys.argv[1] if len(sys.argv)>1 else ""); print("ECART %-32s dx %+.3f  dy %+.3f in  (correlation %.2f)"%(nom_z,*e))
