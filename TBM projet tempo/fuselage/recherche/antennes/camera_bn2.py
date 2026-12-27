import numpy as np
from scipy.optimize import least_squares
from camera_bn import *
# second fit : official belly items added as control points (radar altimeter, DME, lower TAS, stormscope), on the centreline
B=[('RA1',4.625,0,-1.62,1652,1411,1),('RA2',5.228,0,-1.62,1800,1487,1),('DME',6.066,0,-1.61,1972,1592,1),('TAS low',6.620,0,-1.52,2096,1644,1)]
b1=fit(K); b2=fit(K+B,b1.x)
def solve(p,u,v,z,x0=5,y0=0): return least_squares(lambda q:proj(p,(q[0],q[1],z))-np.array([u,v]),[x0,y0]).x
for tag,b in (('fit A (no belly item)',b1),('fit B (with 4 official belly items)',b2)):
    p=b.x; print('==',tag,'cost',round(b.cost,1),np.round(p,4))
    if tag.startswith('fit B'):
        for (n,x,y,z,u,v,w),(a,c) in zip(K+B,res(p,K+B).reshape(-1,2)): print('  %-28s %6.1f %6.1f'%(n,a,c))
    it=[('ADF bottom-face front screw',1549,1392,-1.665),('ADF centre recess',1578,1408,-1.665),('ADF rear screw',1613,1410.5,-1.665),
        ('ADF front apex',1531,1394,-1.64),('ADF rear apex',1627,1412,-1.64),('ADF front-left corner',1571,1370,-1.62),('ADF rear-right corner',1590,1431,-1.66),('ADF front-right',1530,1402,-1.66),('ADF rear-left corner',1630,1402,-1.62),
        ('RA1 centre',1652,1411,-1.62),('RA1 left corner(front)',1631,1411,-1.62),('RA1 top',1653,1399,-1.62),('RA1 rear',1674,1410,-1.62),('RA1 bottom',1651,1423,-1.62),
        ('RA2 centre',1800,1487,-1.62),
        ('XPDR L base centre',1565,1312,-1.60),('XPDR L tip',1573,1343,-1.68),('XPDR R tip',1430,1405,-1.68),
        ('DME base centre',1971,1592,-1.61),('TAS base centre',2097,1643,-1.52),('COM1 base centre',2211,1684,-1.42),('storm centre',2394,1731,-1.28),('storm front',2371,1729,-1.28),('storm rear',2418,1729,-1.28),
        ('marker front',1272,1241,-1.54),('marker rear',1357,1291,-1.54)]
    for n,u,v,z in it: 
        q=solve(p,u,v,z,x0=4.3 if u<1700 else 6); print('  %-28s z=%.2f  arm %.3f  y %+.3f'%(n,z,q[0],q[1]))
