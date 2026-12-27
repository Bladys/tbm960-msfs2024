import numpy as np, sfm_mod as M
from lm import least_squares
p0=np.load('sfm_p.npy')
xs=np.r_[.1,.1,.1,.02,.02,.02,50,.05,.05,.01,.01,.01,.01,.05,.01]
M.DP[0]=5.0
def lamp(p):
    C,R,f,al,be=M.unpack(p); zc=1/(al*1.58+be); return 263.6/f*zc*1000, zc*1000
print('   f     cost    D     W    zN    lampblack  Zc   alpha  beta  cam x z | mainR/L rho res | tops bots')
for f in (2300,2340,2380,2420,2460,2500):
    M.FP[:]=[f,0.5]; s=least_squares(M.model,p0,x_scale=xs,loss='soft_l1',max_nfev=60); p=s.x; r,lab,q=M.model(p,True); L=dict(lab)
    a,z=lamp(p); print('%5.0f %8.3f %.4f %.4f %.4f  %6.1f %6.0f  %.4f %.4f %.3f %.3f | %.4f %.4f | %.1f %.1f %.1f %.1f | DM %.4f zM %.4f gr %.4f'%(p[6],s.cost,p[9],p[10],p[11],a,z,p[7],p[8],p[0],p[2],L['mainR rho'],L['mainL rho'],L['main top-1'],L['main top1'],L['main bot-1'],L['main bot1'],p[14],p[12],q.std()))
