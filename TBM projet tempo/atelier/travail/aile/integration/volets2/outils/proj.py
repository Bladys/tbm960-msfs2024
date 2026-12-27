import sys; sys.dont_write_bytecode=True
W0="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W0+"commun",W0+"aile",W0+"travail/aile/peau"]
import json,numpy as np, cotes_aile as G, superpose as S
C=json.load(open(W0+"travail/aile/integration/volets2/outils/cams.json"))
def pc(n,X):
    c=C[n]; R,o=np.array(c["R"]),np.array(c["pos"]); d=(np.atleast_2d(X)-o)@R.T; u,v=d[:,0]/d[:,2],d[:,1]/d[:,2]; g=1+c.get("k1",0)*(u*u+v*v); return np.stack([c["cx"]+c["f"]*g*u,c["cy"]+c["f"]*g*v],1)
if __name__=="__main__":
    f,p,o=S.camera("dga"); print("camera dga : position",o)
    for k in "ICE":
        for s in (-100,0,100,200,300):
            X=G.RAILS[k].pt(s,300 if k=="I" else (290 if k=="C" else 262),0); print(k,s,"superpose",p(X).round(0)[0],"dga",pc("dga",X).round(0)[0],"dga2",pc("dga2",X).round(0)[0])
