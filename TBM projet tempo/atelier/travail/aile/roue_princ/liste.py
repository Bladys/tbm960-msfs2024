# liste des chaines du corps de frein, repere monte (z = 0), longueur > lmin
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
from arcs import *
from tourne import installe
L=chaines(traits('frein_corps')); I=installe(L,0)
lmin=float(sys.argv[2]); box=[float(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else (-5,5,-5,5)
k=0
for c in I:
    s=np.hypot(*np.diff(c,axis=0).T).sum()
    if s<lmin or c[:,0].min()>box[1] or c[:,0].max()<box[0] or c[:,1].min()>box[3] or c[:,1].max()<box[2]: continue
    n=len(c); idx=np.unique(np.linspace(0,n-1,min(n,14)).astype(int)); print('%3d L%5.2f n%3d '%(k,s,n)+' '.join('(%.2f,%.2f)'%tuple(c[i]) for i in idx)); k+=1
