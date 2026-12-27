import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]
src=open(sys.argv.pop(1),encoding='utf-8').read().split("# regularite")[0]
sys.path.insert(0,'refonte/peaux_vitrages/travail/neuf'); sys.path.insert(0,'refonte/peaux_vitrages/travail/neuf'); exec(compile(src.replace("os.path.abspath(__file__)","'refonte/peaux_vitrages/travail/x'"),'x','exec'))
for nom,i in (("KARMAN_CARENAGE_AV_G",0),("KARMAN_CARENAGE_AR_D",0),("KARMAN_CARENAGE_AR_D",1)):
    b=CAP[nom][i]; T,S_,P,N=b["TS"][:,0],b["TS"][:,1],b["P"],b["N"]; f=np.array([x for x in b["F"] if len(x)==4]); nj=f[0][1]-f[0][0] if abs(f[0][1]-f[0][0])>1 else abs(f[0][3]-f[0][0]); nj=abs(int(nj)); ni=len(P)//nj; print(nom,ni,nj)
    Tg,Sg,Pg,Ng=T.reshape(ni,nj),S_.reshape(ni,nj),P.reshape(ni,nj,3),N.reshape(ni,nj,3)
    E=np.zeros((ni-1,nj-1))
    for a in range(ni-1):
        for c in range(nj-1):
            n=Ng[a:a+2,c:c+2].reshape(-1,3).mean(0); n/=np.linalg.norm(n); e=K.normale(Tg[a:a+2,c:c+2].mean()[None] if 0 else np.array([Tg[a:a+2,c:c+2].mean()]),np.array([Sg[a:a+2,c:c+2].mean()]))[0]; E[a,c]=np.degrees(np.arccos(np.clip(n@e,-1,1)))
    print("rang a :",np.round(Pg[:,0,2],1)); print("col y :",np.round(Pg[ni//2,:,1],1)); print("s milieu",np.round(Sg[ni//2],2))
    for a in range(ni-1): print("%7.1f"%Pg[a,nj//3,2]," ".join("%4.1f"%x for x in E[a]))
