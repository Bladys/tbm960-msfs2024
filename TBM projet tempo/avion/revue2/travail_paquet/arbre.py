import sys; sys.path.insert(0,__file__.rsplit('/',1)[0] if '/' in __file__ else '.')
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import *
m=sys.argv[1]; lod=sys.argv[2]; R=SRC if len(sys.argv)<4 else CMP
g=G(R+"%s/model/%s_LOD%s.gltf"%(m,m.upper(),lod))
def aff(i,p):
    n=g.g['nodes'][i]; M=g.monde(i); t=M[:3,3]/IN; s=""
    if 'mesh' in n:
        L=g.pts(i,None,True); a=np.vstack([x for x,_ in L])/IN; s=" MAILLE %s v=%d x[%.1f %.1f] y[%.1f %.1f] a[%.1f %.1f]"%([m for _,m in L],len(a),a[:,0].min(),a[:,0].max(),a[:,1].min(),a[:,1].max(),a[:,2].min(),a[:,2].max())
    print("  "*p+n.get('name','?')," (%.2f %.2f %.2f)"%tuple(t),s, "" if not n.get('extensions') else list(n['extensions'].keys()))
    for c in n.get('children',[]): aff(c,p+1)
for r in g.g['scenes'][g.g.get('scene',0)]['nodes']: aff(r,0)
