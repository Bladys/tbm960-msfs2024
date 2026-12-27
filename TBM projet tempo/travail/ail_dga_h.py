import sys; sys.dont_write_bytecode=True
import numpy as np
sys.path.insert(0,r"H:\TBM 980\TBM 960\TBM projet tempo\travail")
import ail_dga2 as D
q=np.load(r"H:\TBM 980\TBM 960\TBM projet tempo\travail\ail_dga_cam.npz")["q"]; c6,c5=q[:9],q[9:18]
arm,zu,proj=D.arm,D.zu,D.proj
lin=lambda Y,ai,ae:ai+(abs(Y)-3.776)/(4.989-3.776)*(ae-ai)
def ombre(E,s,y0):
    # intersection du rayon avec l'extrados fixe (capotage) : iteration
    t=.02
    for _ in range(60):
        Q=E+t*s; h=Q[2]-float(zu(Q[0],Q[1])); 
        # derivee numerique
        Q2=E+(t+1e-4)*s; h2=Q2[2]-float(zu(Q2[0],Q2[1])); t-=h/((h2-h)/1e-4)
    return E+t*s
def sep(h,az,el,c=c5,n=9,sgn=-1,dY=0.):
    s=D.soleil(az,el); Ys=np.linspace(3.80,4.96,n)*sgn
    E=np.array([[arm(lin(Y,-170.7,-168.6)),Y+dY,float(zu(arm(lin(Y,-170.7,-168.6)),Y))+h] for Y in Ys]); S=np.array([ombre(e,s,e[1]) for e in E])
    a=proj(c,E,D.W5,D.H5); b=proj(c,S,D.W5,D.H5); return a,b,E,S
obs={720:5.98,745:6.27,770:6.28,795:6.56,820:6.38,845:6.52,870:6.75,895:6.60,920:6.57,945:6.93,970:7.12,995:6.92}
for (az,el) in ((41.1,21.0),(38,21),(44,21),(41,19),(41,23)):
    out=[]
    for h in np.arange(.002,.021,.0005):
        a,b,E,S=sep(h,np.radians(az),np.radians(el))
        i=np.argsort(a[:,0]); j=np.argsort(b[:,0])
        xs=np.array(list(obs)); ye=np.interp(xs,a[i,0],a[i,1]); ys=np.interp(xs,b[j,0],b[j,1]); out.append((h,ys-ye))
    H=np.array([o[0] for o in out]); M=np.array([o[1] for o in out])
    hh=[np.interp(v,M[:,k],H)*1000 for k,v in enumerate(obs.values())]
    print("soleil az %.0f el %.0f : hauteur du bord arriere (mm) aux x"%(az,el)," ".join("%.1f"%v for v in hh)," moyenne %.1f"%np.mean(hh))
a,b,E,S=sep(.008,q[18],q[19]); print("position image de la ligne E calculee (h=8 mm) :",np.round(a[[0,-1]],1)); print("observee : (712,1482.7) a l'exterieur, (1026,1369.6) a l'interieur")
print("ombre 3D pour h=8 mm : decalage arriere %.1f mm, lateral %.1f mm, descente %.1f mm"%tuple((S-E)[4]*1000*np.array([1,-1,-1])))
print("angle du soleil sur la surface du capotage :"); 
Y=-4.4; x=arm(-174); n=np.array([-(float(zu(x+.01,Y))-float(zu(x-.01,Y)))/.02,-(float(zu(x,Y+.01))-float(zu(x,Y-.01)))/.02,1]); n/=np.linalg.norm(n); s=D.soleil(q[18],q[19]); print("  incidence rasante %.1f deg ; pente de l'extrados %.1f deg"%(np.degrees(np.arcsin(-s@n)),np.degrees(np.arctan((float(zu(x+.01,Y))-float(zu(x-.01,Y)))/.02))))
