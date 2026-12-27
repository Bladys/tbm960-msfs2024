# place du socle par rapport aux cartes du feu, dans les deux photos ; residus complets
import sys, io, contextlib
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
x=np.load(sys.argv[2]+"/cinq.npy"); c,P,N,cH=x[:7],x[7:13],x[13:19],x[19:26]; Rn=Rn_(N[3:]); WN_=(1920,1280)
pr=lambda cc,W,p: proj(cc,np.atleast_2d(np.asarray(p,float))@Rn.T+N[:3],W)
print("residus N (px)"); LN=LN0+DN*x[26]; print(np.round(pr(c,WN_,LN)-IN,1).tolist()); print("residus H"); Lf=Lf0+DH*x[26]; print(np.round(pr(cH,WH,Lf)-If,1).tolist())
s0=pr(c,WN_,[0,0,0])[0]; print("px par in, N : X",np.round(pr(c,WN_,[1,0,0])[0]-s0,1),"Y",np.round(pr(c,WN_,[0,1,0])[0]-s0,1),"Z",np.round(pr(c,WN_,[0,0,1])[0]-s0,1)); s1=pr(cH,WH,[0,0,0])[0]; print("px par in, H : X",np.round(pr(cH,WH,[1,0,0])[0]-s1,1),"Y",np.round(pr(cH,WH,[0,1,0])[0]-s1,1),"Z",np.round(pr(cH,WH,[0,0,1])[0]-s1,1))
# vis du socle et bord avant : resoudre (x, z) avec les deux photos
def deux(pN,pH,y):
    A,b=[],[]
    for cc,W,p in ((c,WN_,pN),(cH,WH,pH)):
        o=pr(cc,W,[0,y,0])[0]; X=pr(cc,W,[1,y,0])[0]-o; Z=pr(cc,W,[0,y,1])[0]-o; A.append([X[0],Z[0]]); b.append(p-o[0])
    return np.linalg.solve(np.array(A),np.array(b))
print("vis haut (x, z)",deux(1164.9,LA([(969,350)])[0][0],.485).round(2),"vis bas",deux(1167.3,LA([(969,435)])[0][0],-.485).round(2)); print("bord avant de la face (N 1135.7, H ?)")
for h in (.43,.23): print("h",h,"bord avant dans H",np.round(pr(cH,WH,[0,0,h])[0],1),"vis",np.round(pr(cH,WH,[.638,.485,h])[0],1),"| N bord",np.round(pr(c,WN_,[0,0,h])[0],1),"vis",np.round(pr(c,WN_,[.638,.485,h])[0],1))
