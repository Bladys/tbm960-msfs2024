import warnings, sys
warnings.filterwarnings("ignore")
sys.path.insert(0,'volets_doc')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from ell import G, pts
    from rectif import plan, Ji, X
    from arcfit import circ
import numpy as np
s=Ji@X
def fitarcs(k,sel,n=14):
    cs=[i for i,it in enumerate(G[k]['items']) if it[0]=='c']
    P=np.vstack([plan(pts(G[k]['items'][cs[i]],n)) for i in sel]); return circ(P)
for lab,k,sel in [('galet avant, bord 1',233,[0,1,2]),('galet avant, bord 2',247,[2,3]),('galet avant, bord 3',247,[4,5,6]),('galet avant, moyeu',247,[7,8]),
                  ('galet arriere, bord 1',249,[0,1]),('galet arriere, bord 2',249,[2,3]),('galet arriere, bord 3',249,[4,5])]:
    c,e=fitarcs(k,sel); print('%-24s centre %.2f %.2f R %.2f ecart %.3f'%(lab,c[0],c[1],c[2],e))
C=np.array([189.76,-256.2]); R=219.0
print('decalage',s)
# un rouleau: centre sur l arc a une profondeur d: c = c0 + d*s ; c0 sur cercle R autour de C (face proche)
for lab,k,sel in [('avant1',233,[0,1,2]),('avant2',247,[2,3]),('avant3',247,[4,5,6]),('avant moyeu',247,[7,8]),('arriere1',249,[0,1]),('arriere2',249,[2,3]),('arriere3',249,[4,5])]:
    c,e=fitarcs(k,sel); c=c[:2]
    # solve |c - d*s - C| = R
    a=s@s; b=-2*s@(c-C); cc=(c-C)@(c-C)-R*R; D=b*b-4*a*cc
    r=[(-b+t*np.sqrt(D))/(2*a) for t in (-1,1)] if D>0 else []
    print(lab,'profondeurs possibles / face proche',np.round(r,2),'angles',[round(float(np.degrees(np.arctan2(*(c-d*s-C)))),2) for d in r])
