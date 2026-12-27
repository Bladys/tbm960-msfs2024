from mes import *
T=PA._struts(1); a,b=[np.array(q,float) for q in T["noeud"]]; u=(b-a)/np.linalg.norm(b-a); R=PA.R_BRAS if hasattr(PA,'R_BRAS') else .55
h0,h1=[np.array(q,float) for q in T["haut"]]; b0,b1=[np.array(q,float) for q in T["bas"]]
def dist(P,a,b):
    t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(P-(a+t*(b-a)))
for s in (65.2,66.6,67.5,68.4,69.0):
    out=[]
    for l in np.arange(13,20,.5):
        for d in np.arange(.14,1.6,.02):
            P=PC.pt(s,l,1,d)
            if dist(P,a,b)<.68 or dist(P,h0,h1)<R+.02 or dist(P,b0,b1)<R+.02: out.append((round(float(l),1),round(float(d),2))); break
    print(s,out)
