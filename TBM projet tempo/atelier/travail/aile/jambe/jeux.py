import sys
R='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
sys.dont_write_bytecode=True; sys.path[:0]=[R+'commun',R+'aile']
import os; os.environ.setdefault('FAMILLE','aile')
import numpy as np, mouvement as K, cotes_aile as G
np.set_printoptions(precision=3,suppress=True)
BASE=np.array([G.X_JAMBE,G.Y_BAS_FUT,G.A_JAMBE])
for v in (0,.15,.28,.45,.55,.65,.82,1):
    M=K.etat(**{**K.CLES,'train':v}); J=np.linalg.inv(M['JAMBE']); T=J@M['VERIN_TIGE']; B=J@M['BIELLE_PORTE']; z=T[:3,:3]@np.array([0,0,1.]); zb=B[:3,:3]@np.array([0,0,1.])
    c=(J@M['VERIN_TIGE']@np.r_[G.VERIN_TIGE0,1])[:3]-BASE; p=(B@np.r_[G.BIELLE_FUT0,1])[:3]-BASE
    t=T[:3,:3]@((G.VERIN_FIXE-G.VERIN_TIGE0)/np.linalg.norm(G.VERIN_FIXE-G.VERIN_TIGE0)); b=B[:3,:3]@((G.BIELLE_PORTE0-G.BIELLE_FUT0)/np.linalg.norm(G.BIELLE_PORTE0-G.BIELLE_FUT0))
    print(v,'axe oeil dans la jambe',z,'%.1f deg'%np.degrees(np.arccos(z[2])),'centre',c,'tige vers',t,'| bielle axe',zb,'%.1f deg'%np.degrees(np.arccos(zb[2])),'vers',b)
Z=np.load('jambe.npz',allow_pickle=True); print(list(Z.keys()))
