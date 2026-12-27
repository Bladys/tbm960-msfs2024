from m import *
import sys
sys.path.insert(0,T+"refonte/porte6/src"); import peau as K
o=a["PP_GARNITURE_HAUT"]; P,F=weld(o["V"],o["F"]); N,A,C=fn(P,F)
E=edges(F)
inc=sum(1 for x in E.values() if len(x)==2 and x[0][1]==x[1][1]); print("aretes a orientation incoherente",inc,"faces aire<0.01mm2",(A<.01).sum(),"min aire",A.min())
B=[k for k,x in E.items() if len(x)==1]
adj={}
for u,v in B: adj.setdefault(u,[]).append(v); adj.setdefault(v,[]).append(u)
seen=set()
for s in adj:
    if s in seen: continue
    st=[s];seen.add(s);L=[]
    while st:
        x=st.pop();L.append(x)
        for y in adj[x]:
            if y not in seen: seen.add(y);st.append(y)
    X=P[L]; q,e=K.vers_carte(X/25.4,"X") if False else K.vers_carte(X/25.4)
    l,d=K.C("vitre_porte").proche(q)
    ln=sum(np.linalg.norm(P[u]-P[v]) for u,v in B if u in set(L))
    print("boucle n",len(L),"long %.0f"%ln,"bbox",np.round(X.min(0)),np.round(X.max(0)),"abscisse vitre %.0f..%.0f"%(l.min(),l.max()),"dist vitre %.1f..%.1f"%(d.min(),d.max()),"e %.1f..%.1f"%(e.min(),e.max()))
