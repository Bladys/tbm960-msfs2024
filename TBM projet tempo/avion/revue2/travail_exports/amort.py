from gl import *
import json
IN=39.37007874
g=G('TRAIN',0);i=g.idx['TRAIN_ROUE']
for f in np.r_[0,.1,.2,.3,.4,.45,.49,.5,.51,.55,.6,.7,.8,.84,.9,.95,1.0]:
    w=g.monde(dict(TRAIN_AVANT=f,TRAIN_AVANT_DIRECTION=0.5));print('%.2f'%f,(w[i][:3,3]*IN).round(2))
a=g.anims['TRAIN_AVANT']
for c in a['channels']:
    n=g.N[c['target']['node']]['name']
    if n in('TRAIN_COULISSANT','TRAIN_JAMBE'):
        s=a['samplers'][c['sampler']];t=g.acc(s['input'])[:,0];v=g.acc(s['output']);print(n,c['target']['path'],s.get('interpolation'),len(t),t[:3],t[-3:]);
        for k in (0,100,199,200,201,210,250,300,400): 
            if k<len(v): print('   ',k,v[k].round(4))
O=json.load(open('bl_objets.json'))['objs'];ix=[k for k,o in enumerate(O) if o['nom'] in('ROUE_PNEU',)]
for n in ('ouv0','train75','train50','train0','gouv'):
    z=np.load('bl_%s.npz'%n);P=z['P'][np.isin(z['K'],ix)];Q=np.stack([P[:,0],P[:,2],-P[:,1]],1)*IN;print(n,'pneu boite',Q.min(0).round(2),Q.max(0).round(2),'centre',((Q.min(0)+Q.max(0))/2).round(2))
