from base import *
c=Cam.lit("n961"); print("camera", c.O, "f", c.f)
al=np.linspace(0,2*np.pi,721); CER=np.stack([10.05*np.cos(al),10.05*np.sin(al),np.full(721,-3.85)],1)
T={"pointe cone":((0,0,21.95),(5700,2018)),"porte d av haut":(charn(-1,-45.05),(4696.5,2356)),"porte d av bas":(coin(-1,-45.05),(4700,2435)),"porte d ar bas":(coin(-1,-87.3),(4120,2445)),"porte g av bas":(coin(1,-45.05),(4725,2421)),"porte g av haut":(charn(1,-45.05),(4724,2351)),
   "essieu":(K.t(*K.AXE),None)}
for n,(X,m) in T.items(): print("%-18s"%n, np.round(X,2), c.p(X)[0], m)
q=c.p(CER); print("base du cone x", q[:,0].min(), q[:,0].max(), "y", q[:,1].min(), q[:,1].max())
for y in (-2,-14,-20): print("joint 36.4 a y",y, c.p((-20,y,-40.25)), "joint ar", c.p((-20,y,-77.35)))
