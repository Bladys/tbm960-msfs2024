"""ajoute les envergures connues : joint d'emplanture .757 (dessin 900), axes des carenages .82 2.84 5.05 (photo 960), bout d'aileron 6.12+-.03, saumon plat 6.340 (envergure officielle 12.68)"""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import riat as R
from riat import *
# (bras approx fraction c, |y|, dz sous l'intrados, px, sigma m le long de l'envergure)
JT=[(.025,.757,0,(2437,2738),.012),(.27,.757,0,(2600,2745),.012),(.55,.757,0,(2800,2733),.012),(.78,2.84,-.05,(2660,2264),.012),(.79,5.05,-.045,(2356,1752),.012),(.62,6.12,0,(2134,1509),.03)]
def res2(x,tout=False):
    r=R.res(x,tout)
    if tout: r.pop('racine BA',None); return r
    cam=x[:7]; z0,fg,fd=x[7:10]; r=r[:-5]; e=[]          # retire l'ancienne contrainte racine (2 valeurs) avant les 3 a priori
    pr=[(z0-1.0)/.08,(fg-.05)/.1,(fd-.05)/.1]
    for f,y,dz,uv,s in JT:
        ar=A.LE(y)+f*A.c(y); Q=np.array([[ar,-y,zinf(ar,y,z0,fg)+dz],[ar,-y-.1,zinf(ar,y+.1,z0,fg)+dz],[ar+.1,-y,zinf(ar+.1,y,z0,fg)+dz]]); q=proj(cam,Q)
        J=np.stack([(q[1]-q[0])/.1,(q[2]-q[0])/.1],1); d=np.linalg.solve(J,np.array(uv)-q[0]); e.append(d[0]/s)     # ecart en m le long de l'envergure
    return np.r_[r,pr,e]
if __name__=='__main__':
    x0=np.load(OUT+'riat_cam.npy'); q=least_squares(res2,x0,x_scale=np.maximum(np.abs(x0),.05),loss='soft_l1',f_scale=2.,max_nfev=1500); x=q.x; np.save(OUT+'riat_cam2.npy',x)
    print('cout',q.cost,'cam',np.round(x[:7],3),'f %.0f'%np.exp(x[6]),'z0 fleches',np.round(x[7:10],3))
    e=R.res(x,True); print({k:(round(float(np.mean(e[k])),1),round(float(np.std(e[k])),1)) for k in e if k!='racine BA'}); print('ecarts envergure (m):',np.round(res2(x)[-len(JT):]*[j[4] for j in JT],3))
    X=x[10:].reshape(-1,3); print('  '.join('%s %s'%(k,np.round(a-b,1)) for k,a,b in zip(keys,proj(x[:7],X),UV)))
