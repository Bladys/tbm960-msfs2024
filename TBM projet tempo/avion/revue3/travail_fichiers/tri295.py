from faces import *
from scipy.spatial import cKDTree
IN=.0254
b=[p for p in G('FUSELAGE',0).prims(F0) if p['mat'] in('TBM960_FUSELAGE_AV','TBM960_OUVRANTS')]
for l,nd,mt,t in ((3,'FUSELAGE_MESH','TBM960_FUSELAGE_AV',295),(3,'PORTE_SOUTE_MESH','TBM960_OUVRANTS',6),(3,'PORTE_SOUTE_MESH','TBM960_OUVRANTS',52),(3,'PORTE_PILOTE_MESH','TBM960_OUVRANTS',20)):
    p=[q for q in G('FUSELAGE',l).prims(F0) if q['noeud']==nd and q['mat']==mt][0]
    I=p['I'][t];print('---',l,nd,'tri',t,'sommets',len(p['P']),'triangles',len(p['I']))
    for i in I:
        x=p['P'][i];best=[]
        for q in b:
            if q['mat']!=mt: continue
            d=np.linalg.norm(q['P']-x,axis=1);k=np.argsort(d)[:200];k=k[d[k]<d[k[0]]+.004]
            best+=[(d[j]/IN,q['noeud'],tuple(np.round(q['uv'][j]*4096).astype(int))) for j in k[:6]]
        best.sort(key=lambda z:z[0])
        print('  sommet',np.round(x/IN,2),'uv',np.round(p['uv'][i]*4096).astype(int),' niveau 0 le plus proche :',[(round(float(z[0]),2),z[1],tuple(int(w) for w in z[2])) for z in best[:3]])
