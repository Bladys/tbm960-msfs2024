import gl
from faces import *
from PIL import Image
IN=.0254
N='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/';A='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/model/'
TX={m:np.asarray(Image.open(TEX+m+'_ALBD.png').convert('RGB')).astype(int) for m in('TBM960_FUSELAGE_AV','TBM960_FUSELAGE_AR','TBM960_OUVRANTS')}
rng=np.random.default_rng(1)
def bord(P,s,a0,a1):
    Y=[];R=[]
    for p in P:
        if p['mat'] not in TX: continue
        q=p['P'][p['I']]/IN;m=(q[:,:,2].min(1)<a1)&(q[:,:,2].max(1)>a0)&((q[:,:,0]*s).min(1)>20)
        n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);m&=(n[:,0]*s>0)&(np.linalg.norm(n,axis=1)>1e-6)
        if not m.any(): continue
        q=q[m];u=p['uv'][p['I']][m]
        w=rng.dirichlet((1,1,1),(len(q),6000));pt=np.einsum('tkb,tbd->tkd',w,q).reshape(-1,3);uv=np.einsum('tkb,tbd->tkd',w,u).reshape(-1,2)
        k=(pt[:,2]>a0)&(pt[:,2]<a1);im=TX[p['mat']];S=im.shape[0];c=im[np.clip((uv[k,1]%1*S).astype(int),0,S-1),np.clip((uv[k,0]%1*S).astype(int),0,S-1)]
        Y.append(pt[k,1]);R.append((c[:,0]>120)&(c[:,1]<75)&(c[:,2]<80))
    if not Y: return None
    y=np.concatenate(Y);r=np.concatenate(R);y=y[r]
    y=y[(y>-9)&(y<16)]
    return (round(float(np.percentile(y,.5)),2),round(float(np.percentile(y,99.5)),2)) if len(y)>50 else None
for s in(1,-1):
    for M,t in((A,'avant'),(N,'apres')):
        for l in(0,1,2):
            P=gl.G('FUSELAGE',l,M).prims(dict(F0),lambda n:n in('FUSELAGE_MESH',))
            print('gauche' if s>0 else 'droite',t,'LOD%d'%l,[(j,(bord(P,s,j-.2,j+.2) or (0,0))[0]) for j in(-178,-174,-172,-171.3,-170.7,-170,-168,-164)],flush=True)
