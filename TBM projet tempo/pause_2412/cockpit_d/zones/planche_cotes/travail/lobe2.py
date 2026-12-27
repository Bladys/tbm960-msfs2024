from lobe import *
n0,vb,t=-1.5,-263.,.23
print(compare(n0,vb,t))
g=np.r_[np.arange(-292,-266,2.),-267]; g=np.sort(g)
for nom,J in (("gauche",G),("droite",R)):
    P={k:leve(k,J[k],n0,vb,t) for k in J}; L={k:np.interp(g,P[k][np.argsort(P[k][:,1])][:,1],P[k][np.argsort(P[k][:,1])][:,0],left=np.nan,right=np.nan) for k in P}
    print(nom); [print("  v %.0f"%v," ".join("%s %7.1f"%(k,L[k][i]) for k in L)," moyenne E,D %.1f"%np.nanmean([L["E"][i],L["D"][i]])) for i,v in enumerate(g)]
print("poche E", leve("E",[(-331,-268.7),(-314,-268.7),(-310.7,-272),(-311.5,-280),(-313,-287),(-315,-289.3),(-334,-289.3),(-335.8,-287),(-335.2,-280),(-334.5,-273)],n0,vb,t).round(1).tolist())
print("poche A", leve("A",[(-326.5,-274),(-326.5,-285),(-324,-287.3),(-309.5,-283)],n0,vb,t).round(1).tolist())
print("bague D", leve("D",[(-324.5,-279.5),(-309.5,-279.5),(-317,-272),(-317,-287),(-319.8,-278.2),(-313,-278.2)],n0,vb,t).round(1).tolist())
print("bague E (bord droit, haut, bas, bord gauche du fut)", leve("E",[(-315.3,-280.5),(-321,-272.3),(-321,-288),(-334.8,-280.5)],n0,vb,t).round(1).tolist())
# gousset pres de la console
px=9; u0=-215; v1=vc=(4.6-13.52)*25.547
Q=dict(E=[(335,352),(430,362),(520,378),(600,402),(690,430),(740,452),(800,487),(860,527),(905,560)],B=[(334,352),(424,356),(524,364),(624,382),(724,410),(824,447),(919,497)],D=[(335,352),(430,355),(500,361),(600,384),(700,417),(800,459),(900,499),(945,514)])
P={k:leve(k,[(u0+a/px,v1-b/px) for a,b in Q[k]],n0,vb,t) for k in Q}; gu=np.arange(-180,-104,8.)
for u in gu: print("  u %.0f x %.2f"%(u,-u/25.4)," ".join("%s %7.1f"%(k,np.interp(u,P[k][:,0],P[k][:,1],left=np.nan,right=np.nan)) for k in P)," y moyen %.2f"%(13.52+np.nanmean([np.interp(u,P[k][:,0],P[k][:,1],left=np.nan,right=np.nan) for k in P])/25.547))
