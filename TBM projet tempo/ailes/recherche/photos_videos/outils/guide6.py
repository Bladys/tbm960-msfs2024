# TBM 960 seen from above (official 2025 guide, page 6) : is the wing the same as the one measured on the TBM 940 MSN 1372 ?
import numpy as np
def H(src,dst):
    A=[]
    for (x,y),(u,v) in zip(src,dst): A+= [[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    return np.linalg.svd(np.array(A,float))[2][-1].reshape(3,3)
def ap(M,p): q=M@np.array([*p,1.]); return q[:2]/q[2]
D={'fence_av':(3.635,4.66),'fence_ar':(3.635,5.605),'ail_int':(5.07,5.331),'ail_ext':(6.08,5.272),'bouchon':(5.14,4.89),'spoil_ext_ar':(4.965,5.333),'spoil_int_ar':(3.72,5.406),'encoche':(4.00,5.30),'levre_ext':(5.07,5.51)}
R={'fence_av':(722,317),'fence_ar':(808,522),'ail_int':(1112,325),'ail_ext':(1335,215),'bouchon':(1081,217),'spoil_ext_ar':(1085,332),'spoil_int_ar':(828,462),'encoche':(860,417),'levre_ext':(1127,367)}
k=['fence_av','fence_ar','ail_int','ail_ext']
import itertools
keys=list(D)
# least squares homography on all points, and prediction from 4 points
M=H([R[i] for i in keys],[D[i] for i in keys]); print('all points: residuals (m)'); [print('  %-13s'%i,np.round(ap(M,R[i])-np.array(D[i]),3)) for i in keys]
M=H([R[i] for i in k],[D[i] for i in k]); print('from 4 points: predicted - DGA (m)'); [print('  %-13s'%i,np.round(ap(M,R[i]),3),np.round(ap(M,R[i])-np.array(D[i]),3)) for i in keys if i not in k]
