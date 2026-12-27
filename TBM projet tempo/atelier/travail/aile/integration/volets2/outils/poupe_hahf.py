import sys; sys.dont_write_bytecode=True
W0="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W0+"commun",W0+"aile"]; D=W0+"travail/aile/mecavolet/"
import numpy as np, cotes_aile as G, mouv_aile_mecavolet as V
np.set_printoptions(suppress=True,precision=1,linewidth=230)
c=np.load(D+"camHAHF.npy"); p,O=c[:7],c[7:]; src=open(D+"camera3.py",encoding="utf-8").read(); g=dict(np=np,G=G,O=O)
for deb in ("def H(","def proj(","MOB = "):
    i=src.index("\n"+deb)+1; j=i
    while True:
        j=src.index("\n",j)+1
        if j>=len(src) or not src[j] in " \t": break
    exec(src[i:j],g)
H,proj,MOB=(g[n] for n in ("H","proj","MOB")); from scipy.optimize import least_squares
for k in "ECI":
    q0=proj(p,H(k,np.array([[200,200,0.],[210,200,0],[200,210,0],[200,200,10]]))); print(k,"px pour 10 mm : s",q0[1]-q0[0]," h",q0[2]-q0[0]," t",q0[3]-q0[0])
    P=V.coque(k,"mobile"); A=P[-1][:17]; W=proj(p,H(k,A)); M=np.array(MOB[k])[3:]
    print("   photo -> (s, h) dans le plan de l'arete t =",V.ARETE[k]," :",[tuple(np.round(least_squares(lambda q:(proj(p,H(k,np.array([[q[0],q[1],V.ARETE[k]]])))[0]-u),(280,250)).x,1)) for u in M]); print("   arete du modele (s, h) :",[tuple(np.round(a[:2],1)) for a in A[::2]])
