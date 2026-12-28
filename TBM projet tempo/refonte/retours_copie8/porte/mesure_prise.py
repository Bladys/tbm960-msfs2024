import sys; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]; import numpy as np, pieces6_prise as PR, pieces6_fente as PF
IN=25.4
for cote in (1,-1):
    m,l,x,n=PR._ordinaire(cote); G=m.V.reshape(12,n+1,3)[:, :n]; g=(x>250)&(x<520) if cote>0 else (x>1530)&(x<1820); ix=np.flatnonzero(g); print(cote,"colonnes",len(ix),"largeur",(np.linalg.norm(np.diff(G[:,ix],axis=0),axis=2).sum(0)*IN).round(1)[::3], "y",G[0,ix,1].round(1)[::3],"x",x[ix].round()[::3])
    if cote>0:
        U=np.linspace(0,1,12); s=np.r_[np.zeros((1,len(ix))),np.cumsum(np.linalg.norm(np.diff(G[:,ix],axis=0),axis=2),0)]*IN
        for nom,p in (("f1",(21.63,21.10,-129.56)),("f2",(21.69,20.25,-128.85)),("f3",(22.99,19.66,-126.16)),("f4",(23.23,18.97,-125.16)),("e1",(21.26,21.46,-129.70)),("e2",(20.76,21.30,-127.65)),("e3",(21.17,20.15,-126.42)),("e4",(21.43,19.15,-125.03)),("i1",(21.45,20.49,-128.88)),("i2",(21.22,20.42,-127.26)),("i3",(21.56,19.43,-126.0)),("i4",(21.76,18.37,-124.26))):
            b=(9e9,)
            for a in np.linspace(0,1,9):
                Q=G[:,ix[:-1]]*(1-a)+G[:,ix[1:]]*a
                for c in np.linspace(0,1,9): q=Q[:-1]*(1-c)+Q[1:]*c; d=np.linalg.norm(q-np.array(p),axis=2); j,i=np.unravel_index(d.argmin(),d.shape); b=min(b,(d[j,i]*IN,x[ix[i]]*(1-a)+x[ix[i+1]]*a,s[j,i]*(1-c)+s[j+1,i]*c))
            print(nom,"ecart %.1f  x %.0f  s %.1f"%b)
