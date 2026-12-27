# -*- coding: utf-8 -*-
"""Recherche (hors Blender) d'une position de la bielle droite qui passe a cote du verin, trappes fermees. Ne modifie pas cotes_train.py : tout se fait en memoire."""
import sys, math, itertools
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, cotes_train as K
np.set_printoptions(precision=3,suppress=True)
def seg(p0,p1,q0,q1):                                                            # distance entre deux segments
    best=9
    d1,d2,r=p1-p0,q1-q0,p0-q0; a,e,f=d1@d1,d2@d2,d2@r; c=d1@r; b=d1@d2; den=a*e-b*b
    s=np.clip((b*f-c*e)/den,0,1) if den>1e-9 else 0; t=(b*s+f)/e
    if t<0: t=0; s=np.clip(-c/a,0,1)
    elif t>1: t=1; s=np.clip((b-c)/a,0,1)
    return float(np.linalg.norm(p0+s*d1-q0-t*d2)),float(s),float(t)
def verin(phi):
    J=K.rx(phi,K.PIVOT); p1=K._pt(J,K.AXE_VERIN); o=np.array(K.VERIN_AR); return o,p1
for k in (1,.5,0):
    phi=K.angle_jambe(k); o,p1=verin(phi); print("verin sortie",k,"phi",round(phi,1),"arriere",o,"oeil",np.array(p1),"long",round(float(np.linalg.norm(p1-o)),2))
def essai(u,v,x,verbeux=False):
    b0,x0=dict(K.BIELLE_PORTE[-1]),K.MANIVELLE_X[-1]; K.BIELLE_PORTE[-1]=dict(u=u,v=v); K.MANIVELLE_X[-1]=x; c=-1
    try:
        D=K._pt(K.m_porte(c,K.ouverture(c)),K.accroche(c)); K._REPOS[c]=math.degrees(math.atan2(D[2]-K.ARBRE[2],K.ARBRE[1]-D[1])); K.L_BIELLE[c]=float(np.linalg.norm(K._bout(c,0)-D)); co=K._fermeture(c); r=[]
        for s in np.linspace(0,K.COURSE_ARBRE,25):
            # angle de jambe pour cette rotation
            lo,hi=K.ENGAGE,K.RENTREE
            for _ in range(40):
                m=(lo+hi)/2; lo,hi=(m,hi) if K.angle_arbre(m)<s else (lo,m)
            o,p1=verin(lo); d=K.angle_porte(c,s); A=K._pt(K.m_porte(c,d),K.accroche(c)); P=K._bout(c,s); w=(p1-o)/np.linalg.norm(p1-o); e=seg(A,P,o,o+w*7.35*2*K.R_VERIN); r.append((e[0]-K.R_VERIN-.18,s,e[1]*np.linalg.norm(P-A),e[2]))
        return co,min(r),K.L_BIELLE[c]
    finally: K.BIELLE_PORTE[-1]=b0; K.MANIVELLE_X[-1]=x0; c=-1; D=K._pt(K.m_porte(c,K.ouverture(c)),K.accroche(c)); K._REPOS[c]=math.degrees(math.atan2(D[2]-K.ARBRE[2],K.ARBRE[1]-D[1])); K.L_BIELLE[c]=float(np.linalg.norm(K._bout(c,0)-D))
print("COURSE",K.COURSE,"ouvertures",K.ouverture(1),K.ouverture(-1)); print("actuel",essai(2.0,1.8,-1.55))
R=[]
for u,v,x in itertools.product(np.arange(1.2,4.6,.2),(1.4,1.8,2.2),(-.9,-1.2,-1.55,-1.9,-2.3)):
    try: co,(j,s,z,t),L=essai(u,v,x)
    except Exception as e: continue
    R.append((round(j,3),round(float(u),2),v,x,round(co,1),round(L,2),round(s,1),round(z,2),round(t,2)))
R.sort(reverse=True); print("jeu, u, v, x levier, course droite, L, sigma du pire, z le long de la bielle, t")
for r in R[:18]: print(r)
print("--- a course proche de 79,5"); 
for r in [r for r in R if abs(r[4]-K.COURSE[1])<1.0][:12]: print(r)
