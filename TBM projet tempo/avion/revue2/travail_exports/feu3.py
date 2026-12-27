from j2lib import *
z=np.load('bl_feu.npz')
def zone(P):
    r=[]
    for p in P:
        q=p['P'][:,2][p['I']];k=(q.max(1)>-1.95)&(q.min(1)<-1.80)
        if k.any(): r.append(dict(p,I=p['I'][k]))
    return r
for l in (0,1,2):
    P=z['P%d'%l];print('LOD',l,'boite',np.round(P.min(0)*39.37,2),np.round(P.max(0)*39.37,2))
    cap=zone([p for p in G('CAPOT',l).prims(F) if p['mat']=='TBM960_CAPOT']);fus=zone([dict(P=P,I=z['I%d'%l],mat='feuillure',noeud='')])
    # bord avant de la peau du fuselage au meme niveau : la feuillure ne doit pas non plus depasser la peau
    peau=zone([p for p in G('FUSELAGE',l).prims({}) if p['noeud']=='FUSELAGE_MESH' and p['mat']=='TBM960_FUSELAGE_AV'])
    for ain in (-73.0,-73.3,-73.6,-73.9,-74.4,-74.8):
        d=[]
        for deg in range(-120,121,4):
            rc,_=ray(cap if ain>-74.2 else peau,np.radians(deg),ain/39.37);rf,_=ray(fus,np.radians(deg),ain/39.37);d.append((rc-rf)*1000)
        d=np.array(d);ok=np.isfinite(d)
        if ok.any(): print('LOD',l,'feuillure neuve a',ain,'sous le capot' if ain>-74.2 else 'sous la peau','n',ok.sum(),'min %.2f mm med %.2f, devant %d'%(np.nanmin(d),np.nanmedian(d),(d[ok]<0).sum()),'angles',[a for a,b in zip(range(-120,121,4),d) if b<0][:20])
