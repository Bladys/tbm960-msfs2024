# -*- coding: utf-8 -*-
"""Section du bord bas par stations : (x, v) de l'arete du plateau et du pied de rampe qui tombent sur les lignes lues des DEUX portes a la fois, le bord libre local servant de zero."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from m_pied import *
from scipy.optimize import least_squares
AL=np.array([(884,565),(880,582),(870,620),(860,660),(850,700),(840,740),(830,785),(823,815)],float); AR=np.array([(188,590),(193,598),(215,632),(240,668),(270,711),(300,752),(340,812),(385,873)],float)
FL_=np.array([(922,612),(917,622),(910,650),(900,685),(885,740),(868,800),(855,850)],float); FR_=np.array([(160,626),(168,640),(200,700),(225,731),(250,763),(300,830),(350,898)],float)
EL=np.array([(938,645),(936,655),(925,690),(910,735),(893,790),(875,845)],float); ER=np.array([(146,666),(150,672),(180,710),(220,762),(260,812),(300,862),(340,914)],float)
def d_(p,L):                                       # distance signee du point projete p a la ligne lue L (prolongee)
    best=None
    for i in range(len(L)-1):
        w=L[i+1]-L[i]; t=((p-L[i])@w)/(w@w); t=np.clip(t,-9 if i==0 else 0,9 if i==len(L)-2 else 1); e=p-(L[i]+t*w); s=np.sign(w[0]*e[1]-w[1]*e[0]); h=np.hypot(*e)
        if best is None or h<abs(best): best=s*h
    return best
def pr(c,x,v,b): return q(c,K.x_charniere(-45.05-b)-x,v,-45.05-b)
for corr in (1,0):
    print("avec correction locale du bord libre" if corr else "sans correction")
    for b in (2.5,4,6,8,10,12,14,16):
        dl,dr=(d_(pr(1,.03,.085,b),EL),d_(pr(-1,.03,.085,b),ER)) if corr else (0,0); r=[]
        for L,R in ((AL,AR),(FL_,FR_)):
            s=least_squares(lambda z:[d_(pr(1,z[0],z[1],b),L)-dl,d_(pr(-1,z[0],z[1],b),R)-dr],[1.1,.6]); r.append((*s.x,np.abs(s.fun).max()))
        print("  b %4.1f  bord %+.1f %+.1f px | arete x %.2f v %.2f (reste %.1f) | pied x %.2f v %.2f (reste %.1f)"%(b,dl,dr,*r[0],*r[1]))
