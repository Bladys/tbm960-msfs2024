# superpose les six secteurs de la demi-jante cote fuselage (vue du plan de joint), pour lire le contour commun des fenetres
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
from vecteur import *
R=sys.argv[1]+'/ref/'
def secteurs(nom,z,n,pas,fen,ppi,f,rmin=0,rmax=9,cols=None):
    L=traits(nom); W,H=int((fen[1]-fen[0])*ppi),int((fen[3]-fen[2])*ppi); im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im); X=lambda u:(u-fen[0])*ppi; Y=lambda v:(fen[3]-v)*ppi
    g=.25
    for k in range(int(fen[0]/g)-1,int(fen[1]/g)+2): d.line([X(k*g),0,X(k*g),H],fill=(190,215,255) if k%2==0 else (228,238,255)); (k%2==0) and d.text((X(k*g)+2,2),'%g'%(k*g),fill=(30,70,200))
    for k in range(int(fen[2]/g)-1,int(fen[3]/g)+2): d.line([0,Y(k*g),W,Y(k*g)],fill=(190,215,255) if k%2==0 else (228,238,255)); (k%2==0) and d.text((2,Y(k*g)+1),'%g'%(k*g),fill=(30,70,200))
    cols=[(0,0,0),(200,0,0),(0,140,0),(0,0,220),(190,110,0),(150,0,170),(0,150,150),(120,120,120),(220,60,140)]
    for k in range(n):
        a=math.radians(-k*pas); c,s=math.cos(a),math.sin(a)
        for q in L:
            u,v=q[:,0],q[:,1]+math.sqrt(2)*z; r=np.hypot(u,v)
            if r.min()>rmax or r.max()<rmin: continue
            p=[(X(x),Y(y)) for x,y in zip(u*c-v*s,u*s+v*c)]; d.line(p,fill=cols[k],width=2)
    im.save(f); print(f,im.size)
if __name__=='__main__':
    # fenetre centree sur 45 degres (entre les tirants a 15 et 75) : tournee de +45 pour etre centree en haut
    secteurs('roue_fus',-.10,6,60,(-1,3.9,-.6,4.0),300,R+'fen_fus.png',rmin=1.0,rmax=4.2)
    secteurs('roue_frein',-1.63,6,60,(-1,3.9,-.6,4.0),300,R+'fen_frein.png',rmin=1.0,rmax=4.2)
