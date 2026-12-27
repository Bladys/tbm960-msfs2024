from mes import *
n=lambda p:sum(len(f)-2 for f in p.f); D={}
for c in (1,-1):
    a,b,_=PC.tirant_porte(c); D["tirants"]=D.get("tirants",0)+n(a)+n(b); D["ferrures"]=D.get("ferrures",0)+n(PC.ferrures_tirant(c)); D["crochets"]=D.get("crochets",0)+n(PC.crochet_tirant(c)); D["raidisseurs"]=D.get("raidisseurs",0)+n(PC.raidisseurs(c))
a,b=PC.cadre_joints(); D["cadre"]=n(a); D["joint"]=n(b); D["poutre"]=n(PA.longeron()); q=PC.loquets(); D["loquets"]=n(q["PORTE_G"])+n(q["PORTE_D"]); print(os.path.basename(SRC),D,"total",sum(D.values()))
