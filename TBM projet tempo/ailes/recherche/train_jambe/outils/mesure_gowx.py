import numpy as np, sys
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils')
import camera_gowx as cg
np.set_printoptions(suppress=True,precision=2,linewidth=190)
D='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils/'
def pt(v,uv,x):
    q,O,f=v[:3],v[3:6],v[6]*1000; B=cg.base(q); r=np.array([(uv[0]-cg.CX)/f,(uv[1]-cg.CY)/f,1.])
    M=np.c_[r,-B[:,1],-B[:,2]]; t,a,h=np.linalg.solve(M,O+x*B[:,0]); return a,h
P=[('axe roue bout ext',(286,315),5.),('pivot avant (bout de broche)',(1210,108),2.5),('pivot avant (tete)',(1212,140),2.5),('pivot arriere (bout)',(1042,608),.3),('bossage verin (bout)',(872,580),2.),('bossage verin (racine)',(890,545),2.),
   ('sommet fut avant',(1185,470),0.8),('sommet fut arriere',(1190,522),0.8),('fenetre coin bas',(921,410),.66),('fenetre coin haut',(1078,253),.66),('fenetre coin arriere',(1010,456),.66),('valve haute base',(1160,465),.8),('plaque',(1108,212),.7),('ligne marche fut',(812,455),2.),('sommet compas ext',(692,284),1.3),('bossage avant',(829,341),0.)]
for fb in (2300,3500,5000,8000):
    v=np.load(D+'cam_gowx2_%d.npy'%fb); print('f_b',fb,'f_C',v[6]*1000,'delta',v[7])
    for n,uv,x in P: a,h=pt(v,uv,x); print('   %-30s a %6.2f h %6.2f   h ramene a la photo b %6.2f'%(n,a,h,h-v[7]))
