# frein_03e.py : poignee PARK BRAKE sur la photo 03e (position ON, lame horizontale)
import sys, json; sys.argv=["cal03e.py","-17.8"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("cal03e.py",encoding="utf-8").read())
P0=O.H_de("bas",np.array([-319.3]),np.array([-41.5]),0.0)[0]
CAMS={}
for w,nm in ((.3,"centre libre"),(6.0,"centre tenu")):
    def res(q): return np.r_[(proj(q,X)-Q).ravel(),q[7]*20,q[8]*w,q[9]*w]
    CAMS[nm]=least_squares(res,p,loss="soft_l1",x_scale=[1,1,1,.1,.1,.1,.1,.1,1,1],max_nfev=600).x
h=lambda a,b:(400+(a-147)/4.885,100+(b-245)/4.885)
for nm,q in CAMS.items():
    loc=np.array([(-319.5,-20.7),(-299.9,-41.3),(-362.9,-56.75),(-276.1,-56.75)]); m=np.array([h(605,1336),h(750,1683),h(118,1843),h(973,1975)]); d=(m-proj(q,O.H_de("bas",loc[:,0],loc[:,1],0.0))).mean(0)
    px=lambda a: proj(q,P0+np.c_[-np.atleast_2d(np.array(a,float))[:,0],np.atleast_2d(np.array(a,float))[:,1],-np.atleast_2d(np.array(a,float))[:,2]]/25.4)+d
    J=px([(0,0,0),(1,0,0),(0,1,0),(0,0,1)]); print(nm,"camera",q[:3].round(2),"decalage local",d.round(1),"| d/x'",(J[1]-J[0]).round(2),"d/y'",(J[2]-J[0]).round(2),"d/z'",(J[3]-J[0]).round(2))
    t=np.linspace(0,2*np.pi,181); C=lambda yc,r,z: px(np.c_[r*np.cos(t),yc+r*np.sin(t),np.full(181,z)])
    g,dr,ht,bs=h(232,1660)[0],h(420,1665)[0],h(345,1557)[1],h(385,1865)[1]
    s=least_squares(lambda w:[C(*w)[:,0].min()-g,C(*w)[:,0].max()-dr-1.5,C(*w)[:,1].min()-ht,C(*w)[:,1].max()-bs],[1,10,17]); print("   face avant du cylindre : yc %.2f r %.2f z' %.2f"%tuple(s.x),"ecarts",s.fun.round(1))
    for zf in (27.0,29.6):
        f=lambda c: least_squares(lambda w:(px([(w[0],w[1],zf)])[0]-np.array(h(*c))),[0,0]).x.round(1)
        print("   a z' %.1f :"%zf,"bout gauche",f((85,1747)),"trait HG",f((283,1718)),"BG",f((287,1783)),"HD",f((480,1690)),"BD",f((482,1742)))
