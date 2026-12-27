import sys, numpy as np
sys.argv=["ecart.py","avant/m0.npz","sortie/m2.npz",""]
src=open("ecart.py",encoding="utf-8").read().split("for n in sys.argv[3]")[0]; exec(src)
for n,s0,s1 in (("CAPOT_AV_INF_INT",0,30),("CAPOT_AV_INF",0,30),("CAPOT_AV_SUP",0,40),("VIROLE_AR",69.3,74)):
    for a,b,mot in ((A,B,"disparu"),(B,A,"apparu")):
        Ta,Tb=surf(a,n),surf(b,n); P,_=echant(Ta,.12); s=-3.85-P[:,2]; k=(s>s0)&(s<s1); 
        if n=="VIROLE_AR": k&=np.abs(P[:,0])>9
        P=P[k]; Q,iq=echant(Tb,.07); K=cKDTree(Q); d,j=K.query(P,k=40); best=np.full(len(P),9e9)
        for c in range(40): best=np.minimum(best,dist_tri(P,Tb[iq[j[:,c]]]))
        o=np.argsort(-best)[:5]; print("%-18s %-8s ecart max %.3f, 99,9e centile %.4f"%(n,mot,best.max(),np.quantile(best,.999)),[P[i].round(1).tolist() for i in o])
