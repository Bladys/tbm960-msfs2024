import sys; sys.dont_write_bytecode=True
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/outils/pale_verif.py",encoding="utf-8").read().split("for nom,C,f in")[0])
e=(N.R_POINTE-N.R_DEBUT_COMPOSITE)/(45.5-N.R_DEBUT_COMPOSITE); D=N.R_DEBUT_COMPOSITE
R=lambda s: D+(np.asarray(s)-D)*e
fBF=lambda P:(P[40]+P[-1])/2; fBA=lambda P:P[0]
def cass(S,n=40):
    l=R(S); Q=[np.vstack(N.section(float(r),n)) for r in l]; o=[]
    for g in (fBA,fBF):
        X=np.array([[*g(P),r] for P,r in zip(Q,l)]); d=np.diff(X,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; o.append(np.r_[0,np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1))),0])
    return np.array(o)
i,j,t=stations(S+"helice/src/pieces_pale.py"); g=dict(C=N); exec(t.split("_e =")[0],g); L=list(g["STATIONS"][0]); a=L.index(9.4); b=L.index(19.0); print(L[a:b+1])
S0=np.array(L,float); k=np.arange(a+1,b)
def cout(x):
    s=S0.copy(); s[k]=x; c=cass(s)[:,a:b+1]; return c.max(0)
x=S0[k].copy()
for it in range(400):                               # egalise les cassures en deplacant les sections interieures
    c=cout(x); s=np.r_[S0[a],x,S0[b]]; h=np.diff(s); w=(c[:-1]+c[1:])/2+.25; dens=w/h; cum=np.r_[0,np.cumsum(w)]; y=np.interp(np.linspace(0,cum[-1],len(s)),cum,s); x=.7*x+.3*y[1:-1]
x=np.round(x,2); s=S0.copy(); s[k]=x; c=cass(s); print("sections",x.tolist()); print("BA",c[0][a-2:b+3].round(1)); print("BF",c[1][a-2:b+3].round(1)); print("max entre 9.4 et 19 : %.2f"%c[:,a:b+1].max())
print("-----")
def courbe(n_int,reg,dep=9.4,fin=19.0,it_=300):
    x=np.linspace(dep,16.5,n_int+2)[1:]; x=np.r_[x[:-1]]; pre=[v for v in L if v<=dep]; post=[v for v in L if v>=fin]
    rr=np.linspace(dep,fin,1200)
    # courbure lissee sur 0,35 in, maxi des deux bords
    l=R(rr); X=[np.array([[*g(np.vstack(N.section(float(r),40))),r] for r in l]) for g in (fBA,fBF)]; K=[]
    from scipy.ndimage import gaussian_filter1d as G
    for Y in X:
        Y=G(Y,.16/(rr[1]-rr[0]),axis=0,mode="nearest"); d=np.gradient(Y,rr,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; K.append(np.degrees(np.linalg.norm(np.gradient(d,rr,axis=0),axis=1)))
    k=np.maximum(*K)+reg; k[:15]=k[15]; k[-15:]=k[-15]; cum=np.r_[0,np.cumsum((k[1:]+k[:-1])/2*np.diff(rr))]; y=np.interp(np.linspace(0,cum[-1],n_int+2),cum,rr)
    return pre+[round(float(v),2) for v in y[1:-1]]+post
for n_int in (15,16,17):
    for reg in (.6,1.0,1.6):
        s=courbe(n_int,reg); c=cass(s); m=(np.array(s)>=9.4)&(np.array(s)<=19); print(n_int,reg,"max %.2f"%c[:,m].max(),"a s=%.2f"%np.array(s)[m][c[:,m].max(0).argmax()],[v for v in s if 9.4<=v<=19.0])
