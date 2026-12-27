from vc2 import *
M=rp(PA.C1,nm((.67,.022,-.742)),nm((.423,-.833,.357)))
B={'865':(180,616),'906':(648.7,566),'877':(102.7,442)}; D_={'865':(18,-7),'906':(.9,-.35),'877':(41,-24)}; w={'865':43,'906':22,'877':28}
x=PA._l(M,-.5,2.5,1.7)
for it in range(20):
    A=[];b=[]
    for n in B:
        q=pr(n,x[None])[0,:2]; J=np.stack([(pr(n,(x+e*.01)[None])[0,:2]-q)/.01 for e in np.eye(3)],1); A.append(J/w[n]); b.append((np.array(B[n])-q)/w[n])
    dx=np.linalg.lstsq(np.vstack(A),np.concatenate(b),rcond=None)[0]; x=x+dx
print('base',x.round(2),'s',round(-3.85-x[2],2),'plaque',(np.linalg.inv(M)@np.append(x,1))[:3].round(2),[ (n,(pr(n,x[None])[0,:2]-B[n]).round(1)) for n in B])
R=[]
for n in B:
    q=pr(n,x[None])[0,:2]; J=np.stack([(pr(n,(x+e*.01)[None])[0,:2]-q)/.01 for e in np.eye(3)],1)/w[n]; o=np.array(D_[n],float); o/=np.linalg.norm(o); R.append(J[0]*o[1]-J[1]*o[0])
U,S_,Vt=np.linalg.svd(np.array(R)); d=Vt[-1]
for sgn in (1,-1):
    dd=d*sgn; print('dir',dd.round(2),'sing',S_.round(3),'dans la plaque',(M[:3,:3].T@dd).round(2),[ (n,((pr(n,(x+dd)[None])-pr(n,x[None]))[0,:2]).round(0)) for n in B])
