"""apres integration : forme des coques lue dans mouv_aile_mecavolet.py ; angles, sens, bout des rails, dessin"""
import sys, math; sys.dont_write_bytecode=True
W0="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W0+"commun",W0+"aile"]
import numpy as np, cotes_aile as G, mouv_aile_mecavolet as V
from PIL import Image, ImageDraw
np.set_printoptions(suppress=True,precision=1,linewidth=230)
for k in "ICE":
    s=V.SECTIONS[k]; D=G.CARENAGES[k]; w,p=(D["t"][1]-D["t"][0])/2,D["prof"]; X=s*(w,p); d=np.diff(X,axis=0); f=np.degrees(np.unwrap(np.arctan2(d[:,1],d[:,0]))); print(k,"section",len(s)-1,"segments, angle max %.1f deg, longueurs %.1f a %.1f mm"%(np.abs(np.diff(f)).max(),np.linalg.norm(d,axis=1).min(),np.linalg.norm(d,axis=1).max()))
    for m in ("fixe","mobile"):
        P=V.coque(k,m); N=np.cross(P[1:,1:]-P[:-1,:-1],P[1:,:-1]-P[:-1,1:]); ar=np.linalg.norm(N,axis=2)/2; N/=np.maximum(2*ar[...,None],1e-9); q=lambda A,B,a,b:np.degrees(np.arccos(np.clip((A*B).sum(2),-1,1)))*((a>.3)&(b>.3))
        c1=q(N[1:],N[:-1],ar[1:],ar[:-1]); c2=q(N[:,1:],N[:,:-1],ar[:,1:],ar[:,:-1]); print("   %-6s le long des s"%m,c1.max(1).round(0)); print("          le long de la section",c2.max(1).round(0))
def t_en(P,s,h,cote):
    jq=P.shape[1]//2; L=[]
    for j in (range(0,jq+1) if cote==0 else range(jq,P.shape[1])):
        x=P[:,j,0]
        if s<=x.max(): L.append((np.interp(s,x,P[:,j,1]),np.interp(s,x,P[:,j,2])))
    L=np.array(sorted(L)); return float(np.interp(h,L[:,0],L[:,1])) if len(L) else float("nan")
for k,R,s0 in (("I",V.RI,250),("E",V.RE,170)):
    P=V.coque(k,"mobile"); C=np.array([q[:2] for q in R["contour"]]); C=C[C[:,0]>s0]; print("rail",k,"(+-7 mm) : flancs exterieurs au droit du bout",[(round(s),round(h),round(t_en(P,s,h,0),1),round(t_en(P,s,h,1),1)) for s,h in C[np.argsort(C[:,1])]])
im=Image.new("RGB",(2100,1500),"white"); d=ImageDraw.Draw(im)
for i,k in enumerate("ICE"):
    M=V.coque(k,"mobile"); y0=[430,330,300][i]; c=(180,0,0); e=3.0; s0=float(M[-1,0,0])-330
    for a in range(M.shape[0]):
        d.line([(20+(q[0]-s0)*e*.62,20+i*490+(y0-q[1])*e*.9) for q in M[a]],fill=c); d.line([(760+(q[0]-s0)*e*.62,180+i*490-q[2]*e*.9) for q in M[a]],fill=c); d.line([(1750-q[2]*e*.9,60+i*490+(y0-q[1])*e*.9) for q in M[a]],fill=c)
    for j in range(0,M.shape[1]): d.line([(20+(q[0]-s0)*e*.62,20+i*490+(y0-q[1])*e*.9) for q in M[:,j]],fill=(0,0,160)); d.line([(760+(q[0]-s0)*e*.62,180+i*490-q[2]*e*.9) for q in M[:,j]],fill=(0,0,160) if j<=M.shape[1]//2 else (0,130,0))
im.save(sys.argv[1])
