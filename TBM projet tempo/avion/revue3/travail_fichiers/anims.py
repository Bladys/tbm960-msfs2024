# signes des quaternions voisins, normes, clés, boucles ; amplitude maximale entre clés
import json
from structure_liste import noms
from gl import *
sig=0
for nom,l in noms:
    g=G(nom,l)
    for an,a in g.anims.items():
        cib={}
        for c in a['channels']:
            sm=a['samplers'][c['sampler']];ti=g.acc(sm['input'])[:,0];v=g.acc(sm['output']).astype(float)
            nd=g.N[c['target']['node']]['name'];p=c['target']['path']
            cib.setdefault(nd,[]).append(p)
            if sm.get('interpolation','LINEAR')!='LINEAR': print('   interp',nom,l,an,nd,p,sm.get('interpolation'))
            if (np.diff(ti)<=0).any(): print('   TEMPS NON CROISSANT',nom,l,an,nd,p)
            if p=='rotation':
                q=v/np.linalg.norm(v,axis=1,keepdims=True)
                if (np.abs(np.linalg.norm(v,axis=1)-1)>1e-3).any(): print('   QUAT NON UNITAIRE',nom,l,an,nd)
                d=(q[1:]*q[:-1]).sum(1);k=np.nonzero(d<0)[0]
                if len(k): sig+=len(k);print('   SIGNE CHANGE',nom,'LOD%d'%l,an,nd,'cles',k[:6],'t',ti[k[:6]],'dot',d[k[:6]])
                ang=np.degrees(2*np.arccos(np.clip(np.abs(d),0,1)))
                if len(ang) and ang.max()>45: print('   grand pas',nom,'LOD%d'%l,an,nd,'%.1f deg entre cles a t=%.3f'%(ang.max(),ti[np.argmax(ang)]))
            if np.isnan(v).any(): print('   NAN',nom,l,an,nd,p)
        if l==0: print(nom,l,an,'duree',round(g.duree(an),4),'cibles',{k:len(v) for k,v in cib.items()})
print('changements de signe :',sig)
