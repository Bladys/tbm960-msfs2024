import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from bf_auto import *
rs=lambda s: K.D_STATION+K._K*s
lin=lambda v: np.where(v/255.<=.04045,v/255./12.92,((v/255.+.055)/1.055)**2.4)
for k,num,face in (("n330kt",0,'av'),("fhahf651",0,'av'),("fhahf554",0,'av'),("n960dh",0,'av'),("n961pg",2,'av'),("n330kt",4,'av'),("n961pg",1,'av')):
    J,R_,S=deroule(k,num,face,38.5,46,40,x0=-1,x1=9); L=lin(J.clip(0,255)); o=[]
    for nom,ra,rb,ua,ub in (("bout",43.55,44.3,.25,.55),("bande",rs(39.75),rs(40.1),.35,.65)):
        m=(R_>ra)&(R_<rb); c=corde((ra+rb)/2); n=(S>ua*c)&(S<ub*c); Q=L[m][:,n].reshape(-1,3); o.append((Q.mean(0),Q.std(0).mean(),np.median(J[m][:,n].reshape(-1,3),0)))
    print("%-9s %d bout sRGB %s  bande sRGB %s  rapport lineaire bout/bande %s  bruit bout %.3f bande %.3f"%(k,num,np.round(o[0][2]),np.round(o[1][2]),np.round(o[0][0]/o[1][0],2),o[0][1],o[1][1]))
