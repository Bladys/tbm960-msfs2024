import vril
import numpy as np
vril.NOEUDS=np.array([11.,13.,15.,18.,22.,30.,45.5])
import p4; p4.NOEUDS=vril.NOEUDS
import p4fit; from p4fit import *
import vril as Vr
O0,C0,V0=Vr.vue('oeemh')
_e=lambda s:[(float(b),float(a)) for a,b in (x.split(':') for x in s.split())]
OE2=[g for g in O0 if g[1]=='B' or g[0] in (2,4)]
OE2+=[(0,'A',[p for p in [g for g in O0 if g[0]==0 and g[1]=='A'][0][2] if p[1]<440]+_e('450:831.9 470:824.3 490:818.3 510:813.3 520:811.3 530:810 540:807.4 550:805.9 560:803.3 570:802.8 580:802.1 590:802.5'))]
OE2+=[(0,'F',[p for p in [g for g in O0 if g[0]==0 and g[1]=='F'][0][2] if p[1]<500]+_e('520:890.7 530:883.5 540:879.5 550:873.5 560:867.5 570:859.5 580:850 590:843.6 600:838'))]
OE2+=[(1,'A',[p for p in [g for g in O0 if g[0]==1 and g[1]=='A'][0][2] if p[1]<560]+_e('580:617.5 600:635.7 620:653 630:660'))]
OE2+=[(1,'F',[p for p in [g for g in O0 if g[0]==1 and g[1]=='F'][0][2] if p[1]<510]+_e('520:656.6 540:666 560:675.5 580:684.3 600:692.2 610:695.4'))]
OE2+=[(3,'A',[p for p in [g for g in O0 if g[0]==3 and g[1]=='A'][0][2] if p[1]>1030]+_e('900:741.8 920:740.2 960:735.5 980:731.1 1000:729.6 1020:729.4'))]
OE2+=[(3,'F',[p for p in [g for g in O0 if g[0]==3 and g[1]=='F'][0][2] if p[1]>1030]+_e('920:814.2 940:821.7 1000:832.2 1020:831.2'))]
p_oe=np.array([58.78,84.88,-.92,-2.52,-.06,.09,-1.07]); s_oe=np.array([1e3,3,5,5,1,1,1.])
v_p4=np.load(D+'/p4_cam.npy')
def ajj(lib,ep_libre,oe=True,ph=True,sig=15.,lisse=6.0,rmin=0.0):
    f=np.array(lib,bool); n=f.sum()
    def dec(w):
        tw=np.zeros(7); tw[f]=w[16:16+n]; return w[:7],w[7:16],tw,(w[16+n] if ep_libre else 1.0)
    def fun(w):
        p,v,tw,ep=dec(w); out=[(p-p_oe)/s_oe,tw[f]/sig,[(ep-1)/.2],np.diff(tw[:6],2)/lisse*np.diff(tw[:6],2)*0+np.diff(tw[:6],2)/lisse]
        if oe: out+=[e for e in Vr.resid(p,V0,OE2,tw,ep)]
        if ph: out+=[res(v,rmin=rmin,tw=tw,ep=ep)]
        else: out+=[(v-v_p4)/1.0]
        return np.concatenate(out)
    w0=np.r_[p_oe,v_p4,np.zeros(n),[1.0] if ep_libre else []]; xs=np.r_[[1,2,1,1,.3,.3,.3],[5,5,20,5,20,20,300,5,3],np.ones(n)*4,[.1] if ep_libre else []]
    s=least_squares(fun,w0,loss='soft_l1',f_scale=3,x_scale=xs,max_nfev=150); J=s.jac; cov=np.sqrt(np.diag(np.linalg.inv(J.T@J))*max(1,2*s.cost/(len(s.fun)-len(w0)))); return s,dec(s.x),cov[16:]
