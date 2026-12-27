# empilement axial releve sur les vues isometriques Parker : z = -v/racine(2) (vers l'observateur)
import sys, math
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
from arcs import *
q2=math.sqrt(2)
def petits(nom,rmin,rmax,u0=None,v0=None,lmin=.3,emax=.03):
    out=[]
    for r,a,b,e,L,g0,g1 in arcs(nom,emax=emax,lmin=lmin,u0=u0,v0=v0,rmin=rmin,rmax=rmax):
        if abs(g1-g0)>150: out.append((r,a,b,abs(g1-g0)))
    return out
def ajuste(P,R=None):
    P=np.array(P); a,b,r,e=cercle(P); return a,b,r,e
print('--- trous des six vis du corps (r .15)')
T=[]
for r,a,b,g in petits('frein_corps',.10,.20): print('  r %.3f (%.3f, %.3f) %.0f'%(r,a,b,g))
print('--- vis du tube de couple : trous')
P=[]
V0=37.273*12.6+40
for r,a,b,g in petits('frein_couple',.08,.30,v0=V0,lmin=.25): print('  r %.3f (%.3f, %.3f) %.0f'%(r,a,b,g))
print('--- roue frein : points extremes des tenons')
L=traits('roue_frein')
S=np.concatenate(L); r=np.hypot(S[:,0],S[:,1])
# bout des tenons : pour chaque point, z si r=4.62..4.64
for f in (4.50,4.60,4.64,4.70,4.75,4.84):
    # plus petit v atteint pour u donne
    pass
C=chaines(L)
k=0
for c in C:
    s=np.hypot(*np.diff(c,axis=0).T).sum()
    if s<.3 or c[:,1].max()>-3.6: continue
    n=len(c); idx=np.unique(np.linspace(0,n-1,min(n,10)).astype(int)); print('%3d L%5.2f '%(k,s)+' '.join('(%.2f,%.2f)'%tuple(c[i]) for i in idx)); k+=1
