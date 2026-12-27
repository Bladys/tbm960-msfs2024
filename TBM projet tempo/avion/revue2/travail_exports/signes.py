import sys,glob,os
from gl import *
import gl
P='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/paquet/Packages/rays-aircraft-tbm960-nez/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/'
def sauts(g,aff=True,seuil=0.0):
    tot=0;nr=0
    for a in g.anims:
        A=g.anims[a]
        for c in A['channels']:
            if c['target'].get('path')!='rotation': continue
            nr+=1
            q=g.acc(A['samplers'][c['sampler']]['output']).astype(float);q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9);d=(q[1:]*q[:-1]).sum(1);k=np.nonzero(d<seuil)[0]
            if len(k):
                tot+=len(k)
                if aff: print('  ',a,g.N[c['target']['node']]['name'],k[:4],q[k[0]].round(4),q[k[0]+1].round(4),'dot %.4f'%d[k[0]])
    return tot,nr
if __name__=='__main__':
    print('SOURCE');
    for m,n in (('HELICE',0),('CAPOT',0),('TRAIN',0),('FUSELAGE',0)): print(m,sauts(G(m,n)))
    print('COMPILE')
    for d,m in (('TBM960_Helice','HELICE'),('TBM960_Capot','CAPOT'),('TBM960_Train','TRAIN'),('TBM960_Fuselage','FUSELAGE')):
        f=P+d+'/model/'
        g=G('TBM960_%s_LOD0'%m,None,f)
        print(m,list(g.g.get('extensionsUsed',[])),sauts(g))
        a=list(g.anims.values())[0];s=a['samplers'][0];print('   acc sortie',g.g['accessors'][s['output']])
