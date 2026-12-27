import sys,os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from widths import *
def run(tag,cx0,cy0,r0,r1,secs,ang,ups,half,thr=1.6,D=361.0):
    g=gray(load(f(tag))); c=circle(g,cx0,cy0,r0,r1,0,secs)
    print(tag,'circle cx %.2f cy %.2f R %.2f n %d/%d res %.2f'%c); cx,cy,R=c[:3]; mm=D/(2*R); print('mm/px %.4f'%mm)
    for up in ups:
        u,v=profile(g,cx,cy,ang,up/mm,half/mm,n=5)
        k=np.gradient(np.convolve(v,np.ones(5)/5,'same')); k[:6]=0; k[-6:]=0
        idx=[i for i in range(6,len(k)-6) if abs(k[i])>=np.abs(k[i-5:i+6]).max()-1e-9 and abs(k[i])>thr]
        print(up,' '.join('%+.0f%s%.1f'%(u[i]*mm,'/' if k[i]>0 else '\\',abs(k[i])) for i in idx))
    return cx,cy,mm
run('hyurkj',816.9,1504,50,68,list(range(20,75,3))+list(range(105,161,3))+[0,5,175,180],-15.8,range(200,460,8),110)
print()
run('gu8364',1180+159,2180+490,85,130,list(range(10,60,3))+list(range(100,171,3)),-15.0,range(200,480,8),110)
