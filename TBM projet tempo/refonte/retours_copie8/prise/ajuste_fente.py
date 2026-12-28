# ajuste_fente.py <tours> <nom> : corrige L_S (levre) et G_S (bord cote glace) jusqu'a ce que le noir de notre fente se superpose a celui de la photo F-HAHF
import sys, io, re, os, subprocess, contextlib, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]
with contextlib.redirect_stdout(io.StringIO()): import tri_pli as T
from tri_pli import cherche, wf, pr; from PIL import Image; from scipy.ndimage import label, gaussian_filter
import pieces6_prise as PR; n=int(sys.argv[1]); nom=sys.argv[2]; f="refonte/porte6/src/pieces6_prise.py"; PY=sys.executable
F=Image.open("refonte/porte6/refs/01_fhahf_porte_ouverte_tranche_cadre.jpg").convert("L"); k=F.width/1449; e,x0,y0=np.load("refonte/retours_copie8/prise/trace.npz")["T"]; bx,by=int(x0),int(y0); E_=4.2
A=gaussian_filter(np.asarray(F).astype(float),2)[int(640*k):int(780*k),int(395*k):int(480*k)]; L,_=label(A<36); M=L==L[int(75*k),int(45*k)]
def bords(M,ox,oy,q):
    ys=np.flatnonzero(M.any(1)); R=[((np.flatnonzero(M[y])[0])/q+ox,(np.flatnonzero(M[y])[-1])/q+ox,y/q+oy) for y in ys]; return np.array(R)
V=bords(M,395,640,k); Y=np.linspace(V[0,2]+1.5,V[-1,2]-1.5,20); vg,vl=np.interp(Y,V[:,2],V[:,0]),np.interp(Y,V[:,2],V[:,1])
S=PR.Creux(1); tg=np.array([cherche(wf,np.array((a,y)),0,(50,60))[0] for a,y in zip(vg,Y)]); tl=np.array([cherche(wf,np.array((a,y)),12,(50,50))[0] for a,y in zip(vl,Y)])
q=S.nu(np.array([50.,50.]),np.array([50.,60.]))[0]; mm=abs(np.diff(pr(wf,q)[:,0])[0])/10; print("px par mm",round(mm,3),"| vraie fente y %.1f a %.1f"%(V[0,2],V[-1,2]))
def lit(nm): t=open(f,encoding="utf8").read(); m=re.search(nm+r", \w+ = \(([^)]*)\), \(([^)]*)\)",t); return [np.array([float(v) for v in m[i].split(",") if v.strip()]) for i in (1,2)]
def ecrit(nm,v): t=open(f,encoding="utf8").read(); t=re.sub("("+nm+r", \w+ = \([^)]*\), \()[^)]*\)",lambda m:m[1]+", ".join("%.1f"%x for x in v)+")",t,count=1); open(f,"w",encoding="utf8",newline="\n").write(t)
for i in range(n+1):
    subprocess.run([PY,"-X","utf8","-B","refonte/retours_copie8/porte/porte_np.py","PP_GARNITURE_HAUT"],capture_output=True); subprocess.run([PY,"-X","utf8","-B","refonte/retours_copie8/prise/sur_trace.py"],env=dict(os.environ,NOM=nom),capture_output=True)
    I=np.asarray(Image.open("refonte/retours_copie8/prise/%s_trace.jpg"%nom).convert("L")).astype(float); w=(I.shape[1]-18)//3; I=I[:,2*(w+6):2*(w+6)+w]; L,_=label(I<22); c=L[int((708-by)*E_),int((436-bx)*E_)]; O=bords(L==c,bx,by,E_)
    og,ol=np.interp(Y,O[:,2],O[:,0]),np.interp(Y,O[:,2],O[:,1]); dg,dl=(og-vg)/mm,(ol-vl)/mm; print("tour",i,"notre fente y %.1f a %.1f"%(O[0,2],O[-1,2]),"| ecart glace mm",dg.round(1),"| ecart levre mm",dl.round(1),flush=True)
    if i==n: break
    TG,G=lit("G_T"); TL,Ls=lit("L_T"); g=(TG>=0)&(TG<=100); ecrit("G_T",G+g*np.clip(np.interp(TG,tg,dg),-3,3)*.8); h=(TL>=-9)&(TL<=100); ecrit("L_T",Ls+h*np.clip(np.interp(TL,tl,dl),-3,3)*.8)
