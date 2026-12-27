import numpy as np
M0=np.load('cam838.npz')['M']
arm=np.array([3.0,3.25,3.5,3.75,4.0,4.25,4.5,4.75,5,5.25,5.5,5.75,6,6.25,6.5,6.75,7,7.25,7.5,7.75,8,8.25,8.5])
top=np.array([.453,.474,.496,.656,.792,.898,.971,1.006,1.009,1.010,1.010,1.010,1.009,1.006,1.006,1.006,1.001,.990,.981,.971,.960,.947,.934])
bot=-np.array([.597,.599,.597,.598,.598,.601,.604,.607,.610,.610,.609,.601,.589,.569,.545,.509,.471,.435,.390,.331,.268,.193,.116])
def fit_sim(P):
    "meme orientation que la planche 838: echelle et decalage seulement"
    uv=np.array([p[1] for p in P]); X=np.array([p[2] for p in P]); q=X@M0[:3]
    qc=q-q.mean(0); uc=uv-uv.mean(0); s=(qc*uc).sum()/(qc**2).sum(); t=uv.mean(0)-s*q.mean(0)
    M=np.r_[s*M0[:3],t[None]]; r=q*s+t-uv
    return M,s,r
def fit_aff(P):
    uv=np.array([p[1] for p in P]); X=np.array([p[2] for p in P]); A=np.c_[X,np.ones(len(X))]
    M=np.linalg.lstsq(A,uv,rcond=None)[0]; return M,A@M-uv
def on(M,uv,surf):
    x=5.0
    for _ in range(80):
        z=np.interp(x,arm,surf); A=np.array([[M[0,0],M[1,0]],[M[0,1],M[1,1]]]); x,y=np.linalg.solve(A,np.array(uv)-M[3]-M[2]*z)
    return x,y,z
def sym(M,uv,y=0.):
    A=np.array([[M[0,0],M[2,0]],[M[0,1],M[2,1]]]); return np.linalg.solve(A,np.array(uv)-M[3]-M[1]*y)
def flat(M,uv,z):
    A=np.array([[M[0,0],M[1,0]],[M[0,1],M[1,1]]]); return np.linalg.solve(A,np.array(uv)-M[3]-M[2]*z)
def show(P,r):
    for p,e in zip(P,r): print(f'  {p[0]:34s} {e[0]:6.2f} {e[1]:6.2f}')
    print('  rms',round(float(np.sqrt((r**2).sum(1).mean())),2))
