import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from g06cam import *
x=np.load('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/g06_cam2.npy'); cam=x[:9]; v=x[9:12]
def ray(uv):
    F=np.exp(cam[6]); d=np.array([(uv[0]-W/2-cam[7])/F,-(uv[1]-H/2-cam[8])/F,1.0]); return cam[:3],d@rot(cam[3:6])
def atz(uv,z): C,d=ray(uv); return C+(z-C[2])/d[2]*d
def surf(uv,dz=0):
    z=1.3
    for _ in range(60):
        q=atz(uv,z); y=abs(q[1]); z=.5*z+.5*(zext(q[0],y,v[0],v[1] if q[1]<0 else v[2])+dz)
    return q
if __name__=='__main__':
    PTS={'D cloison av':(1001.7,362.2),'D cloison ar (pied)':(1029.3,424.3),'G cloison av':(513.4,546.0),'G cloison ar':(538.3,609.5),'D ombre ar':(1044,429.5),
     'D bouchon':(1107.6,333.6),'G bouchon':(418.4,595.4),'D carenage jauge':(1100.5,335.5),'G carenage jauge':(425,592),
     'D spoiler int':(1031.0,405.8),'D spoiler ext':(1109.6,367.3),'G spoiler ext':(444.5,621.0),
     'D aileron coin av int':(1115.4,364.8),'D jeu volet/aileron BF':(1127.3,388.3),'D volet coin ext (ligne)':(1119.6,376.8),'D aileron coin av ext':(1179.5,333.2),'D saumon/BF':(1192.8,351.3),
     'G jeu volet/aileron BF':(443.0,647.5),'G jeu av':(436.0,624.0),'G saumon/BF':(367.5,665.5),
     'D boudin ext':(1143.5,292.5),'G boudin ext':(362.0,590.5),'G marche-pied av int':(704,473),'G marche av ext':(675,482.5),'G marche ar ext':(682.5,497.0),'G marche ar int':(712,488.5),'D petite trappe ?':(1042.5,391.8),'G petite trappe ?':(507,596.5)}
    for n,uv in PTS.items():
        q=surf(uv); y=abs(q[1]); print('%-26s bras %.3f |y| %.3f z %.3f  fraction %.3f'%(n,q[0],y,q[2],(q[0]-A.LE(y))/A.c(y)))
