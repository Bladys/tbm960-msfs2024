from j2lib import *
def zone(P):
    r=[]
    for p in P:
        z=p['P'][:,2][p['I']];k=(z.max(1)>-1.95)&(z.min(1)<-1.80)
        if k.any(): r.append(dict(p,I=p['I'][k]))
    return r
for l in (0,1,2):
    cap=zone([p for p in G('CAPOT',l).prims(F) if p['mat']=='TBM960_CAPOT'])
    fus=zone([p for p in G('FUSELAGE',l).prims({}) if p['noeud']=='FUSELAGE_MESH' and p['mat']=='TBM960_FUSELAGE_AV'])
    for nouv in (0,1):
        Q=[]
        for p in fus:
            P=p['P'].copy();z=P[:,2]*39.37;y=P[:,1]*39.37;x=P[:,0]*39.37;r=np.hypot(x,y-3.0)
            # levre avant de la feuillure : sommets a l'avant du bord de peau (z > bord+1,0) et proches de la peau
            bord=-3.85-np.maximum(69.40,69.65+.039*y)-.063;s=(z>bord+0.9)&(z<bord+1.6)&(r>15)
            if nouv: f=(1-.185/r)[s];P[s,0]*=f;P[s,1]=(3.0+(y[s]-3.0)*f)/39.37
            Q.append(dict(p,P=P))
        for ain in (-73.0,-73.3,-73.6,-73.9):
            d=[]
            for deg in range(-120,121,4):
                rc,_=ray(cap,np.radians(deg),ain/39.37);rf,_=ray(Q,np.radians(deg),ain/39.37);d.append((rc-rf)*1000)
            d=np.array(d);ok=np.isfinite(d)
            print('LOD',l,'nouvelle' if nouv else 'exportee','a',ain,'n',ok.sum(),'min %.2f mm, devant %d/%d'%(np.nanmin(d),(d[ok]<0).sum(),ok.sum()))
