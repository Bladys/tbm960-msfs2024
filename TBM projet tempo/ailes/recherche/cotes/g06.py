import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from bords import *
import bords, json
from PIL import Image, ImageDraw
OUT="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
a=np.asarray(Image.open(OUT+'g960_p06_dessus.png').convert('RGB'),float); bords._M['g06']=np.stack([gaussian_filter(a[...,i],.6) for i in range(3)],-1)
def sombre(n,poly,pas=2,h=3):
    """centre d'une ligne sombre fine le long d'une polyligne"""
    I=bords.img(n).mean(-1); P=np.asarray(poly,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; S=np.arange(0,s[-1],pas); X=np.interp(S,s,P[:,0]); Y=np.interp(S,s,P[:,1]); out=[]
    t=(P[-1]-P[0])/np.linalg.norm(P[-1]-P[0]); nr=np.array([t[1],-t[0]]); d=np.arange(-h,h+.01,.25)
    for x,y in zip(X,Y):
        q=np.array([x,y])+d[:,None]*nr; v=map_coordinates(I,[q[:,1],q[:,0]],order=1); b=np.polyfit(d[[0,1,2,-3,-2,-1]],v[[0,1,2,-3,-2,-1]],1); w=np.clip(np.polyval(b,d)-v,0,None); w[w<.4*w.max()]=0
        if w.max()<3: continue
        D=(w*d).sum()/w.sum(); out.append((x+D*nr[0],y+D*nr[1],D,w.max()))
    return np.array(out)
def fit(P,rob=2.5):
    """droite n.p = c par moindres carres orthogonaux robustes"""
    P=np.asarray(P)[:,:2]; m=np.ones(len(P),bool)
    for _ in range(8):
        c=P[m].mean(0); u,s,v=np.linalg.svd(P[m]-c); n=v[1]; r=(P-c)@n; e=max(r[m].std(),.12); m=abs(r)<rob*e
    return P[m],r[m].std(),m
G=dict(
 D_BOOT=('b',[(830,419),(900,392),(1000,354),(1080,321),(1138,297)]),
 D_TE_v=('b',[(860,531),(960,478),(1000,458),(1060,427),(1118,395)]),
 D_TE_a=('b',[(1130,388),(1160,373),(1190,357)]),
 D_FLAP=('s',[(958,459),(1000,437),(1022,426)]),
 D_FLAP2=('s',[(1060,408),(1090,392),(1118,378)]),
 D_AIL=('s',[(1118,364.5),(1150,347),(1178,334.5)]),
 D_SPO=('s',[(1034,404.5),(1070,387),(1107,368.5)]),
 D_JVA=('s',[(1116.5,367),(1121,378),(1126,387)]),
 G_BOOT=('b',[(372,588),(410,576),(430,568)]),
 G_BOOT2=('b',[(470,553),(550,524),(620,496),(670,478)]),
 G_TE_v=('b',[(455,645),(500,634),(560,620),(640,601),(720,583)]),
 G_TE_a=('b',[(372,664),(400,658),(436,649)]),
 G_SPO=('s',[(446,620.5),(480,610),(522,599)]),
 G_AIL=('s',[(378,639),(400,633.5),(430,624.5)]),
 G_FLAP=('s',[(600,585),(660,571),(725,555)]))
if __name__=='__main__':
    R={}; im=Image.open(OUT+'g960_p06_dessus.png').convert('RGB'); s=3; im=im.resize((im.width*s,im.height*s),Image.LANCZOS); d=ImageDraw.Draw(im)
    for k,(t,p) in G.items():
        q=(affine('g06',p,pas=2,h=3) if t=='b' else sombre('g06',p)); P,e,m=fit(q); R[k]=P.tolist(); print('%-8s n %3d/%3d  sd %.2f px'%(k,len(P),len(m),e))
        for x,y in P: d.ellipse([(x+.5)*s-1.5,(y+.5)*s-1.5,(x+.5)*s+1.5,(y+.5)*s+1.5],fill=(255,0,0) if t=='b' else (0,255,0))
    json.dump(R,open(OUT+'g06_lignes.json','w'))
    im.crop((330*s,460*s,760*s,680*s)).save(OUT+'v_g06_lG.jpg',quality=90); im.crop((800*s,280*s,1230*s,540*s)).save(OUT+'v_g06_lD.jpg',quality=90)
