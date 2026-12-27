from mes import *
from tri import zz
def px(im,s,yp,d):
    l=float(PC.abscisse(s,y=PC.yd(s)+yp)); X=PC.tourne_porte(np.atleast_2d(PC.pt(s,l,1,d)),1,PC.OUVERTURE_PORTE); return proj(im,X.reshape(-1,3))[0][:2]
f934=zz(120,40,7.6); g874=lambda q:(180+q[0]/3.556,q[1]/3.556); g906=lambda q:(340+q[0]/4.978,q[1]/4.978)
COIN={'874':g874((205,355)),'906':g906((32,465)),'934':tuple(f934((80,1330))[0])}
def inv(im,q,d):
    c=px(im,PC.sj(PC.yd(32),1)+.03,.03,0); t=np.array(q,float)-np.array(COIN[im])+c; u=np.array([36.0,2.0])
    for _ in range(12):
        a=px(im,*u,d); J=np.stack([(px(im,u[0]+.05,u[1],d)-a)/.05,(px(im,u[0],u[1]+.05,d)-a)/.05],1); u=u+np.clip(np.linalg.solve(J,t-a),-3,3); u[1]=np.clip(u[1],-.5,9)
    return u
def m(im,g,D,prof):
    for k,P in D.items():
        print(im,'%-14s'%k,' | '.join('d%.2f '%d+' '.join('(s %.2f, y+%.2f)'%tuple(inv(im,np.ravel(g(p)),d)) for p in P) for d in prof))
if __name__=="__main__":
    m('874',g874,{'ecrou1':[(350,310)],'ecrou2':[(510,55)],'pion':[(385,165)],'pene bout':[(397,374)],'pene bout G/D':[(370,352),(430,358)],'pene base G/D':[(440,248),(487,270)],'corps bas G/D':[(437,240),(490,262)],'corps haut G/D':[(520,115),(575,125)],'fente':[(505,240),(612,80)],'triangle':[(262,332),(345,322),(318,262)]},(.2,.5,.8))
    m('906',g906,{'ecrou1':[(248,395)],'ecrou2':[(525,18)],'pion':[(330,178)],'pene bout G/D':[(285,445),(365,440)],'pene base G/D':[(395,300),(455,322)],'corps bas G/D':[(405,285),(455,300)],'corps haut G/D':[(545,95),(605,120)],'fente':[(465,285),(675,45)],'triangle':[(100,430),(215,420),(190,335)]},(.2,.5,.8))
