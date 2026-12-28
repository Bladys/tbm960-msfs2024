# la face rouge est-elle plate ? points de la prise projetes dans la photo F-HAHF, gardes s'ils tombent dans le contour rouge
import sys, io, contextlib, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage","refonte/retours_copie8/prise"]
with contextlib.redirect_stdout(io.StringIO()): import tri_pli as T
from tri_pli import pr, wf; import pieces6_prise as PR; from PIL import Image, ImageDraw
e,x0,y0=np.load("refonte/retours_copie8/prise/trace.npz")["T"]; k=1171/909*e; Q=[(383,357),(470,335),(556,305),(560,450),(575,600),(583,660),(612,760),(642,880),(560,902),(478,920),(450,790),(425,650),(405,560),(398,430)]; M=Image.new("L",(909,1200)); ImageDraw.Draw(M).polygon(Q,fill=255); M=np.asarray(M)>0
S=PR.Creux(1); tz=np.arange(-40,160,1.); P=S.rangs(tz)[0][:17]; w=np.linspace(0,1,9)[:,None,None]; X=np.concatenate([P[j]*(1-w)+P[j+1]*w for j in range(16)]).reshape(-1,3); u=(pr(wf,X)-(x0,y0))/k; i=np.round(u).astype(int); ok=(i[:,0]>=0)&(i[:,0]<909)&(i[:,1]>=0)&(i[:,1]<1200); d=np.zeros(len(X),bool); d[ok]=M[i[ok,1],i[ok,0]]; X=X[d]; c=X.mean(0); n=np.linalg.svd(X-c,full_matrices=False)[2][2]
g=np.ones(len(X),bool)
for _ in range(6): c=X[g].mean(0); n=np.linalg.svd(X[g]-c,full_matrices=False)[2][2]; g=abs((X-c)@n)*25.4<.4
r=abs((X-c)@n)*25.4; print("points dans le rouge",len(X),"| a moins de 0,2 mm du plan : %.0f %%, moins de 0,5 mm : %.0f %%, max %.1f mm"%((r<.2).mean()*100,(r<.5).mean()*100,r.max()),"| correction de planeite appliquee %.2f mm"%S.ecart_plan)
