# -*- coding: utf-8 -*-
"""Nez : crete (haut de la rampe avant) et pied, (b, v) cherches ensemble sur les deux portes, le bord avant lu sur la meme photo servant de zero."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_pied import *
CR=np.array([(155,415),(161,437),(166,460),(171,490),(177,520),(183,555),(190,585)],float); CL=np.array([(877,400),(877,420),(877.5,450),(877.5,480),(878,520),(879,560)],float)
FR=np.array([(116,400),(125,440),(133,490),(143,540),(152,590)],float); FL=np.array([(920,400),(919,440),(918.5,480),(919,520),(921,560)],float)
# bord avant : limite blanc/noir (v = .085, b = 0)
BR=np.array([(101,400),(107,440),(114,490),(121,540),(130,590)],float)
us=np.linspace(1.0,5.6,40)
def trav(c,b,v): return np.array([q(c,u,v,-45.05-b) for u in us])
def ec(P,L): return ecart(P,L)
for n,P,c in (("crete D",CR,-1),("crete G",CL,1),("pied D",FR,-1),("pied G",FL,1)):
    print(n," ".join("b%.2f v%.2f:%+.1f"%(b,v,ec(P,trav(c,b,v)).mean()) for b,v in ((2.11,.65),(2.11,.85),(1.8,.65),(1.8,.85),(1.4,.85),(.97,.14),(.97,.22),(.7,.22))))
def tab(nom,PL,PR,B,V,dl=0,dr=0):
    C={}
    for v in V:
        for b in B:
            a=ec(PL,trav(1,b,v))-dl; d=ec(PR,trav(-1,b,v))-dr; C[(round(v,2),round(b,2))]=(np.sqrt(np.mean(a**2)),np.sqrt(np.mean(d**2)),a.mean(),d.mean())
    S=sorted(C.items(),key=lambda t:t[1][0]**2+t[1][1]**2)[:6]; print(nom," | ".join("v %.2f b %.2f (%.1f %.1f)"%(k[0],k[1],r[0],r[1]) for k,r in S))
    for v in V[::2]:
        k,r=min(((k,r) for k,r in C.items() if k[0]==round(v,2)),key=lambda t:t[1][0]**2+t[1][1]**2); print("   a v %.2f : b %.2f, G %.1f D %.1f moyens %+.1f %+.1f"%(v,k[1],*r))
for dl,dr in ((0,0),(-1.2,4.5)):
    print("decalages",dl,dr); tab("CRETE",CL,CR,np.arange(.8,3.6,.1),np.arange(.45,1.21,.05),dl,dr); tab("PIED",FL,FR,np.arange(.2,1.9,.1),np.arange(.08,.45,.04),dl,dr)
