import sys; sys.dont_write_bytecode=True
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/outils/pale_verif.py",encoding="utf-8").read().split("for nom,C,f in")[0])
def courb(C,rr,g):
    X=np.array([[*g(np.vstack(C.section(float(r),40))),r] for r in rr]); d=np.gradient(X,rr,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; return np.degrees(np.linalg.norm(np.gradient(d,rr,axis=0),axis=1)),X
rr=np.arange(7.6,24,.1)
fBF=lambda P:(P[40]+P[-1])/2; fBA=lambda P:P[0]
kb,_=courb(B,rr,fBF); kn,X=courb(N,rr,fBF); ka,_=courb(N,rr,fBA)
for i in range(0,len(rr)-5,5): print("R %.1f  BF base %.1f nouveau %.1f  BA nouveau %.1f deg/in"%(rr[i:i+5].mean(),kb[i:i+5].mean(),kn[i:i+5].mean(),ka[i:i+5].mean()), "| planche BF pente %.3f"%((N.bords(rr[i+4])[1]-N.bords(rr[i])[1])/.4))
