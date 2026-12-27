import numpy as np
M=np.load("v/mosa.npy"); Y,X=np.nonzero(M)
X=X+0.5; Y=Y+0.5
def fit(p,q,tol=1.6,name=""):
    p=np.array(p,float)+.5;q=np.array(q,float)+.5
    for k in range(4):
        d=q-p; L=np.hypot(*d); u=d/L; n=np.array([-u[1],u[0]])
        R=np.c_[X,Y]-p; t=R@u; s=R@n
        m=(t>-2)&(t<L+2)&(abs(s)<tol)
        P=np.c_[X,Y][m]; c=P.mean(0); U,S,V=np.linalg.svd(P-c,full_matrices=False); v=V[0]
        if v@u<0: v=-v
        t0=(p-c)@v; t1=(q-c)@v
        p=c+v*t0; q=c+v*t1
    rms=np.sqrt((((P-c)@np.array([-v[1],v[0]]))**2).mean())
    return p,q,v,len(P),rms
# scales
def rowspan(y,x0,x1):
    r=np.nonzero(M[y,x0:x1])[0]; return (r.min()+x0,r.max()+x0) if len(r) else None
print("length line row413", rowspan(413,1225,1300), "right end tail", [ (y,rowspan(y,2040,2075)) for y in range(183,200,2)])
print("height dim top row28", rowspan(28,2000,2130), "ground row", [ (y,int(M[y,1800:2120].sum())) for y in range(360,368)])
print("LHF rows left", [(y,int(M[y,1240:1530].sum())) for y in range(234,241)], "right",[(y,int(M[y,1935:2095].sum())) for y in range(234,242)])
print("tailplane dim row", [(y,int(M[y,310:705].sum())) for y in range(942,950)], "col ends", [ (x,int(M[812:950,x].sum())) for x in range(696,704)], [(x,int(M[800:950,x].sum())) for x in range(313,322)])
print("nose tip top view", [(y,np.nonzero(M[y,495:530])[0]+495) for y in range(60,72)])
print("tail tip top view", [(y,np.nonzero(M[y,495:525])[0]+495) for y in range(886,896)])
print("firewall col", [(x,int(M[210:296,x].sum())) for x in range(1415,1424)])
