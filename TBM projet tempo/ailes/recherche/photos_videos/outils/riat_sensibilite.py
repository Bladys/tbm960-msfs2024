"""how much do the positions of the FIXED lower skin parts move when the RIAT camera is solved with the flap at 10 deg instead of 0"""
import sys; sys.dont_write_bytecode=True
O='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/'; sys.path.insert(0,O)
from volet_derotation import *
x=np.load(C+'riat_cam2.npy'); x10=np.load(O+'riat_cam_volet10.npy'); xl=np.load(O+'riat_cam_volet_libre.npy')
def b(q): return dict(p=x[:7],rot=D.rotR,W=6720,H=4480,sg=-1,z0=x[7],fl=x[8],p2=q[:7],z02=q[7],fl2=q[8],d=0.)
P=[('panel 1',4.563,1.052),('panel 5',4.601,2.885),('panel 8',4.640,4.825),('panel r1',5.017,2.394),('panel r5',4.966,5.209),('well centre',5.055,1.04),('door outer',5.05,2.02),('drain a',4.65,.805),('drain b',5.255,2.105),('tie-down',5.28,4.33),('lip .87',5.565,.87),('lip 4.9',5.35,4.9),('mid nose',5.22,2.83),('mid gap',5.53,2.84),('outer nose',5.10,5.01),('aileron gap',5.235,5.06)]
for n,a,y in P:
    r=[retour(arm=a,y=y,**b(q)) for q in (x10,xl)]; print('%-12s %.3f/%.3f'%(n,a,y),'  flap10 cam: %+.0f / %+.0f mm'%tuple(1000*(np.array(r[0])-[a,y])),'  free cam: %+.0f / %+.0f mm'%tuple(1000*(np.array(r[1])-[a,y])))
print('mid and outer aft fairing screws, TO -> UP (two cameras)')
for n,a,y in [('mid f1',5.62,2.84),('mid f2',5.71,2.84),('mid f3',5.87,2.84),('mid front edge',5.59,2.84),('outer strip a',5.585,5.065),('outer strip b',5.645,5.025),('outer front edge',5.46,5.04),('root front edge',5.73,.80)]:
    r=[retour(p=x[:7],rot=D.rotR,W=6720,H=4480,sg=-1,z0=x[7],fl=x[8],arm=a,y=y,d=10.),retour(p=x[:7],rot=D.rotR,W=6720,H=4480,sg=-1,z0=x[7],fl=x[8],p2=x10[:7],z02=x10[7],fl2=x10[8],arm=a,y=y,d=10.)]; print('  %-16s %.3f/%.3f'%(n,a,y),'  '.join('%.3f/%.3f'%q for q in r))
