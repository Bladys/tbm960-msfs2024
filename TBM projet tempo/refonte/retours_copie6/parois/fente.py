# fente.py [cabine.gltf d'essai] : ou voit-on a travers le sol, a la verticale, de a -153 a -150.5 ?
import sys,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; D=sys.argv[1] if len(sys.argv)>1 else None; sys.path.insert(0,T+"refonte/exterieur/travail")
import rendu; PR=T+"cockpit_d/integration/final/projet/"; rendu.PROJET=PR
S=[rendu.Scene(m,{},livree=None,niveau=0,dossier=d,q=64) for m,d in ((["FUSELAGE","PORTES","COCKPIT"],PR+"model"),(["CABINE"],D or PR+"model"))]
P=np.concatenate([s.P for s in S])/.0254; G=np.concatenate([s.G for s in S]); P=P[(G[:,1]>.05)&(P[:,:,1].max(1)<-5)&(P[:,:,2].max(1)>-153)&(P[:,:,2].min(1)<-150.5)]
A,B,C=[P[:,i][:,[0,2]] for i in range(3)]; det=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(B[:,1]-A[:,1])*(C[:,0]-A[:,0]); xs=np.arange(-17,17,.05)+.013
for a in (-151.55,-151.595,-151.605,-151.61,-151.615,-151.625,-151.7,-152.39,-152.41):
    q=np.stack([xs,np.full(len(xs),a)],1)[:,None]; u=((q[...,0]-A[:,0])*(C[:,1]-A[:,1])-(q[...,1]-A[:,1])*(C[:,0]-A[:,0]))/det; v=((B[:,0]-A[:,0])*(q[...,1]-A[:,1])-(B[:,1]-A[:,1])*(q[...,0]-A[:,0]))/det; ok=((u>=0)&(v>=0)&(u+v<=1)).any(1)
    print("a %.3f : %.1f %% de la largeur sans rien dessous"%(a,100*(~ok).mean()), "" if ok.all() else "x de %.1f a %.1f"%(xs[~ok].min(),xs[~ok].max()))
    if a==-151.7: print("  trous restants x :",xs[~ok].round(2).tolist())
