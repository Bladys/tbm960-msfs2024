import sys;sys.path.insert(0,'.')
from gl import *
from collections import defaultdict
IN=39.37007874
TEX='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/projet/texture/'
for m,n in LODS.items():
    for l in range(n):
        g=G(m,l);tot=0;sv=0;np_=len(g.prims());pb=[];mats=set()
        bb=[np.full(3,1e9),np.full(3,-1e9)]
        for im in g.g.get('images',[]):
            if not os.path.exists(TEX+os.path.basename(im['uri'])): pb.append('image absente '+im['uri'])
        for p in g.prims():
            P,N,I,uv=p['P'],p['N'],p['I'],p['uv'];tot+=len(I);sv+=len(P);mats.add(p['mat'])
            if I.max()>=len(P): pb.append('indice hors '+p['noeud'])
            if not np.isfinite(P).all() or not np.isfinite(uv).all() or not np.isfinite(N).all(): pb.append('NaN '+p['noeud'])
            if len(P)>65535: pb.append('%s %s %d sommets'%(p['noeud'],p['mat'],len(P)))
            c=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);a=np.linalg.norm(c,axis=1)/2
            d=(a<1e-12).sum()
            if d: pb.append('%s %s %d deg'%(p['noeud'],p['mat'],d))
            fn=c/np.maximum(2*a[:,None],1e-15);mn=N[I].mean(1);dot=(fn*mn).sum(1)
            inv=(dot<-0.05)
            if inv.any(): pb.append('%s %s inverses %d/%d aire %.4f/%.4f m2'%(p['noeud'],p['mat'],inv.sum(),len(I),a[inv].sum(),a.sum()))
            if p['mat'] and (uv.min()<-0.001 or uv.max()>1.001): pb.append('%s %s uv %.3f..%.3f / %.3f..%.3f'%(p['noeud'],p['mat'],uv[:,0].min(),uv[:,0].max(),uv[:,1].min(),uv[:,1].max()))
            bb[0]=np.minimum(bb[0],P[I].reshape(-1,3).min(0));bb[1]=np.maximum(bb[1],P[I].reshape(-1,3).max(0))
        print('## %s LOD%d tri %d som %d prims %d mats %d bbox %s %s'%(m,l,tot,sv,np_,len(mats),(bb[0]*IN).round(2),(bb[1]*IN).round(2)))
        for x in pb: print('    ',x)
