"""quelle unite pour les bornes de I ? on rejoue la loi de tangage de v6 et de roulis (v5, v6) avec et sans remise a zero / limite d'accumulation"""
import sys; sys.path.insert(0, '..')
from donnees import *
from scipy.optimize import least_squares
from scipy.signal import lfilter
np.set_printoptions(linewidth=200, precision=4, suppress=True)
h=.02; pb=lambda x,T:(lambda b:lfilter([b],[1,b-1],x,zi=[x[0]*(1-b)])[0])(h/(T+h))
d=lit('v6'); t=np.arange(.3,26.6,h); g=lambda k:np.interp(t,d['t'],d[k])
th=-g('PLANE PITCH DEGREES'); fd=-g('AUTOPILOT FLIGHT DIRECTOR PITCH'); tr=g('ELEVATOR TRIM POSITION'); el=g('ELEVATOR POSITION')
q=np.gradient(np.convolve(np.pad(th,6,mode='edge'),np.ones(13)/13,'valid'),h)
print('v6 tangage : t  assiette  consigne  taux  compensateur');
for i in range(0,len(t),130): print('%5.1f %6.2f %6.2f %6.2f %7.3f'%(t[i],th[i],fd[i],q[i],tr[i]))
def integ(e,lim=None,acc=None):
    s=0;o=np.empty_like(e)
    for i,x in enumerate(e):
        s=0 if (lim and abs(x)>lim) else s+x*h
        if acc: s=max(-acc,min(acc,s))
        o[i]=s
    return o
for nom,lim,acc in (('sans borne (radians)',None,None),('I remis a 0 si |erreur| > 0,6 deg/s',.6,None),('accumulation limitee a 1 deg',None,1.),('accumulation limitee a 57 deg (1 rad)',None,57.3)):
    def loi(x):
        e=np.clip(x[1]*(fd-th),-2,2)-q; return x[0]+pb(x[2]*e,abs(x[3])+.02)+x[4]*integ(e,lim,acc)
    b=min((least_squares(lambda x:(loi(x)-tr)[::5],[2,k,p,1.8,.01],x_scale=[1,.5,1,1,.01],max_nfev=100) for k in (.3,1.) for p in (.5,1.4)),key=lambda s:s.cost)
    print('%-42s C %.2f k %.2f Kp %.2f tau %.2f Ki %.4f (Ki/Kp %.4f)  ecart %.4f deg  R2 %.4f'%(nom,*b.x,b.x[4]/b.x[2],b.fun.std(),1-b.fun.var()/tr.var()))
print('--- memes lois, coefficients gardes physiques (Kp > 0, retard 0 a 4 s, k 0,2 a 3)')
for nom,lim,acc in (('sans borne',None,None),('remise a 0 au-dela de 0,6 deg/s',.6,None),('accumulation limitee a 1 deg',None,1.)):
    for kif in (None,.01):
        def loi(x):
            e=np.clip(x[1]*(fd-th),-2,2)-q; ki=x[4] if kif is None else kif*x[2]; return x[0]+pb(x[2]*e,x[3]+.02)+ki*integ(e,lim,acc)
        b=min((least_squares(lambda x:(loi(x)-tr)[::5],[2,k,p,1.8,.01],bounds=([-40,.2,0,0,0],[40,3,8,4,5]),x_scale=[1,.5,1,1,.01],max_nfev=150) for k in (.3,1.) for p in (.5,1.4)),key=lambda s:s.cost)
        print('%-34s I %-12s k %.2f Kp %.2f tau %.2f Ki/Kp %.4f ecart %.4f deg R2 %.4f'%(nom,'libre' if kif is None else 'impose 0,01',b.x[1],b.x[2],b.x[3],(b.x[4]/max(b.x[2],1e-6)) if kif is None else kif,b.fun.std(),1-b.fun.var()/tr.var()))
