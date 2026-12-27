"""D-FBNV (TBM 940 MSN 1403) aile droite vue de dessous, 24-09-2025, 4032x2688 : camera resolue sur l'aile seule (intrados officiel, lignes fixes, envergures connues)"""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, bords, aile_off as A
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.optimize import least_squares
O="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"; W,H=4032,2688
a=np.asarray(Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg").convert('RGB'),float)[540:1760,1800:2650]
bords._M['fb']=np.stack([gaussian_filter(a[...,i],.8) for i in range(3)],-1); OFF=np.array([1800,540.])
def bord(poly,h=5,cote=0,pas=5): p=bords.affine('fb',np.asarray(poly,float)-OFF,pas=pas,h=h,cote=cote)[:,:2]+OFF; return filtre(p)
def filtre(P):
    m=np.ones(len(P),bool)
    for _ in range(8):
        c=P[m].mean(0); u,s,v=np.linalg.svd(P[m]-c); r=(P-c)@v[1]; e=max(r[m].std(),.25); m=abs(r)<2.5*e
    return P[m],r[m].std()
# grille rapide de l'intrados (z relatif a z0, sans fleche)
_Y=np.linspace(.3,6.1,30); _F=np.linspace(0,1,101)
_Z=np.array([(lambda s:np.interp(A.LE(y)+_F*A.c(y),s[0][np.argsort(s[0])],s[1][np.argsort(s[0])]))(A.section(min(y,6.08),6.5,2.0,0.)[1]) for y in _Y])
def zinf(arm,y,z0,fl):
    f=np.clip((arm-A.LE(y))/A.c(y),0,1)*100; i=np.clip((y-_Y[0])/(_Y[1]-_Y[0]),0,len(_Y)-1.001); i0,j0=int(i),int(min(f,99.999)); u,v=i-i0,f-j0
    return z0+fl*(y/6.0805)**2+(1-u)*((1-v)*_Z[i0,j0]+v*_Z[i0,j0+1])+u*((1-v)*_Z[i0+1,j0]+v*_Z[i0+1,j0+1])
def rot(q):
    yaw,pit,rol=q; f=np.array([-np.cos(pit)*np.sin(yaw),-np.cos(pit)*np.cos(yaw),np.sin(pit)]); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol); return np.array([c*r+s*u,-s*r+c*u,f])
# yaw=0 : camera a droite (Y+), regarde vers -Y ; droite image = f x z = (-1*1..., ) -> vers bras decroissant (nez a droite) : verifie ci-dessous
def proj(p,X): d=(np.atleast_2d(X)-p[:3])@rot(p[3:6]).T; F=np.exp(p[6]); return np.c_[W/2+F*d[:,0]/d[:,2],H/2-F*d[:,1]/d[:,2]]
LG=dict(BA1=('LE',bord([(2346,900),(2370,1000),(2383,1052)],cote=1)),BA2=('LE',bord([(2390,1090),(2408,1160)],cote=1)),BFA=('TE',bord([(1957.5,808),(1957,835)])),BFA2=('TE',bord([(1955,890),(1954.5,928)])),
 LEV1=(lambda y:5.5930-.0505*y,bord([(2070,1003),(2074,1100),(2078,1250)])),LEV2=(lambda y:5.6047-.0550*y,bord([(2081,1310),(2083,1400),(2087,1510)])),AIL=(lambda y:5.4087-.0354*y,None))
ail=np.array([(2097.5,830),(2100,880),(2102,920),(2105,960)],float); LG['AIL']=(LG['AIL'][0],(ail,.5))
# points : (bras, |y|, dz sous intrados, px, sigma px)
PT=[('joint emplanture BA',.025,.757,0,(2479,1581),4),('joint emplanture milieu',.20,.757,0,(2400,1585),4),('bout aileron BF',.995,6.0805,0,(1958,798),4),('car ext nez',None,5.05,0,(2143,974.5),6),('car mil nez',None,2.84,0,(2155,1289),6)]
NEZ={'car ext nez':5.085,'car mil nez':5.212}
def res(x,tout=False):
    cam=x[:7]; z0,fl=x[7:9]; r=[(z0-.965)/.03,(fl-.04)/.05,(cam[6]-np.log(30000.))/1.0]; e={}
    for k,(n,(P,s)) in LG.items():
        y0,y1=((.8,6.0) if n=='LE' else (5.15,6.05) if n=='TE' or k=='AIL' else (3.0,4.9) if k=='LEV1' else (.95,2.7)); Y=np.array([y0,y1]); ar=A.LE(Y) if n=='LE' else A.TE(Y) if n=='TE' else n(Y)
        z=[(z0+fl*(y/6.0805)**2+y*np.tan(np.radians(6.5))+np.sin(np.radians(2))*.25*A.c(y)) if n=='LE' else zinf(b,y,z0,fl) for b,y in zip(ar,Y)]
        q=proj(cam,np.c_[ar,Y,z]); t=q[1]-q[0]; t/=np.linalg.norm(t); m=(P-q[0])@np.array([-t[1],t[0]]); e[k]=m; r+=list(m/1.2/np.sqrt(len(m)/8))
    for nm,f,y,dz,uv,s in PT:
        ar=NEZ[nm] if f is None else A.LE(y)+f*A.c(y); q=proj(cam,[[ar,y,zinf(ar,y,z0,fl)+dz]])[0]; e[nm]=q-np.array(uv); r+=list((q-uv)/s)
    return e if tout else np.array(r)
def rayon(p,uv): F=np.exp(p[6]); d=np.array([(uv[0]-W/2)/F,-(uv[1]-H/2)/F,1.0]); return p[:3],d@rot(p[3:6])
def surf(x,uv,dz=0.):
    p=x[:7]; z=1.2; C,d=rayon(p,uv)
    for _ in range(90): q=C+(z-C[2])/d[2]*d; z=.6*z+.4*(zinf(q[0],abs(q[1]),x[7],x[8])+dz)
    return q
def resoudre():
    b=None
    for D in (60,100,150):
        for pit in (.35,.5,.65):
            F=335*D; x0=np.r_[[5.2,3+D*np.cos(pit),1.2-D*np.sin(pit)],0.,pit,0.,np.log(F),.965,.04]; c=proj(x0[:7],[[5.2,3.,1.2]])[0]
            s=least_squares(res,x0,x_scale=[1,10,10,.05,.05,.05,.1,.02,.05],loss='soft_l1',f_scale=3.,max_nfev=1500)
            if b is None or s.cost<b.cost: b=s
    return b
if __name__=='__main__':
    for k,(n,(P,s)) in LG.items(): print('%-5s %d pts sd %.2f'%(k,len(P),s))
    s=resoudre(); x=s.x; np.save(O+'fb_cam.npy',x); print('cout %.1f'%s.cost,'cam',np.round(x[:7],3),'f %.0f z0 %.3f fl %.3f'%(np.exp(x[6]),x[7],x[8])); e=res(x,True); print({k:(np.round(np.mean(v),2),np.round(np.std(v),2)) if len(np.shape(v))==1 and len(v)>2 else np.round(v,1) for k,v in e.items()})
    PP={'anneau d amarrage':(2106,1073,-.01),'pitot pied':(2102,1150,0),'pitot coude':(2097,1165,-.13),'carenage obus av':(2203,951,-.02),'carenage obus ar':(2172,951,-.02),'bande sans boudin haut':(2374,1065,0),'bande sans boudin bas':(2377,1078,0),
     'vidange noire 1 (pres trappe)':(2160,1386,0),'vidange noire 2 (emplanture)':(2385,1577,0),'trappe coin av ext':(2302,1424,0),'trappe coin ar ext':(2150,1396,0),'point sombre av trappe':(2303,1418,0),'puits av max':(2333,1545,0),'puits haut (col)':(2262,1474,0),'puits epaule':(2280,1508,0),'puits bas av':(2320,1567,0),
     'peinture winglet coin 1':(2240,834,0),'peinture winglet coin 2':(2279,870,0),'peinture winglet BA':(2325,870,0),'boudin ext fin':(2338,862,0),'boudin bord ar y6':(2326,880,0),'boudin bord ar vanne':(2368,1066,0),'boudin bord ar racine':(2477,1575,0),
     'plaque fixe aileron D haut':(1955,857,0),'plaque fixe aileron D bas':(1955,884,0),'mecheron aileron':(1957,841,0),'mecheron volet':(1928,986,0),'aileron BF int':(1954,933,0),'trou volet ext':(1994,1197,0),'trou volet int':(1995,1341,0),
     'volet BF ext':(1931,995,0),'volet BF int':(1905,1536,0),'fente bord ar haut':(2059,1003,0),'fente bord ar bas':(2069,1500,0)}
    for k,(u,v,dz) in PP.items():
        q=surf(x,(u,v),dz); y=abs(q[1]); print('  %-30s bras %.3f |y| %.3f fraction %.3f'%(k,q[0],y,(q[0]-A.LE(y))/A.c(y)))
