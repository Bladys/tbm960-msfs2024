import gl,json
from faces import *
N='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/';A='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/model/'
CO=np.array([(0,0),(2500,1),(5000,2),(30000,12),(60000,24),(150000,60),(250000,100),(500000,141.4),(1000000,199.7)],float)
import re
for nom in('FUSELAGE','CAPOT','MOTEUR','TRAIN','HELICE'):
    s=[float(a) for a in re.findall(r'minSize="([\d.]+)"',open(N+'TBM960_%s.xml'%nom,encoding='utf8').read())]
    for M,t in((A,'avant'),(N,'apres')):
        r=[]
        for l in range(LODS[nom]):
            g=G(nom,l,M);v=sum(g.g['accessors'][p['attributes']['POSITION']]['count'] for n in g.N if 'mesh' in n for p in g.g['meshes'][n['mesh']]['primitives']);f=float(np.interp(v,CO[:,0],CO[:,1]));r.append('%d: %d som plancher %.1f%%%s'%(l,v,f,' > XML %g'%s[l] if t=='apres' and f>s[l]+.05 and l<LODS[nom]-1 else ''))
        print(nom,t,' | '.join(r))
# materiaux : identiques d'un niveau a l'autre et d'un export a l'autre
def norme(m,g):
    m=json.loads(json.dumps(m))
    def tx(o):
        if isinstance(o,dict):
            if 'index' in o and isinstance(o['index'],int): o['index']=g['images'][g['textures'][o['index']].get('source',g['textures'][o['index']].get('extensions',{}).get('MSFT_texture_dds',{}).get('source',0))]['uri'].split('/')[-1]
            for v in o.values(): tx(v)
        elif isinstance(o,list):
            for v in o: tx(v)
    tx(m);return json.dumps(m,sort_keys=True)
ref={}
for nom in('FUSELAGE','CAPOT','MOTEUR','TRAIN','HELICE'):
    for l in range(LODS[nom]):
        g=G(nom,l,N).g
        for m in g['materials']:
            s=norme(m,g)
            if m['name'] in ref and ref[m['name']][0]!=s: print('MATERIAU DIFFERENT',m['name'],nom,l,'contre',ref[m['name']][1])
            ref.setdefault(m['name'],(s,(nom,l)))
av={}
for nom in('FUSELAGE','CAPOT','MOTEUR','TRAIN','HELICE'):
    g=G(nom,0,A).g
    for m in g['materials']: av[m['name']]=norme(m,g)
for k,(s,_) in ref.items():
    if k not in av: print('materiau nouveau',k)
    elif av[k]!=s: print('materiau change depuis revue2',k,'\n   avant',av[k][:700],'\n   apres',s[:700])
# sens des normales et des images
for nom in('FUSELAGE','CAPOT','MOTEUR','TRAIN','HELICE'):
    for l in range(min(3,LODS[nom])):
        inv=0;tot=0;L=[];mir=0;mt=0;ML=[]
        for p in G(nom,l,N).prims(F0):
            a,b,c=(p['P'][p['I'][:,k]] for k in range(3));n=np.cross(b-a,c-a);ar=np.linalg.norm(n,axis=1)/2;nv=p['N'][p['I']].sum(1);d=(n*nv).sum(1)<0;tot+=ar.sum();inv+=ar[d].sum()
            if ar[d].sum()/.0254**2>1: L.append((round(ar[d].sum()/.0254**2,1),p['noeud'],p['mat'],np.round(a[d][np.argmax(ar[d])]/.0254,1)))
            if p['mat'] in('TBM960_ETIQUETTES','Registration_Number'):
                u=p['uv'][p['I']];s=(u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1]);k=s>1e-12;mt+=len(s);mir+=k.sum()
                if k.any(): ML.append((p['noeud'],p['mat'],int(k.sum()),np.round(a[k][0]/.0254,1)))
        L.sort(key=lambda x:-x[0]);print(nom,'LOD%d'%l,'normales opposees a la face : %.1f po2 sur %.0f'%(inv/.0254**2,tot/.0254**2),L[:5],'| etiquettes en miroir %d sur %d'%(mir,mt),ML[:4])
