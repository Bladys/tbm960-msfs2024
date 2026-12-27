import numpy as np, runpy
from scipy.optimize import brentq
m=runpy.run_path(r"H:\TBM 980\TBM 960\TBM projet tempo\travail\ail_angles.py",run_name="x")
at,arm=m["at"],m["arm"]
def etude(nom,avant,arriere,aav,aar,BF,BA):
    q0=at(avant,0,arm(aav)); q1=at(arriere,0,arm(aar))
    beta=np.arctan2(q0[2]-q1[2],q1[0]-q0[0])
    def zray(uv,X): return at(uv,0,X)[2]
    print(f"--- {nom} : pente peau {np.degrees(beta):.1f} deg, corde logement {np.hypot(q1[0]-q0[0],q1[2]-q0[2])*1000:.0f} mm")
    for b in (beta,np.radians(11.2)):
        for c in (0.070,0.075):
            for hf,hd in ((0.0,0.0),(0.37*c,0.15*c),(0.30*c,0.15*c),(0.45*c,0.15*c),(0.37*c,0.25*c)):
                def pt(d,s0,n0):
                    s=-hf+(s0*np.cos(d)-n0*np.sin(d)); n=-hd+(s0*np.sin(d)+n0*np.cos(d))
                    return q0[0]+s*np.cos(b)+n*np.sin(b), q0[2]-s*np.sin(b)+n*np.cos(b)
                def f(d,uv,s0):
                    X,Z=pt(d,s0,hd); return Z-zray(uv,X)
                r=[]
                for uv,s0 in ((BF,hf+c),(BA,hf)):
                    try: r.append(np.degrees(brentq(lambda d:f(d,uv,s0),np.radians(-20),np.radians(80))))
                    except ValueError: r.append(float("nan"))
                print(f"  pente {np.degrees(b):4.1f} corde {c*1000:.0f} axe {hf*1000:4.0f} mm devant, {hd*1000:4.0f} mm dessous : braquage d'apres BF {r[0]:5.1f}, d'apres BA {r[1]:5.1f}")
etude("bout exterieur",(1058,1997),(1052,2004),-165.5,-168.6,(1056,1981),(1058.5,1992))
etude("bout interieur",(1583,2039),(1584,2048.5),-167.6,-170.7,(1585,2022.5),(1585.5,2034.5))
