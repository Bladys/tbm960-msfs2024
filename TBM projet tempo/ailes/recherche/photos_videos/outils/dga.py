"""two official photos of TBM 940 DGA 1372 (flaps down, on the ground, same session): 5 = 3488x2128 rear left above, 6 = 1920x1279 almost vertical ; joint solution, frame arm / Y right + / z"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from cam980 import rot,surf,A,np,LIP
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
WH={5:(3488,2128),6:(1920,1279)}
def pj(c,R0,X,k):
    d=(np.atleast_2d(X)-c[:3])@(Ro.from_rotvec(c[3:6]).as_matrix()@R0).T; F=np.exp(c[6]); w,h=WH[k]; r2=(d[:,0]**2+d[:,1]**2)/d[:,2]**2; g=1+c[9]*r2
    return np.c_[w/2+c[7]+F*g*d[:,0]/d[:,2],h/2+c[8]-F*g*d[:,1]/d[:,2]]
# fixed reference points : (arm,Y,z),(sigmas) ; z None -> upper skin
REF={'spinner':((.575,0,1.499),(.02,.01,.015)),'W1':((5.155,-.625,2.116),(.012,.02,.012)),'W2':((5.768,-.625,2.116),(.012,.02,.012)),'W3':((6.552,-.625,2.116),(.015,.02,.012)),
 'rudTE':((11.157,0,4.352),(.012,.015,.012)),'stabG':((10.115,-2.46,2.49),(.025,.025,.025)),'stabD':((10.115,2.46,2.49),(.025,.025,.025)),
 'capG':((4.885,-5.12,None),(.02,.02,.008)),'capD':((4.885,5.12,None),(.02,.02,.008)),'fenAvG':((4.637,-3.612,None),(.02,.02,.008)),'fenAvD':((4.637,3.612,None),(.02,.02,.008)),
 'fenArG':((5.606,-3.612,None),(.02,.02,.008)),'fenArD':((5.606,3.612,None),(.02,.02,.008)),'jointG':((5.37,-2.77,None),(.03,.02,.008)),'jointD':((5.37,2.77,None),(.03,.02,.008))}
O={'spinner':{5:(1028.5,642,4),6:(1470.7,156,2)},'W1':{5:(1605.3,881.3,2)},'W2':{5:(1719.1,936.3,2)},'W3':{5:(1877.5,1008.8,2)},'rudTE':{5:(3350,834.1,2),6:(1004.7,935.5,1.5)},
 'stabG':{5:(2440,1590.6,3),6:(858.4,711,1.5)},'stabD':{6:(1274.5,961,1.5)},
 'capG':{5:(585.3,1427.1,1.5),6:(898,225.3,.8)},'capD':{5:(2348.2,582.4,1.5),6:(1708.3,682.8,.8)},'fenAvG':{5:(916.6,1255.6,3),6:(1019.2,277.5,1.2)},'fenAvD':{5:(2132.4,678.4,3),6:(1588.7,598.7,1.2)},
 'fenArG':{5:(1084.4,1398.8,2)},'fenArD':{5:(2288.2,761.3,2),6:(1548.8,674.5,1.2)},'jointG':{5:(1222.5,1275.2,2),6:(1053.3,367.5,1.2)},'jointD':{5:(2126.3,795.5,3),6:(1489.2,615,1.2)},
 # free points
 'levExtG':{5:(714.4,1530,1.5),6:(875,275.8,.8)},'levIntG':{5:(1689.1,1185.6,1.5),6:(1183.3,495.8,.8)},'levExtD':{5:(2442.6,643.2,2),6:(1674.2,728.8,.8)},'levIntD':{6:(1303.3,565.8,.8)},
 'bfExtG':{5:(757.1,1637.3,1.5),6:(858.3,301.3,.8)},'bfIntG':{5:(1754.2,1308.4,1.5),6:(1158.3,533,.8)},'bfExtD':{5:(2490.8,701.6,2),6:(1658.3,757.5,.8)},
 'railExtG':{5:(744.4,1573.3,1.5),6:(869.9,289.4,.8)},'railIntG':{5:(1713.5,1236.3,1.5),6:(1170,510.8,.8)},'railExtD':{5:(2461.8,668.4,2),6:(1664.2,740.8,.8)},
 'ailBFintG':{5:(741.1,1567.8,1.5),6:(864.7,288,.8)},'ailAVintG':{5:(682.9,1495,1.5),6:(883.3,262,.8)},'ailAVextG':{5:(386.2,1602.3,1.5),6:(811.7,212.2,.8)},'boutBFG':{5:(436.2,1670,1.5),6:(794.7,235.5,.8)},
 'ailBFintD':{5:(2473.2,660.5,2),6:(1667,746.7,.8)},'ailAVintD':{5:(2413.7,625.3,2),6:(1682,715.3,.8)},'ailAVextD':{5:(2514.2,550.8,2),6:(1771.7,756.7,.8)},'boutBFD':{5:(2569,578.3,2),6:(1758.7,784.2,.8)},
 'wingletBFD':{5:(2651.4,468.9,2),6:(1800,805.8,1)},'wingletBAD':{5:(2614.4,454.2,2),6:(1811.7,786.7,1)},'wingletBFG':{5:(398.5,1680.8,2),6:(761.7,214.2,1)},
 'coinBAG':{5:(303.1,1503.1,2),6:(834.2,173.8,1)},'pieceBAG':{5:(349.2,1468.5,2),6:(856.7,177,1)},
 'spoAvExtG':{5:(700.4,1472.9,1.5),6:(893.3,263.3,.8)},'spoArExtG':{5:(710.7,1484.3,1.5),6:(890.8,267.5,.8)},'spoArIntG':{5:(1027.8,1372,1.5),6:(980,327.5,.8)},
 'spoAvExtD':{5:(2392.9,627.6,1.5),6:(1675.8,705.3,.8)},'spoArExtD':{5:(2402.1,633.2,1.5),6:(1673,710.8,.8)},'spoAvIntD':{5:(2257.1,727.1,1.5),6:(1567.8,655.3,.8)},'spoArIntD':{5:(2268.4,733.7,1.5),6:(1564.7,661.2,.8)},
 'cranG':{5:(944.1,1380.5,2),6:(964.2,307.5,1)},'cranD':{5:(2283.7,701.6,2),6:(1591.7,664.7,1)},'panExtG':{5:(670.7,1478.9,1.5),6:(888,256.3,.8)},
 'carMilG':{5:(1336.6,1457,2),6:(1012.5,424.2,1.2)},'carExtG':{5:(774.4,1647.8,2),6:(860,304.7,1.2)},
 'ailettAvG':{5:(606.8,1412.5,2),6:(908.3,227,1)},'ailettArG':{5:(618,1421,2.5),6:(903,232.8,1)},
 'tapisAE':{5:(1430.5,1078.8,1.5),6:(1200,397,.8)},'tapisAI':{5:(1504.7,1049.8,1.5),6:(1232.5,417.2,.8)},'tapisVE':{5:(1385.6,1063,2),6:(1210.8,378.8,1)},'tapisVI':{5:(1454.2,1034,2),6:(1244.2,397.5,1)}}
SURF=['levExtG','levIntG','levExtD','levIntD','ailAVintG','ailAVextG','ailAVintD','ailAVextD','spoAvExtG','spoAvExtD','spoArExtD','spoAvIntD','spoArIntD','panExtG','tapisAE','tapisAI','cranG','cranD']
LEV=['levExtG','levIntG','levExtD','levIntD']
N=list(O); PR=np.array([[*(REF[n][0][:2] if n in REF else (0,0)),(REF[n][0][2] if n in REF and REF[n][0][2] is not None else 1.3)] for n in N])
nc=10
def res(x,R5,R6,det=False):
    c5,c6=x[:nc],x[nc:2*nc]; z0,fg,fd=x[2*nc:2*nc+3]; X=x[2*nc+3:].reshape(-1,3); r=[]; dd={}
    for k,c,R0 in ((5,c5,R5),(6,c6,R6)):
        idx=[i for i,n in enumerate(N) if k in O[n]]; uv=np.array([O[N[i]][k] for i in idx]); q=pj(c,R0,X[idx],k); e=(q-uv[:,:2])/uv[:,2:3]; r.append(e.ravel())
        for i,v in zip(idx,q-uv[:,:2]): dd.setdefault(N[i],{})[k]=v
    zs=surf(X[:,0],np.abs(X[:,1]),z0,np.where(X[:,1]<0,fg,fd))
    for i,n in enumerate(N):
        if n in REF:
            p,s=REF[n]; r.append([(X[i,0]-p[0])/s[0],(X[i,1]-p[1])/s[1],(X[i,2]-(zs[i] if p[2] is None else p[2]))/s[2]])
        elif n in SURF: r.append([(X[i,2]-zs[i])/.006]); 
        if n in LEV: r.append([(X[i,0]-(LIP[0]+LIP[1]*abs(X[i,1])))/.012])
    r.append([(z0-.98)/.06,(fg-0)/.06,(fd-0)/.06,c5[7]/400,c5[8]/400,c6[7]/40,c6[8]/40,c5[9]/.03,c6[9]/.03]); 
    return dd if det else np.concatenate([np.ravel(v) for v in r])
def depart():
    # photo 6
    R6=np.array([[-.513,.869,0],[-.858,-.495,0],[0,0,-1.]]); U,_,Vt=np.linalg.svd(R6); R6=U@Vt; c6=np.r_[8.7,-2.3,15.,0,0,0,np.log(1400.),0,0,0]
    # photo 5 : multi-start on known points
    K=[n for n in REF if 5 in O[n]]; P=np.array([[REF[n][0][0],REF[n][0][1],REF[n][0][2] if REF[n][0][2] is not None else surf(REF[n][0][0],abs(REF[n][0][1]),.98,0.)] for n in K]); uv=np.array([O[n][5][:2] for n in K]); best=None
    for dist in (9,14,20):
        for yaw in np.radians((100,125,150)):
            for pit in np.radians((-20,-35)):
                f=np.array([np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); C0=np.array([5.5,0,1.5])-dist*f; R=rot((yaw,pit,0.)); q=least_squares(lambda c:((pj(np.r_[c,0,0,0],R,P,5)-uv)/3).ravel(),np.r_[C0,0,0,0,np.log(dist*250.)],x_scale=[1,1,1,.1,.1,.1,.1],loss='soft_l1',f_scale=3.,max_nfev=200)
                if best is None or q.cost<best[0].cost: best=(q,R)
    q,R=best; print('photo 5 start: cost %.1f'%q.cost,np.round(q.x[:3],2),'F %.0f'%np.exp(q.x[6])); print({n:np.round(v,1).tolist() for n,v in zip(K,pj(np.r_[q.x,0,0,0],R,P,5)-uv)})
    return np.r_[q.x,0,0,0],R,c6,R6
def trouve(verbose=True):
    c5,R5,c6,R6=depart()
    K=[n for n in REF if 6 in O[n]]; P=np.array([[REF[n][0][0],REF[n][0][1],REF[n][0][2] if REF[n][0][2] is not None else surf(REF[n][0][0],abs(REF[n][0][1]),.98,0.)] for n in K]); uv=np.array([O[n][6][:2] for n in K])
    q=least_squares(lambda c:((pj(np.r_[c,0,0,0],R6,P,6)-uv)/2).ravel(),c6[:7],x_scale=[1,1,1,.1,.1,.1,.1],loss='soft_l1',f_scale=3.,max_nfev=300); c6=np.r_[q.x,0,0,0]; print('photo 6 start: cost %.1f'%q.cost,np.round(q.x[:3],2),'F %.0f'%np.exp(q.x[6])); print({n:np.round(v,1).tolist() for n,v in zip(K,pj(c6,R6,P,6)-uv)})
    # start of the free points : on the skin plane, from photo 6
    X0=PR.copy()
    for i,n in enumerate(N):
        if n in REF:
            if REF[n][0][2] is None: X0[i,2]=surf(X0[i,0],abs(X0[i,1]),.98,0.)
            continue
        u=np.array(O[n][6][:2]); M=Ro.from_rotvec(c6[3:6]).as_matrix()@R6; F=np.exp(c6[6]); d=np.array([(u[0]-960)/F,-(u[1]-639.5)/F,1.])@M; X0[i]=c6[:3]+d*(1.35-c6[2])/d[2]
    x0=np.r_[c5,c6,.98,0,0,X0.ravel()]; sc=np.r_[np.tile([1,1,1,.05,.05,.05,.05,50,50,.02],2),.05,.05,.05,np.full(X0.size,.05)]
    q=least_squares(res,x0,x_scale=sc,args=(R5,R6),loss='soft_l1',f_scale=2.5,max_nfev=200); return q,R5,R6
if __name__=='__main__':
    q,R5,R6=trouve(); x=q.x; np.savez('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/dga.npz',x=x,R5=R5,R6=R6); cov=np.linalg.pinv(q.jac.T@q.jac); sd=np.sqrt(np.diag(cov))
    print('final cost %.1f  n res %d'%(q.cost,len(q.fun)))
    for k,c in ((5,x[:nc]),(6,x[nc:2*nc])): print(' cam',k,'C',np.round(c[:3],2),'F %.0f pp %.0f %.0f k1 %.3f'%(np.exp(c[6]),c[7],c[8],c[9]))
    print(' z0 %.3f flex L %.3f R %.3f'%tuple(x[2*nc:2*nc+3])); X=x[2*nc+3:].reshape(-1,3); S=sd[2*nc+3:].reshape(-1,3); D=res(x,R5,R6,True)
    for i,n in enumerate(N): print('%-10s arm %.3f Y %+.3f z %.3f  sd mm %s  px %s'%(n,*X[i],np.round(1000*S[i]).astype(int),{k:np.round(v,1).tolist() for k,v in D[n].items()}))
