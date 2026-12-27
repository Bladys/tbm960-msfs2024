from levre_croise import *
T=levre(.255,.93); G=P["PP_GACHES|v"][P["PP_GACHES|t"]]; m=G[:,:,1].max(1)<20.5
def recule(T,r,c): c=np.array(c,float); s=sad(c[None])[0]; b=peau(*(s+[0,0,.5])[None].T)[0]-c; return T+b/np.linalg.norm(b)*r*IN
for rb,rh in ((13,7),(14,8),(15,9),(17,10),(19,12)):
    B={"basse":recule(G[m],rb,(21,17.8,-119.6)),"haute":recule(G[~m],rh,(19,24.3,-129.7))}
    for an in (0,.25,.5,.75,1,1.5,2,2.5,3): M=F.matrice(A,C,an*np.sign(w)); croise.rapport({"levre":F.applique(M,T.reshape(-1,3)).reshape(-1,3,3)},B,"recul %.1f %.1f, %.1f deg"%(rb,rh,an))
