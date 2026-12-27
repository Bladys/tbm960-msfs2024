import sys; sys.path.insert(0,sys.argv[1])
exec(open(sys.argv[1]+"/tri2.py").read().split("paires=[")[0])
c2=charge2("980g.pkl")
def t(n,l,x0=(4,-.1,-.05)):
    r=least_squares(lambda q:np.concatenate([(k.proj(q)-np.array(p,float))*w for k,p,w in l]),x0); print(f"   {n:44s} bras {r.x[0]:.3f} y {r.x[1]:+.3f} Z {r.x[2]:+.3f} ecart {np.abs(r.fun).max():.1f}")
t("lame = languette (bas milieu)",[(A,(2424,1505),1.),(c2,(3932,1913.5),2.)])
t("lame = languette (bas AV)",[(A,(2428,1505.5),1.),(c2,(3924,1914.5),2.)])
t("lame = languette (bas AR)",[(A,(2419,1503),1.),(c2,(3942,1910),2.)])
t("coffret = languette (coin AV bas)",[(A,(2607,1508),1.),(c2,(3924,1914.5),2.)])
t("coffret = languette (coin AR bas)",[(A,(2508,1499),1.),(c2,(3942,1910),2.)])
t("coffret AR bas = languette AV",[(A,(2508,1499),1.),(c2,(3924,1914.5),2.)])
# ou tomberait la lame / le coffret sur N980DH pour divers y ?
for nom,p in (("lame bas",(2424,1505)),("coffret AV bas",(2607,1508)),("coffret AR bas",(2508,1499)),("coude du tube",(2555,1517)),("bout AR du tube",(2476,1506))):
    for y in (.1,0,-.1,-.2,-.3):
        r=least_squares(lambda q:A.proj((q[0],y,q[1]))-np.array(p,float),(3.9,0.)); q=c2.proj((r.x[0],y,r.x[1])); print(f"   {nom:18s} y {y:+.1f} bras {r.x[0]:.3f} Z {r.x[1]:+.3f} -> N980DH ({q[0]:.0f},{q[1]:.0f})")
# train avant : rappel bras officiel roue 2.275 ; ventre a Z=0 vers 3.8 : silhouette
