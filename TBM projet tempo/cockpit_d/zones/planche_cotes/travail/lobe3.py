from lobe import *
n0,vb,t=-1.5,-266.5,.26
print(compare(n0,vb,t))
g=np.arange(-293,-267.4,1.0)
E={}
for nom,J in (("gauche",G),("droite",R)):
    P={k:leve(k,J[k],n0,vb,t) for k in J}; E[nom]=np.array([np.nanmean([np.interp(v,P[k][np.argsort(P[k][:,1])][:,1],P[k][np.argsort(P[k][:,1])][:,0],left=np.nan,right=np.nan) for k in ("E","D")]) for v in g])
for v,a,b in zip(g,E["gauche"],E["droite"]): print("v %.0f gauche %.1f droite %.1f milieu %.1f demi %.1f"%(v,a,b,(a+b)/2,(b-a)/2))
print("poche", leve("E",[(-331,-268.7),(-314,-268.7),(-310.7,-272),(-311.5,-280),(-313,-287),(-315,-289.3),(-334,-289.3),(-335.8,-287),(-335.2,-280),(-334.5,-273)],n0,vb,t)[:,:2].round(1).tolist())
print("bague D", leve("D",[(-317,-279.5),(-316.4,-278.2)],n0,vb,t).round(1).tolist()," E front", leve("E",[(-315.3,-280.5),(-321,-272.3),(-321,-288)],n0,vb,t).round(1).tolist())
px=9; u0=-215; v1=(4.6-13.52)*25.547
Q=dict(E=[(335,352),(430,362),(520,378),(600,402),(690,430),(740,452),(800,487),(860,527),(905,560)],B=[(334,352),(424,356),(524,364),(624,382),(724,410),(824,447),(919,497)],D=[(335,352),(430,355),(500,361),(600,384),(700,417),(800,459),(900,499),(945,514)])
P={k:leve(k,[(u0+a/px,v1-b/px) for a,b in Q[k]],n0,vb,t) for k in Q}
Qd=dict(D=[(110,-284),(120,-280),(130,-274.8),(140,-271.6),(150,-269.4),(160,-268)],A=[(107,-286),(120,-280),(130,-275),(140,-271.5),(150,-269),(160,-267.6)],B=[(104.5,-288),(120,-279.5),(130,-274.8),(140,-271.2),(150,-268.8),(160,-267.3)])
Pd={k:leve(k,Qd[k],n0,vb,t) for k in Qd}
for u in (107,112,117,122,127,132,137,142,147,152,157,162,167,172): print("  |u| %d x %.2f"%(u,u/25.4)," gauche"," ".join("%s %.1f"%(k,np.interp(-u,P[k][:,0],P[k][:,1],left=np.nan,right=np.nan)) for k in P)," droite"," ".join("%s %.1f"%(k,np.interp(u,Pd[k][:,0],Pd[k][:,1],left=np.nan,right=np.nan)) for k in Pd))
