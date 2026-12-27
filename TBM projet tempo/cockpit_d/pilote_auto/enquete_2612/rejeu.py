"""rejeu : montee, capture d'altitude, virage de 90 degres, suivi de route, avec les lois publiees du G3000 et la loi du jeu calee sur v5/v6.
Repere pilote : + = cabrer, + = droite. Tout est CALCULE."""
import sys, numpy as np; sys.path.insert(0,'..')
from boucle import tangage, roulis, Q, EP
h=.02; G=9.80665
def tas(v,z): return v/np.sqrt((1-6.8756e-6*z)**4.2559)*.514444
class Servo:
    """une voie : consigne -> taux voulu borne -> PID -> passe-bas ; r = retard en pas ; bI = borne de remise a zero de I (meme unite que l'erreur, deg/s)"""
    def __init__(s,pid,k,vm,am,kp,kd,tau,r,I0=0.,bI=None,umax=1.): s.p,s.k,s.vm,s.am,s.kp,s.kd,s.tau,s.i,s.bI,s.um=pid,k,vm,am,kp,kd,tau,I0,bI,umax; s.cv=0.;s.l=0.;s.ep=None;s.f=[I0]*(r+1);s.raz=0
    def pas(s,o,x,w):
        P,I,D=s.p; c=max(-s.vm,min(s.vm,s.k*(o-x))); s.cv+=max(-s.am*h,min(s.am*h,c-s.cv)); e=s.cv-w; d=0. if s.ep is None else (e-s.ep)/h; s.ep=e
        s.l+=(s.kp*P*e+s.kd*D*d-s.l)*h/(s.tau+h)
        if s.bI and abs(e)>s.bI: s.i=0.; s.raz+=1
        else: s.i+=s.kp*I*e*h
        s.f.append(max(-s.um,min(s.um,s.l+s.i))); return s.f.pop(0)
def vol_t(J,v,z,mode,T,r=2,I0=0.,kt=1.,raf=0.,bI=None,gr=0,dz=1000.,vs=1500.):
    """mode 'montee' : palier puis VS puis capture ALTS puis ALT"""
    La,Ma,Mq,Mt=tangage(v,z,kt); s=Servo(J['p'],1.,2.,1.,1.36,.135,1.77,r,I0,bI,15.); W=tas(v,z)*196.85; a=q=th=w=0.; e=-dz; m=0; fd=0.; R=[]; rng=np.random.default_rng(gr); f0=d0=1.
    for n in range(int(T/h)):
        g=th-a; vz=W*np.sin(np.radians(g)); e+=vz*h/60; c=vs/W*57.2958
        if m==0 and vz>0 and abs(e)<=vz/6: m=1; f0=g; d0=max(abs(e),1.)
        if m==1 and abs(e)<=20: m=2
        if m==0: o=c+a
        elif m==1: o=f0*-e/d0+a
        else: o=(-np.sign(e)*min(500,max(100,10*abs(e)))*(abs(e)>10))/W*57.2958+a
        fd+=max(-5*h,min(5*h,o-fd)); tr=s.pas(fd,th,q); w+=-w*h/.8+raf*np.sqrt(2*h/.8)*rng.standard_normal(); q+=h*(Ma*(a+w)+Mq*q+Mt*tr); a+=h*(q-La*(a+w)); th+=h*q; R.append((n*h,fd,th,q,tr,e,vz))
        if abs(th)>60: break
    return np.array(R),s
def vol_l(J,v,z,mode,T,r=2,besoin=0.,kt=1.,yd=0.,raf=0.,bI=None,gr=0,lim=25.):
    """mode 'cap' : 90 degres a droite ; 'route' : route a 1 NM a droite, avion parallele ; yd = braquage de direction par rad/s de lacet (borne a 1), besoin d'aileron 0,5 par direction entiere (v3, v5)"""
    Lp,Lm=roulis(v,z,kt); s=Servo(J['r'],.9,J['vr'],J['ar'],.0116,0.0,.48,r,0.,bI,1.); V=tas(v,z); ph=p=psi=fd=w=0.; x=-1.; y=0.; R=[]; rng=np.random.default_rng(gr); rud=0.
    for n in range(int(T/h)):
        if mode=='cap': err=90-psi
        else:
            i=min((abs(x)*20)**1.35+abs(x)*50,45.); i=i if i>2.5 else min(abs(x)*150,2.5); err=(i if x<0 else -i)-psi
        o=max(-lim,min(lim,1.25*err)); fd+=max(-10*h,min(10*h,o-fd)); al=s.pas(fd,ph,p)
        rl=G*np.tan(np.radians(ph))/V*np.cos(np.radians(ph)); c=max(-1,min(1,yd*rl)); rud+=max(-.5*h,min(.5*h,c-rud))
        w+=-w*h/.8+raf*np.sqrt(2*h/.8)*rng.standard_normal(); p+=h*(Lp*(p+w)+Lm*(al-besoin-.5*rud)); ph+=h*p; psi+=h*np.degrees(G*np.tan(np.radians(ph))/V); x+=h*V*np.sin(np.radians(psi))/1852; R.append((n*h,fd,ph,p,al,err,x,psi))
        if abs(ph)>75: break
    return np.array(R),s
JX={'installe':dict(p=(2,.5,4),r=(2,.5,1),vr=3.,ar=1.8),'origine(0.7.0)':dict(p=(1,.01,2),r=(1,.001,1),vr=3.,ar=1.8),'HJet':dict(p=(8,.18,90),r=(2,.05,.4),vr=10.,ar=5.),'VisionJet':dict(p=(1,.2,8),r=(1,.001,1),vr=10.,ar=5.),
'choix':dict(p=(2,.3,5),r=(2,.3,1),vr=5.,ar=3.),'doux':dict(p=(1.5,.15,4),r=(1.5,.15,1),vr=4.,ar=2.5),'ferme':dict(p=(3,.5,8),r=(3,.5,1),vr=6.,ar=3.)}
CAS=((120,3000),(170,8000),(230,10000),(200,28000))
def mt(R):
    e=R[:,5]; m=e>-20; k=np.argmax(m) if m.any() else -1; tm=R[np.argmax(R[:,6]>1350),0] if (R[:,6]>1350).any() else -1
    return tm,max(e.max(),0) if len(R)*h>100 else 999,abs(e[-int(20/h):]).max(),np.ptp(R[-int(20/h):,4])
def lc(R): e=R[:,5]; n=np.nonzero(abs(e)>2)[0]; return (R[n[-1],0] if n[-1]<len(e)-1 else 999), max(0,-e.min()), abs(R[:,2]).max(), abs(e[-int(10/h):]).max()
def lr(R): x=R[:,6]; n=np.nonzero(abs(x)>.05)[0]; return (R[n[-1],0] if n[-1]<len(x)-1 else 999), max(0,x.max()), abs(x[-int(30/h):]).max()*6076
if __name__=='__main__':
    for n,J in JX.items():
        print('=====',n,J)
        for nom,kw in (('air calme',{}),('compensateur decale 2,5 / aileron 0,03',dict(d=1)),('effet x0,5',dict(kt=.5)),('effet x2',dict(kt=2.)),('air agite',dict(raf=.4))):
            kw=dict(kw); d=kw.pop('d',0); print('  %-40s'%nom,end='')
            for v,z in CAS:
                kl=dict(kw); 
                if kl.get('raf'): kl['raf']=2.
                A=mt(vol_t(J,v,z,'montee',130,I0=-2.5*d,**kw)[0]); B=lc(vol_l(J,v,z,'cap',150,besoin=.03*d,**kl)[0]); C=lr(vol_l(J,v,z,'route',300,besoin=.03*d,**kl)[0])
                print('| %d: VS %.0fs alt +%.0f/%.0f tr%.1f cap %.0fs +%.1f/%.1f rte %.0fs +%.2f/%.0fft '%(v,*A,B[0],B[1],B[3],*C),end='')
            print()
