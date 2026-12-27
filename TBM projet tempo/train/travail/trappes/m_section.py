# -*- coding: utf-8 -*-
"""Hauteur du plateau et distance de son arete basse au bord libre, cherchees ensemble sur les deux portes de 3l95vt/12_ie3knv et sur z1ljcq : cout en px (ecart quadratique moyen, apres correction du bord libre lu sur la meme photo)."""
import io, contextlib, json
with contextlib.redirect_stdout(io.StringIO()):
    from m_pied import *
AL=np.array([(880,582),(870,620),(860,660),(850,700),(840,740),(830,785),(823,815)],float); AR=np.array([(193,598),(215,632),(240,668),(270,711),(300,752),(340,812)],float)
def moyen(P,L): return ecart(P,L)
eL=np.mean(ecart(GN[1:4],ligne(1,.03,.085,bs))); eR=np.mean(ecart(DN[1:5],ligne(-1,.03,.085,bs))); print("decalage du bord libre : gauche %.1f px, droite %.1f px"%(eL,eR))
R=json.load(open("cam900.json"))
def p900(k,P):
    q=R[k]; Q=(np.atleast_2d(P)-np.array(q["C"]))@np.array(q["M"]).T; w=Q[:,:2]/Q[:,2:]; r2=(w**2).sum(1,keepdims=True); return np.array([640,360.])+q["f"]*w*(1+q["k1"]*r2)
uf=lambda a:5.95+(-a-45.05)*.75/42.25-.03
A9_=np.array([(800,487),(750,500),(700,511),(650,525)],float); P9=np.array([(800,513),(740,522),(660,536)],float)
def l900(k,x,v): return p900(k,np.array([(a,uf(a)-(x-.03),v) for a in np.linspace(-80,-60,40)]))
def tab(nom,PL,PR,P9_):
    print(nom); C={}
    for v in np.arange(.10,1.31,.05):
        for x in np.arange(.2,2.31,.05):
            a=ecart(PL,ligne(1,x,v,bs))-eL; b=ecart(PR,ligne(-1,x,v,bs))-eR; c=[ecart(P9_,l900(k,x,v)) for k in (0,1)]
            C[(round(v,2),round(x,2))]=[np.sqrt(np.mean(np.square(t))) for t in (a,b,c[0],c[1])]+[a.mean(),b.mean(),c[0].mean(),c[1].mean()]
    for n,idx in (("960 G+D",(0,1)),("960 G",(0,)),("960 D",(1,)),("960 G+D + 900 (f327)",(0,1,2)),("960 G+D + 900 (f662)",(0,1,3))):
        S=sorted(C.items(),key=lambda t:sum(t[1][i]**2 for i in idx))[:4]; print("  %-24s"%n," | ".join("v %.2f x %.2f (%s px)"%(k[0],k[1]," ".join("%.1f"%q[i] for i in idx)) for k,q in S))
    for v in (.55,.60,.65,.70,.80,.90,1.0,1.1):
        k,q=min(((k,q) for k,q in C.items() if k[0]==round(v,2)),key=lambda t:t[1][0]**2+t[1][1]**2+t[1][2]**2); print("   a v %.2f : x %.2f, ecarts rms G %.1f D %.1f 900 %.1f/%.1f ; moyens %s"%(v,k[1],*q[:4]," ".join("%+.1f"%t for t in q[4:])))
tab("ARETE BASSE DU PLATEAU",AL,AR,A9_); tab("PIED DE LA RAMPE",G,D[1:],P9)
