import numpy as np, math
from scipy.optimize import least_squares
def homographie(src,dst):
    A=[]
    for (x,y),(u,v) in zip(src,dst): A+= [[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    return np.linalg.svd(np.array(A,float))[2][-1].reshape(3,3)
def ap(H,P):
    P=np.atleast_2d(np.asarray(P,float)); q=np.c_[P,np.ones(len(P))]@H.T; return q[:,:2]/q[:,2:]
pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
RING=dict(h1=pol(1.892,92.8),h2=pol(1.728,110.4),h3=pol(1.722,333.2),h4=pol(1.715,242.2))
if __name__=="__main__":
    np.set_printoptions(precision=3,suppress=True)
    img=dict(h1=(298.7,413.3),h2=(331.5,453.7),h4=(615.7,420.5),h3=(512.5,222.7))
    k=list(img); H=homographie([img[i] for i in k],[RING[i] for i in k])
    # arcs : points releves sur la face plane (vue de dessus)
    ext=[(300,276),(350,216),(400,188),(450,177),(500,181),(550,202),(600,245),(640,300)]
    inn=[(348,350),(352,325),(370,293),(400,267),(450,253),(500,256),(550,283),(575,315),(583,350)]
    for n,P in (("ext",ext),("int",inn)):
        q=ap(H,P); r=np.hypot(*q.T); print(n,r, np.degrees(np.arctan2(q[:,1],q[:,0])))
    bras=[(22,258),(115,268),(200,285),(245,296),(700,359),(750,369),(800,379),(850,389),(910,398)]
    q=ap(H,bras); print("bord arriere",q); d=q[-1]-q[0]; print("angle du bord", math.degrees(math.atan2(d[1],d[0])))
