# -*- coding: utf-8 -*-
"""Combien de sommets selon l'angle a partir duquel une arete reste nette (faces vues seulement), par module vise."""
import numpy as np, json, sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D="refonte/decoupe/travail/"; g=np.load(D+"geo.npz"); P,C,N,U,F,Q,vu,noms=[g[k] for k in ("P","C","N","U","F","Q","vu","noms")]
I=json.load(open(D+"inventaire.json",encoding="utf-8")); PI=I["pieces"]
def module(n):
    r=PI[n]; m=r["props"]["module"]; nd=r["noeud"]; cle=I["noeuds"][nd]["cle"] if nd else None
    if cle in ("direction","profondeur","tab_dir","tab_prof"): return "EMPENNAGE"
    if cle=="oxygene": return "FUSELAGE"
    if cle or r["etire"]: return "PORTES"
    if m=="empennage" or r["props"]["atlas"]=="J": return "EMPENNAGE"
    if m in ("porte_cabine","escalier","porte_pilote","coffre"): return "PORTES"
    if m=="cabine": return "CABINE"
    return "FUSELAGE"
MO=np.array([module(n) for n in noms]); champ=np.array([PI[n]["champ"] for n in noms]); atl=np.array([PI[n]["props"]["atlas"] for n in noms])
pk=np.unique(np.round(P*1e5).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1)
sel=np.nonzero(vu)[0]; c=pk[C[sel]]; q=Q[sel]; X=P[C[sel]]; fn=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-20)[:,None]; n=len(sel)
E=np.concatenate([c[:,[0,1]],c[:,[1,2]],c[:,[2,0]]]); t=np.tile(np.arange(n),3); k0=np.repeat(np.arange(3),n); lo,hi=E.min(1),E.max(1); inv=E[:,0]>E[:,1]; o=np.lexsort((hi,lo,q[t])); K=np.stack([q[t],lo,hi],1)[o]; t=t[o]; k0=k0[o]; inv=inv[o]
i=np.nonzero((K[1:]==K[:-1]).all(1))[0]; ok=inv[i]!=inv[i+1]; A,B=i[ok],i[ok]+1
ang=np.degrees(np.arccos(np.einsum("ij,ij->i",fn[t[A]],fn[t[B]]).clip(-1,1)))
cA0,cA1=t[A]*3+k0[A],t[A]*3+(k0[A]+1)%3; cB0,cB1=t[B]*3+k0[B],t[B]*3+(k0[B]+1)%3        # coins ; A0 et B1 sont au meme point
Ns=N[sel].reshape(-1,3); dur=(np.linalg.norm(Ns[cA0]-Ns[cB1],axis=1)>1e-3)|(np.linalg.norm(Ns[cA1]-Ns[cB0],axis=1)>1e-3)
uv=np.round(U[sel].reshape(-1,2)*65536).astype(np.int64); pc=c.ravel(); qc=np.repeat(q,3)
def sommets(lisse):
    e=np.concatenate([np.stack([cA0[lisse],cB1[lisse]],1),np.stack([cA1[lisse],cB0[lisse]],1)]); lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(3*n,3*n)),directed=False)[1]
    u=np.unique(np.stack([lab,uv[:,0],uv[:,1]],1),axis=0,return_index=True)[1]; return np.bincount(np.searchsorted(LM,MO[qc[u]]),minlength=4)
LM=np.array(sorted(set(MO))); tri=np.bincount(np.searchsorted(LM,MO[q]),minlength=4); print("module         ",*["%10s"%m for m in LM],"     total"); print("triangles vus  ",*["%10d"%x for x in tri],"%10d"%tri.sum())
for nom,l in [("aujourd'hui",~dur)]+[("nette > %d"%a,(~dur)|(ang<a)) for a in (46,50,60,75,100)]+[("toutes lisses",np.ones(len(ang),bool))]:
    s=sommets(l); print("%-15s"%nom,*["%10d"%x for x in s],"%10d"%s.sum(),"  %.3f par triangle"%(s.sum()/tri.sum()),*["%.2f"%(a/b) for a,b in zip(s,tri)])
