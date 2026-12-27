"""teintes_vues.py uv nappes dossier : pour chaque face, la couleur et le metal lus dans la carte contre la couleur moyenne de sa finition ; signale les faces qui lisent la peinture d'une voisine, et les iles de moins de 2 pixels de large"""
import sys, json, collections, numpy as np
from PIL import Image
U=np.load(sys.argv[1]); F=np.load(sys.argv[2]); I=json.loads(bytes(F["info"]).decode()); T=[np.asarray(Image.open(sys.argv[3]+"texture/CKP_COQUE_%s.png"%n).convert("RGB")).astype(float) for n in("ALBD","COMP")]; R=[]
for k,m in enumerate(I):
    if "%d_uv"%k not in U.files: continue
    a=U["%d_uv"%k]; s=U["%d_src"%k]; q=F["%d_b_q"%k]; g=F["%d_b_m"%k]; v=F["%d_b_v"%k]; nb=[max(3,len(np.unique(np.round(v[x]*.0254/2e-6),axis=0))) for x in q[s]]
    if sum(nb)!=len(a): print("faces ?",k,m["ile"],sum(nb),len(a)); continue
    d=np.r_[0,np.cumsum(nb)]
    for i,f in enumerate(s):
        p=a[d[i]:d[i+1]]; c=p.mean(0); x=min(4095,int(c[0]*4096)); y=min(4095,int((1-c[1])*4096)); P=v[q[f]]*25.4; ar=(np.linalg.norm(np.cross(P[1]-P[0],P[2]-P[0]))+np.linalg.norm(np.cross(P[2]-P[0],P[3]-P[0])))/2; R.append((m["fin"][g[f]],m["noeud"],m["ile"],ar,*T[0][y,x],T[1][y,x,2]))
D=collections.defaultdict(list)
for r in R: D[r[0]].append(r)
for f,L in sorted(D.items()):
    if f=="CKP_VERRE": continue
    X=np.array([r[3:] for r in L]); w=np.argsort(X[:,0]); c=np.array([np.median(np.repeat(X[:,j],np.maximum(1,(X[:,0]/X[:,0].mean()*3).astype(int)))) for j in(1,2,3,4)]); e=np.abs(X[:,1:]-c).max(1); b=np.nonzero(e>45)[0]
    z=collections.defaultdict(lambda:[0,0.]); 
    for i in b: z[L[i][1]+"/"+L[i][2]][0]+=1; z[L[i][1]+"/"+L[i][2]][1]+=X[i,0]
    print("%-12s mediane %s ; %d faces sur %d"%(f,c.round().tolist(),len(b),len(L)),{k:(n,round(a,1)) for k,(n,a) in sorted(z.items(),key=lambda t:-t[1][1])[:8]})
