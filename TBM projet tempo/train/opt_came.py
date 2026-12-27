import sys, math, itertools, numpy as np
sys.path.insert(0,"src"); import cotes_train as K
from scipy.interpolate import PchipInterpolator
np.set_printoptions(precision=2, suppress=True)
def cas(ya, aa, r, u, v, R, eng, detail=False):
    K.ARBRE=(0.0,ya,aa); K.MANIVELLE_R=r; K.BIELLE_PORTE={1:dict(u=u,v=v),-1:dict(u=u,v=v)}; K.RENTREE=R; K.ENGAGE=eng
    K._REPOS={c: math.degrees(math.atan2(*(lambda D:(D[2]-K.ARBRE[2],K.ARBRE[1]-D[1]))(K._pt(K.m_porte(c,K.ouverture(c)),K.accroche(c))))) for c in (1,-1)}
    K.L_BIELLE={c: float(np.linalg.norm(K._bout(c,0)-K._pt(K.m_porte(c,K.ouverture(c)),K.accroche(c)))) for c in (1,-1)}
    K.COURSE={c:K._fermeture(c) for c in (1,-1)}; S=max(K.COURSE.values()); K.COURSE_ARBRE=S
    # loi la plus precoce permise par le pneu : ouverture mini a chaque angle
    ph=np.linspace(eng,R,15); smax=[]
    for f in ph:
        J=K.rx(f,K.PIVOT); c=K.detente_en_l_air(f); e=K._pt(J,np.array(K.t(*K.AXE))+np.array(K.dt(0,1,0))*c); yb=e[1]-K.R_LIBRE; ok=S
        for s in np.linspace(S,0,60):
            th=math.radians(min(K.angle_porte(1,s),K.angle_porte(-1,s))); w=6.6
            if w*math.cos(th) <= w-2.55-.1: ok=s; break                     # le bout de trappe reste a l'exterieur du pneu
            if yb >= -25.2-(w-2.55)*math.tan(th)+ (.45 if f>R-.6 else .75)/math.cos(th): ok=s; break
        smax.append(ok)
    return S, ph, np.array(smax)
if __name__=="__main__":
    for ya,aa,r,u,v in ((-15.7,-70.6,3.3,2.0,1.75),(-15.7,-70.6,3.6,1.7,1.5),(-15.7,-69.6,3.5,1.7,1.5),(-15.5,-69.0,3.5,1.7,1.4)):
        S,ph,sm=cas(ya,aa,r,u,v,109.0,92.0); print("\narbre",ya,aa,"levier",r,"u v",u,v,"course %.1f"%S,"bielles",{c:round(x,2) for c,x in K.L_BIELLE.items()})
        for f,s in zip(ph,sm):
            g=K.galet(f); d=np.array([g[1]-ya,g[2]-aa]); print("  phi %.1f  arbre max %.1f  galet r %.2f angle %.1f"%(f,s,np.hypot(*d),math.degrees(math.atan2(d[0],d[1]))),end=";")
