import sys,glob,os,numpy as np; sys.path[:0]=['outils','../socle']; import gltf_ecrit
from PIL import Image,ImageDraw; Image.MAX_IMAGE_PIXELS=None
d=gltf_ecrit.Doc('projet/model/TBM960_COCKPIT_LOD0.gltf'); j=d.j; H=np.load('travail/jamais_vu.npz') if os.path.exists('travail/jamais_vu.npz') else None; U={}
for n in j['nodes']:
    if 'mesh' not in n: continue
    for p in j['meshes'][n['mesh']]['primitives']:
        m=j['materials'][p['material']]['name']
        if not m.startswith('CKP_') or 'TEXCOORD_0' not in p['attributes']: continue
        uv=d.D[p['attributes']['TEXCOORD_0']]; uv=uv.view(np.float16) if uv.dtype==np.uint16 else uv; uv=np.asarray(uv,float).reshape(-1,2)%1.0000001; I=np.asarray(d.D[p['indices']]).reshape(-1,3).astype(int); X=np.asarray(d.D[p['attributes']['POSITION']],float)*1000
        U.setdefault(m,[]).append((n['name'],uv[I],X[I]))
for m,L in U.items():
    if not os.path.exists('projet/texture/%s_NORM.png'%m): continue
    im=Image.new('L',(2048,2048)); g=ImageDraw.Draw(im); au=am=0; dens=[]
    for nom,t,x in L:
        for q in t: g.polygon([(a*2048,b*2048) for a,b in q],fill=1)
        a=.5*abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])); b=.5*np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1); ok=(a>0)&(b>1e-3); dens.append(np.c_[np.sqrt(a[ok]/b[ok])*4096,b[ok]])
    M=np.asarray(im)>0; D=np.vstack(dens); o=np.argsort(D[:,0]); c=np.cumsum(D[o,1])/D[:,1].sum(); print('%-14s planche occupee %4.0f %%, px/mm a 4096 : 10 %% %.1f, median %.1f, 90 %% %.1f'%(m,100*M.mean(),*[D[o,0][np.searchsorted(c,v)] for v in (.1,.5,.9)]),flush=True)
    for s in ('ALBD','COMP','NORM'):
        f='projet/texture/%s_%s.png'%(m,s); a=Image.open(f).convert('RGB')
        if a.size[0]<2048: print('   ',s,a.size); continue
        n=a.size[0]; b=a.resize((n//2,n//2),Image.BOX).resize((n,n),Image.BILINEAR); e=np.abs(np.asarray(a).astype(np.int16)-np.asarray(b)).max(2); k=np.asarray(im.resize((n,n),Image.NEAREST))>0; e=e[k]; print('    %s %d -> %d : ecart moyen %.2f niveaux sur 255, 99 %% sous %d, points a plus de 12 : %.2f %%'%(s,n,n//2,e.mean(),np.percentile(e,99),100*(e>12).mean()),flush=True)
