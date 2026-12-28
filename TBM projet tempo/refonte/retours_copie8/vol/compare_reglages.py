# compare les reglages : copie 8, 850 estime par la geometrie, candidats. Rapports donnes par rapport au vol R4 (aileron_effectiveness 1.0, inerties a vide 7500 / 16200).
import json,numpy as np
M={int(k):np.array(v) for k,v in json.load(open("refonte/retours_copie8/vol/modele.json")).items()}; h=.01
def soup(tab,x): return x*np.interp(abs(x),[p[0] for p in tab],[p[1] for p in tab])
LIN=[(0,1),(1,1)]
def avion(v,e,Ix,Iy,g=0.,er=1.,gi=1.,ar=1.):
    y0,y1,y2,n0,n1,n2,n3,l0,l1,l2,l3=M[v]; kx=(Ix+2673)/10173; ky=(Iy+3069)/19269
    return np.array([[y0,y1,0,y2],[n0*gi/ky,n1*ar/ky-g,n3/ky,0],[l0/kx,l3/kx,l1/kx,0],[0,0,1,0]]),n2*er/ky,l2*e/kx
def vole(v,c,manche,pied,T,x0=(0,0,0,0)):
    n,e,ta,Ix,Iy,g,tr,er,gi,ar=c; A,Bu,Bx=avion(v,e,Ix,Iy,g,er,gi,ar); s=np.array(x0,float); R=[]; x=u=0.
    for i in range(int(T/h)):
        t=i*h; xc=17.5*soup(ta,manche(t)); uc=35*soup(tr,pied(t)); x+=(xc-x)*h/.12; u+=(uc-u)*h/.12; s=s+h*(A@s+np.array([0,Bu*u,Bx*x,0])); R.append((t,*s))
    return np.array(R)
D7=[(0,.7),(.4,.8),(.75,1),(1,1)]; D8=[(0,.8),(.4,.87),(.75,1),(1,1)]; P65=[(0,.65),(.5,.8),(1,1)]
C=[("copie 8 (actuel)",1.15,LIN,7500,16200,0,LIN,1,1,1),("850 estime",.90,LIN,10500,23500,0,LIN,1.30,1.21,1.34),
   ("A inerties seules",1.0,LIN,10500,23600,0,LIN,1,1,1),("B .85 lineaire",.85,LIN,10500,23600,0,LIN,1,1,1),("C .85 centre .8",.85,D8,10500,23600,0,P65,1,1,1),("D .85 centre .7",.85,D7,10500,23600,0,P65,1,1,1),("E .9 centre .7",.9,D7,10500,23600,0,P65,1,1,1),("F .8 centre .8",.8,D8,10500,23600,0,P65,1,1,1),("D + gyro .3/s",.85,D7,10500,23600,.3,P65,1,1,1)]
non=lambda t:0.
print("ROULIS                 | taux (deg/s) manche 20 % / 40 % / 100 % a 125 kt | incl. apres 0,5 s a 40 % | -30 a +30 manche a fond : 95 kt, 170 kt | depuis l'arret 95 kt")
for c in C:
    q=[]; 
    for m in (.2,.4,1.):
        s=np.sign(vole(125,c,lambda t:m,non,1.0)[-1,3]); R=vole(125,c,lambda t:m,non,1.6); q.append(abs(R[:,3]).max())
        if m==.4: b=abs(R[50,4])
    z=[]
    for v in (95,170):
        s=np.sign(vole(v,c,lambda t:1.,non,.5)[-1,3]); R=vole(v,c,lambda t:s,non,8,(0,0,0,-30)); z.append(R[np.argmax(R[:,4]>30),0] if R[:,4].max()>30 else 99)
    print("%-22s | %5.1f %5.1f %5.1f | %4.1f | %.2f s (%.0f deg/s)  %.2f s"%(c[0],*q,b,z[0],60/z[0],z[1]))
print("\nLACET                  | derapage maxi (deg) et vitesse de lacet maxi (deg/s), pied 20 % puis 40 % pendant 0,8 s, a 125 kt | inclinaison entrainee | periode, amortissement a 95 / 125 / 170 kt")
for c in C:
    w=[]
    for m in (.2,.4):
        R=vole(125,c,non,lambda t:m if t<.8 else 0.,6); w+=[abs(R[:,1]).max(),abs(R[:,2]).max()]
    f=[]
    for v in (95,125,170):
        L=np.linalg.eigvals(avion(v,c[1],c[3],c[4],c[5],c[7],c[8],c[9])[0]); L=[l for l in L if l.imag>.5]; f.append("%.1f s %.2f"%(2*np.pi/L[0].imag,-L[0].real/abs(L[0])) if L else "-")
    print("%-22s | %4.1f %5.1f   %4.1f %5.1f | %4.1f | %s"%(c[0],*w,abs(R[:,4]).max(),"   ".join(f)))
