import sys
R='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
sys.dont_write_bytecode=True; sys.path[:0]=[R+'commun',R+'aile']
import os; os.environ.setdefault('FAMILLE','aile')
import numpy as np, mouvement as K, cotes_aile as G
np.set_printoptions(precision=3,suppress=True)
BASE=np.array([G.X_JAMBE,G.Y_BAS_FUT,G.A_JAMBE]); Z=np.load('ens.npz',allow_pickle=True); noms=list(Z['noms']); gr=list(Z['groupes'])
AV,AR=G.ROTULE_AV-BASE,G.ROTULE_AR-BASE; AX=(AV-AR)/np.linalg.norm(AV-AR)
def pts(nom): k=Z['O']==noms.index(nom); return Z['T'][k].reshape(-1,3),gr[int(Z['G'][k][0])]
P,g=pts('PORTE_COL_AR'); print(g,len(P)); P=np.unique(P.round(4),axis=0)
for v in (0,.3,.5,.6,.65,.7,.75,.82,.88,.94,1):
    M=K.etat(**{**K.CLES,'train':v}); J=np.linalg.inv(M['JAMBE'])@M[g]; Q=P@J[:3,:3].T+J[:3,3]-BASE; w=Q-AR; r=np.linalg.norm(w-np.outer(w@AX,AX),axis=1); rf=np.hypot(Q[:,0],Q[:,2]); k=(Q[:,1]<18.5)&(Q[:,0]>-1); i=np.argsort(r)[:1]; j=np.nonzero(k)[0]; j=j[np.argsort(rf[j])[:1]] if len(j) else []
    ins=(rf<2.30)&(Q[:,1]<18.45)&(Q[:,1]>7.7); print(v,'rayon mini a l axe %.2f en'%r[i[0]],Q[i[0]],'| plus pres du fut %.2f en'%(rf[j[0]] if len(j) else 9),Q[j[0]] if len(j) else '','| dans le fut',ins.sum(),'rayons a l axe',(r[ins].min(),r[ins].max()) if ins.any() else '', 'u',(Q[ins][:,0].min(),Q[ins][:,0].max()) if ins.any() else '','h',(Q[ins][:,1].min(),Q[ins][:,1].max()) if ins.any() else '','d',(Q[ins][:,2].min(),Q[ins][:,2].max()) if ins.any() else '')
