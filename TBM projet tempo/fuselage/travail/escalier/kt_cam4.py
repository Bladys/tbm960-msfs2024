import sys; sys.path.insert(0,".")
import kt_cam as Z
from kt_cam import *
from kt_cam3 import pd, rayd
Z.proj=pd
def plan_a(p,a):      # point de N2PD (px 1200) sur le plan a = constante
    o,d=rayon(p); l=(a-o[2])/d[2]; return o+l*d
PT.clear(); vis=A0+.54*T
PT.update({"S":(H(*s_,.49),cr(455,981),1.5),"vis":(H(*vis,.49),cr(945,598),1.5),"R1":(np.array([-22.7,20.75,-158.95]),(1177,316),10.),"R2":(np.array([-22.7,20.05,-182.95]),(1460,300),10.)})
# boulons de la platine : les memes sur N2PD et N330KT (tete a a = -196.35 environ)
BO={"boulon g":((678,1373),(1070,1458)),"boulon d":((743,1368),(1160,1447)),"petit":((725,1540),(1155,1575))}
for n,(p,u) in BO.items(): PT[n]=(plan_a(p,-196.35),cr(*u),3.)
def fit(f0,sf,sk=.03,sb=8.,vw=60.,sans=()):
    def r_(q):
        R=Rm(q[3:6]); d=R@np.array([0,-.029,1.]); v=np.array([q[7]+q[6]*d[0]/d[2],q[8]+q[6]*d[1]/d[2]]); r=[Z.bordres(q)/sb,Z.tubebas(q)/2.,((q[7]-950)/8,(q[8]-622)/20,(q[6]-f0)/sf,q[9]/sk),(v-(24,363))/(vw,vw/2)]
        for n,(X,u,w) in PT.items():
            if n not in sans: r.append((pd(q,X)[0]-u)/w)
        return np.concatenate([np.ravel(x) for x in r])
    best=None
    for cx,ca,cy in itertools.product((30,40,55),(-235,-250,-270),(12,18)):
        q0=np.r_[cx,cy,ca,np.radians(60),-.12,0,f0,950,622,0]
        try: r=least_squares(r_,q0,loss="soft_l1",max_nfev=600,x_scale=np.r_[10,10,10,.1,.1,.1,300,30,30,.05])
        except Exception as x: continue
        if best is None or r.cost<best.cost: best=r
    q=best.x; print("cout %.2f"%best.cost,"camera",np.round(q[:3],1),"az %.1f el %.1f roulis %.1f f %.0f centre %.0f %.0f k1 %.3f"%(*np.degrees(q[3:6]),*q[6:])); print("   bord",np.round(Z.bordres(q),1).tolist(),"tube bas",np.round(Z.tubebas(q),1).tolist()); print("   ",{n:np.round(pd(q,X)[0]-u,1).tolist() for n,(X,u,w) in PT.items()}); return q
def dans_plan(q,p,z,psi=3.64,x0=24.2,a0=-197.06):
    o,d=rayd(q,p); c,s=np.cos(np.radians(psi)),np.sin(np.radians(psi)); n=np.array([-s,0,c]); P0=np.array([x0,0,a0])-n*z; l=((P0-o)@n)/(d@n); X=o+l*d; return np.array([x0+(X-P0)@np.array([c,0,s]),X[1]])
if __name__=="__main__":
    CO={"K":((629,1047.5),(882,1240)),"K2":((810,1225),(1113,1365)),"P":((982.5,154.5),(1282,528))}
    for f0,sf,sans in ((1600,200,()),(1300,150,()),(1600,200,("boulon g","boulon d","petit")),(1600,200,("R1","R2"))):
        print("f0",f0,"sans",sans); q=fit(f0,sf,sans=sans); np.save("cam_kt4.npy",q)
        for n,(p,u) in CO.items():
            best=min((np.hypot(*(coupe_plan(p,24.2,-197.06,3.64,z)-dans_plan(q,cr(*u),z)))+0*z,z) for z in np.arange(-2,2,.02)); z=best[1]; print("     %-3s z %.2f ecart %.2f  N2PD %s  N330KT %s   | a z=.15 : N2PD %s N330KT %s ; a z=-.5 : %s %s"%(n,z,best[0],np.round(coupe_plan(p,24.2,-197.06,3.64,z),2),np.round(dans_plan(q,cr(*u),z),2),*(np.round(f,2) for zz in (.15,-.5) for f in (coupe_plan(p,24.2,-197.06,3.64,zz),dans_plan(q,cr(*u),zz)))))
