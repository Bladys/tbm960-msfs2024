from camgen import *
from scipy.optimize import least_squares
q=lambda a,b:np.array([58+a/12,98+b/12])
def ovale(x,w,t,b,n=3.0,m=400):
    a=np.linspace(0,2*np.pi,m); c=np.cos(a); s=np.sin(a)
    y=w*np.sign(c)*abs(c)**(2/n); zc=(t+b)/2; h=(t-b)/2; z=zc+h*np.sign(s)*abs(s)**(2/n)
    return np.c_[np.full(m,x),y,z]
O=ovale(3.0,.643,.453,-.597)
ob=dict(umin=q(739,262)[0],umax=q(1232,500)[0],vmin=q(798,134)[1],vmax=q(1135,768)[1])
tip=q(63,884)
def P(p,X): return p[0]*(X@M0[:3])+p[1:3]
def res(p):
    a=P(p,O); t=P(p,np.array([[.58,0,0]]))[0]
    return [a[:,0].min()-ob['umin'],a[:,0].max()-ob['umax'],a[:,1].min()-ob['vmin'],a[:,1].max()-ob['vmax'],t[0]-tip[0],t[1]-tip[1]]
sol=least_squares(res,[1.5,60,170]); print('echelle',sol.x,'residus pt',np.round(res(sol.x),2),'pt/m',round(sol.x[0]*np.hypot(*M0[0]),2))
M=np.r_[sol.x[0]*M0[:3],sol.x[1:3][None]]
def yz(uv,x):
    A=np.array([[M[1,0],M[2,0]],[M[1,1],M[2,1]]]); return np.linalg.solve(A,np.array(uv)-M[3]-M[0]*x)
for n,uv in [('prise centre',q(1088,725)),('prise haut',q(1088,692)),('prise bas',q(1085,756)),('prise gauche',q(1045,715)),('prise droite',q(1132,737))]:
    print(n,[(x,*np.round(yz(uv,x),2)) for x in (2.7,2.8,2.9,2.95,3.0)])
# cadre avant
for x,w,t,b in ((1.5,.348,.307,-.572),(1.75,.433,.333,-.585),(2.0,.504,.358,-.590),(2.25,.556,.385,-.593)):
    a=P(sol.x,ovale(x,w,t,b)); print('cadre',x,np.round([a[:,0].min(),a[:,0].max(),a[:,1].min(),a[:,1].max()],1))
print('cadre avant dessine',q(456,430)[0].round(1),q(845,800)[0].round(1),q(502,373)[1].round(1),q(796,917)[1].round(1))
