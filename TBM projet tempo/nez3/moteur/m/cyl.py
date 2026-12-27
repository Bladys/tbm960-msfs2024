import sys; sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/moteur')
from tri import *
def cyl(n,u,R):
    o,d=ray(n,u); a=d[0]**2+d[1]**2; b=2*(o[0]*d[0]+o[1]*d[1]); c=o[0]**2+o[1]**2-R*R; D=b*b-4*a*c
    if D<0: return None
    t=(-b-np.sqrt(D))/2/a; return o+d*t
def plan(n,u,a): o,d=ray(n,u); return o+d*(a-o[2])/d[2]
def dit(t,X):
    if X is None: print('%-34s -'%t); return
    print('%-34s x %6.2f y %6.2f a %7.2f (e %6.2f) R %5.2f th %6.1f'%(t,*X,-3.66-X[2],np.hypot(X[0],X[1]),np.degrees(np.arctan2(X[1],X[0]))))
