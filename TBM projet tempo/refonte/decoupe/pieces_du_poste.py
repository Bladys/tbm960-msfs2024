# -*- coding: utf-8 -*-
"""Quelles pieces du fichier maitre le module TBM960_POSTE a-t-il emportees ? Rapproche les triangles retires par poste/outils/separe.py (niveau 0) des triangles du fichier maitre (geo.npz)."""
import sys, os, json, collections
import numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"poste/outils"); sys.dont_write_bytecode=True
from scipy.spatial import cKDTree
D=T+"refonte/decoupe/travail/"; g=np.load(D+"geo.npz"); P,C,F,Q,noms=[g[k] for k in ("P","C","F","Q","noms")]; X=P[C]; cen=X.mean(1); aire=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1)/2
import pickle; Pc,compte=pickle.load(open(T+"poste/travail/pieces_L0.pkl","rb")); print("retire par le poste :",compte)      # garde par separe_tout.py : le modele de depart, lui, a ete remplace
arbre=cKDTree(cen); pris=np.zeros(len(C),bool); R={}
for n,sorte in Pc.items():
    for s,(at,I) in sorte.items():
        V=at["POSITION"].astype(float)[I]; c=V.mean(1); di,j=arbre.query(c,k=6); a=np.linalg.norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),axis=1)/2
        ok=(di<3e-5)&(np.abs(aire[j]-a[:,None])<1e-7+a[:,None]*.02); k=np.where(ok.any(1),j[np.arange(len(j)),ok.argmax(1)],-1); assert (k>=0).all(),(n,s,(k<0).sum(),di[k<0].min(1)[:5]); pris[k]=True
        R[n+"/"+s]=collections.Counter(noms[Q[k]].tolist())
tot=np.bincount(Q,minlength=len(noms)); ret=np.bincount(Q[pris],minlength=len(noms)); print("triangles retrouves",pris.sum())
for i in np.nonzero(ret)[0]: print("%-34s %6d retires sur %6d"%(noms[i],ret[i],tot[i]))
for n,c in R.items(): print("   ",n,dict(c))
# morceaux connexes (soudes par position) : un morceau est-il toujours pris en entier ?
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
pk=np.unique(np.round(P*1e6).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1); sortie={}
for i in np.nonzero(ret)[0]:
    s=np.nonzero(Q==i)[0]; c=pk[C[s]]; u,v=np.unique(c,return_inverse=True); v=v.reshape(-1,3); e=np.concatenate([v[:,:2],v[:,1:]]); nc,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(u),)*2),directed=False); lt=lab[v[:,0]]; r=np.bincount(lt,pris[s],nc); t=np.bincount(lt,minlength=nc); bad=(r>0)&(r<t); L=[]
    for z in np.nonzero(r==t)[0]: x=X[s[lt==z]].reshape(-1,3)/.0254; L.append((x.min(0).round(2).tolist(),x.max(0).round(2).tolist(),int(t[z])))
    print("%-34s morceaux %4d, pris en entier %4d, pris en partie %d"%(noms[i],nc,(r==t).sum(),bad.sum())); sortie[str(noms[i])]=dict(total=int(tot[i]),pris=int(ret[i]),morceaux=L,entier=bool(ret[i]==tot[i]))
json.dump(sortie,open(D+"pris_par_le_poste.json","w"),indent=0); np.save(D+"pris_poste.npy",pris)
