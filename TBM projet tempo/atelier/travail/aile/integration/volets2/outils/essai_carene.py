import sys, math; sys.dont_write_bytecode=True
W0="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W0+"commun",W0+"aile"]
import numpy as np, cotes_aile as G, mouv_aile_mecavolet as V
from PIL import Image, ImageDraw
g=dict(np=np,math=math,G=G); exec(open(sys.argv[1],encoding="utf8").read(),g)
coque=g["coque"]; S=[]
for k in "ICE":
    s=g["SECTIONS"][k]; D=G.CARENAGES[k]; w,p=(D["t"][1]-D["t"][0])/2,D["prof"]; X=s*(w,p); d=np.diff(X,axis=0); f=np.degrees(np.unwrap(np.arctan2(d[:,1],d[:,0]))); print(k,"section",len(s)-1,"segments, angle max %.1f deg, long. %.1f..%.1f mm"%(np.abs(np.diff(f)).max(),np.linalg.norm(d,axis=1).min(),np.linalg.norm(d,axis=1).max()), "ecart au releve max %.2f mm"%max(np.linalg.norm(X-np.array(q)*(w,p),axis=1).min() if 0 else min(np.linalg.norm((X[i]+(X[i+1]-X[i])*np.clip(((np.array(q)*(w,p)-X[i])@(X[i+1]-X[i]))/((X[i+1]-X[i])@(X[i+1]-X[i])),0,1))-np.array(q)*(w,p)) for i in range(len(X)-1)) for q in g["SECTION"][k]))
    for m in ("fixe","mobile"):
        P=coque(k,m); n=P.shape[0]; print("  ",m,P.shape,"s base",P[:,0,0].round(1).tolist())
        # angles entre facettes voisines
        a=P[1:,:-1]-P[:-1,:-1]; b=P[:-1,1:]-P[:-1,:-1]; N=np.cross(P[1:,1:]-P[:-1,:-1],P[1:,:-1]-P[:-1,1:]); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9)
        c1=np.degrees(np.arccos(np.clip((N[1:]*N[:-1]).sum(2),-1,1))); c2=np.degrees(np.arccos(np.clip((N[:,1:]*N[:,:-1]).sum(2),-1,1)))
        print("     angle entre facettes le long des s : max par station",c1.max(1).round(1).tolist()); print("     angle le long de la section : max par station",c2.max(1).round(1).tolist())
P=coque("I","mobile")
# bout du rail I dans la coque : marge t
C=np.array([q[:2] for q in V.RI["contour"]]); C=C[C[:,0]>250]
def t_en(P,s,h,cote):
    jq=P.shape[1]//2; J=range(0,jq+1) if cote==0 else range(jq,P.shape[1]); L=[]
    for j in J:
        x=P[:,j,0]; 
        if s>x.max(): continue
        L.append((np.interp(s,x,P[:,j,1]),np.interp(s,x,P[:,j,2])))
    L=np.array(sorted(L)); return float(np.interp(h,L[:,0],L[:,1])) if len(L) else None
print("rail I : (s,h) -> flanc fuselage / bout d'aile (t), rail de -7 a 7 mm"); 
for s,h in C[np.argsort(C[:,1])]: print("  %.1f %.1f : %s %s"%(s,h,*("%.1f"%v if v is not None else "hors" for v in (t_en(P,s,h,0),t_en(P,s,h,1)))))
for k,R in (("E",V.RE),):
    P=coque(k,"mobile"); C=np.array([q[:2] for q in R["contour"]]); C=C[C[:,0]>170]
    print("rail",k)
    for s,h in C[np.argsort(C[:,1])]: print("  %.1f %.1f : %s %s"%(s,h,*("%.1f"%v if v is not None else "hors" for v in (t_en(P,s,h,0),t_en(P,s,h,1)))))
# dessin : vue de cote, de dessous, de l'arriere
im=Image.new("RGB",(2100,1500),"white"); d=ImageDraw.Draw(im)
for i,k in enumerate("ICE"):
    F,M=coque(k,"fixe"),coque(k,"mobile"); y0=[430,330,300][i]
    for P,c in ((F,(0,0,0)),(M,(180,0,0))):
        for a in range(P.shape[0]):
            d.line([(20+(q[0]+400)*1.15,20+i*490+(y0-q[1])*1.15) for q in P[a]],fill=c); d.line([(980+(q[0]+400)*1.15,120+i*490-q[2]*1.15) for q in P[a]],fill=c)
        for j in range(0,P.shape[1],2): d.line([(20+(q[0]+400)*1.15,20+i*490+(y0-q[1])*1.15) for q in P[:,j]],fill=c); d.line([(980+(q[0]+400)*1.15,120+i*490-q[2]*1.15) for q in P[:,j]],fill=c)
    for a in range(M.shape[0]): d.line([(1950-q[2]*1.6,60+i*490+(y0-q[1])*1.6) for q in M[a]],fill=(180,0,0))
im.save(sys.argv[2])
