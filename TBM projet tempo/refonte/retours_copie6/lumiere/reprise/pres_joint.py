# pres_joint.py essais... : marche reelle tout contre le joint, sans ajustement : medianes a 2-8 mm de part et d'autre, par endroit (signe : poste moins cabine), et aux memes joints les bandes 8-30
import sys; sys.path[:0]=["refonte/retours_copie6/lumiere/reprise"]; import numpy as np, joint_fin as J
G=J.geo()
for e in sys.argv[1:]:
    A=J.lit(G,e); r=[]
    for q in G["Q"]:
        _,p,_,_,g,y,s,lat=q; v=[]
        for lo,hi in ((.002,.008),(.008,.014),(.014,.03)):
            x=[A[g][lat&(y==c)&(s*c>=lo)&(s*c<hi)] for c in (1,-1)]; v+=[np.median(k) if len(k)>3 else np.nan for k in x]
        r.append((q[0],p,v))
    print("==",e)
    for z in J.ZO+("tous",):
        V=np.array([v for a,p,v in r if z in (a,"tous")]); 
        if len(V): 
            d=[(V[:,2*i]-V[:,2*i+1])/np.maximum(V[:,2*i],V[:,2*i+1]) for i in range(3)]; print("  %-10s"%z," | ".join("%s mm n %3d |med| %4.1f %% signe %+5.1f %% >10%% %3.0f %%"%(n,np.isfinite(x).sum(),100*np.nanmedian(abs(x)),100*np.nanmedian(x),100*np.nanmean((abs(x)>.1)[np.isfinite(x)])) for n,x in zip(("2-8","8-14","14-30"),d)))
