import warnings, sys
warnings.filterwarnings("ignore")
sys.path.insert(0,'volets_doc')
from ell import G, pts
from rectif import plan
import numpy as np
np.set_printoptions(precision=1,suppress=True)
for k in [int(v) for v in sys.argv[1].split(',')]:
    print('##',k,'w=%.2f'%(G[k].get('width') or 0))
    for it in G[k]['items']:
        P=pts(it,5 if it[0]=='c' else 2)
        q=plan(P)
        print('  ',it[0],' '.join('(%.1f,%.1f)'%tuple(v) for v in q))
