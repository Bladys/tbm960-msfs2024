"""camera of the N694PB air to air photo (TBM 900, 4299x3071, 105 mm, 1520 px/cm -> F 15960 px, cropped) from the 41 boot screws of the LEFT wing, spinner, windows, rudder and winglet corners ; frame arm / Y right + / z above ground plane"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from cam980 import rot,surf,A,np
from scipy.optimize import least_squares
W,H=4299,3071; F0=15960.
UB=np.array([(2003.4,2056.3),(2026.6,2055.4),(2050.9,2054.3),(2073.7,2052.3),(2097.4,2051.4),(2121.4,2050.),(2146.,2048.6),(2170.6,2047.1),(2193.1,2046.3),(2215.4,2044.6),(2237.4,2043.1),(2259.1,2042.),(2281.4,2040.9),(2304.3,2039.4),(2328.,2038.3),(2351.1,2036.6),(2374.6,2035.1),(2398.,2033.7),(2421.4,2032.),(2448.8,2031.2),(2474.3,2029.1),(2499.4,2027.1),(2527.4,2025.4),(2554.9,2024.3),(2582.9,2022.3),(2611.1,2020.),(2639.4,2018.),(2667.4,2016.3),(2695.7,2014.9),(2722.,2012.9),(2748.6,2010.6),(2775.4,2009.7),(2802.6,2007.7),(2829.4,2005.7),(2856.9,2003.7),(2884.3,2001.4),
 (3024.8,1991.),(3052.4,1989.3),(3080.,1987.6),(3108.6,1985.2),(3139.3,1983.1),(3171.,1981.),(3202.8,1979.),(3234.5,1976.6),(3266.9,1974.1),(3299.3,1972.1),(3331.,1969.7),(3370.,1966.9)])
YB=np.array([1.158,1.244,1.335,1.423,1.507,1.592,1.677,1.766,1.854,1.934,2.011,2.09,2.167,2.244,2.325,2.407,2.488,2.568,2.648,2.73,2.824,2.911,2.998,3.093,3.185,3.281,3.375,3.469,3.564,3.66,3.746,3.835,3.921,4.01,4.099,4.189,4.274,
 4.725,4.814,4.902,4.991,5.09,5.188,5.285,5.386,5.485,5.584,5.682,5.80])
# identity from the pitch pattern : 2695.7 = 3.66 -> list index
k=int(np.argmin(abs(YB-3.66))); i0=28; YI=YB[k-i0:k-i0+36]; YO=YB[-12:]; YS=np.r_[YI,YO]
Q={'spinner':((.575,0,1.499),(.02,.01,.015),(313.5,2441),2),'W1':((5.155,-.625,2.116),(.012,.02,.012),(1981.5,1597),3),'W2':((5.768,-.625,2.116),(.012,.02,.012),(2170.5,1526),3),'W3':((6.552,-.625,2.116),(.015,.02,.012),(2398.5,1435),3),'rudTE':((11.157,0,4.352),(.012,.015,.012),(3400,97.5),2)}
K=list(Q); PR=np.array([Q[k_][0] for k_ in K]); SG=np.array([Q[k_][1] for k_ in K]); UV=np.array([Q[k_][2] for k_ in K],float); PS=np.array([Q[k_][3] for k_ in K],float)
WT={'wG_TE':(5.790,-1,(3936,1576)),'wG_LE':(5.549,-1,(3862,1609)),'wD_TE':(5.790,1,(534,1340)),'wD_LE':(5.549,1,(461,1363))}
def proj(p,X):
    d=(np.atleast_2d(X)-p[:3])@rot(p[3:6]).T; F=F0*np.exp(p[6]); return np.c_[W/2+p[7]+F*d[:,0]/d[:,2],H/2+p[8]-F*d[:,1]/d[:,2]]
def ray(p,uv):
    F=F0*np.exp(p[6]); uv=np.atleast_2d(uv).astype(float); d=np.c_[(uv[:,0]-W/2-p[7])/F,-(uv[:,1]-H/2-p[8])/F,np.ones(len(uv))]; return p[:3],d@rot(p[3:6])
def vis(x): a=x[13]+.0203*YS; return np.c_[a,-YS,surf(a,YS,x[9],x[10])]
def res(x,tout=False):
    cam=x[:9]; X=x[14:].reshape(-1,3); e={'vis':proj(cam,vis(x))-UB,'ref':proj(cam,X)-UV}
    r=[(e['vis']/1.2).ravel(),(e['ref']/PS[:,None]).ravel(),((X-PR)/SG).ravel()]
    for n,(a,sg,uv) in WT.items():
        z=x[9]+6.0805*np.tan(np.radians(6.5))+(x[10] if sg<0 else x[11])*1.11+.526+x[12]-(.016 if a>5.7 else 0); e[n]=proj(cam,[[a,sg*6.405,z]])[0]-np.array(uv); r.append(e[n]/4.)
    r.append([x[6]/.03,x[7]/300,x[8]/200,(x[9]-.98)/.05,(x[10]-.06)/.08,(x[11]-.06)/.08,x[12]/.03,(x[13]-4.435)/.015]); return e if tout else np.concatenate(r)
def depart():
    best=None; P=np.r_[PR,vis(np.r_[np.zeros(9),.98,.06,.06,0,4.435])[[0,18,35,47]]]; U=np.r_[UV,UB[[0,18,35,47]]]
    for yaw in np.radians((25,40,55)):
        for pit in np.radians((-10,-20,-35)):
            for D in (15,25,40):
                f=np.array([np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); c=np.array([4.5,0,1.7])-D*f; q=least_squares(lambda c_:np.r_[((proj(c_,P)-U)/4).ravel(),c_[6]/.03,c_[7]/300,c_[8]/200],np.r_[c,yaw,pit,0,0,0,0],x_scale=[1,1,1,.1,.1,.1,.05,100,100],loss='soft_l1',f_scale=3.,max_nfev=200)
                if best is None or q.cost<best.cost: best=q
    return best
if __name__=='__main__':
    b=depart(); print('start cost %.1f'%b.cost,np.round(b.x[:3],2),np.round(np.degrees(b.x[3:6]),1),'F %.3f pp'%np.exp(b.x[6]),np.round(b.x[7:9]))
    x0=np.r_[b.x,.98,.06,.06,0,4.435,PR.ravel()]; q=least_squares(res,x0,x_scale=np.r_[1,1,1,.1,.1,.1,.05,100,100,.05,.05,.05,.03,.02,np.full(PR.size,.02)],loss='soft_l1',f_scale=2.,max_nfev=300); x=q.x; np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/n694_cam.npy',x)
    s=np.sqrt(np.abs(np.diag(np.linalg.pinv(q.jac.T@q.jac)))); print('cost %.1f'%q.cost,'cam',np.round(x[:3],2),'+-',np.round(s[:3],2),'ang',np.round(np.degrees(x[3:6]),2),'+-',np.round(np.degrees(s[3:6]),2),'F %.3f+-%.3f'%(np.exp(x[6]),s[6]),'pp',np.round(x[7:9]),'z0 %.3f flex L %.3f R %.3f dw %.3f A0 %.4f+-%.4f'%(*x[9:14],s[13]))
    e=res(x,True); print('screws du',np.round(e['vis'][:,0],1).tolist()); print('screws dv',np.round(e['vis'][:,1],1).tolist()); print('ref',dict(zip(K,np.round(e['ref'],1).tolist()))); print({n:np.round(e[n],1).tolist() for n in WT}); print('shift mm',dict(zip(K,np.round(1000*(x[14:].reshape(-1,3)-PR)).astype(int).tolist())))
