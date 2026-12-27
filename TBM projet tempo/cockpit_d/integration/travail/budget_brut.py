import sys,json,os,glob,collections,numpy as np; sys.path[:0]=['outils','../socle']; import gltf_ecrit, morceaux as MO
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
B='projet/model/'; T='projet/texture/'
print('== modules niveau 0'); tout=collections.OrderedDict(); allm={}
for f in sorted(glob.glob(B+'*_LOD0.gltf')):
    j=json.load(open(f,encoding='utf-8')); t=v=0; M=collections.Counter()
    for n in j['nodes']:
        if 'mesh' not in n: continue
        for p in j['meshes'][n['mesh']]['primitives']: a=j['accessors'][p['indices']]['count']//3; t+=a; v+=j['accessors'][p['attributes']['POSITION']]['count']; M[j['materials'][p['material']]['name']]+=a
    print('%-28s %8d tri %8d som %3d mat'%(os.path.basename(f)[7:-10],t,v,len(M)), dict(M.most_common()) if 'COCKPIT' not in f else '')
    for m,c in M.items(): allm.setdefault(m,[]).append((os.path.basename(f)[7:-10],c))
print('matieres distinctes',len(allm))
d=gltf_ecrit.Doc(B+'TBM960_COCKPIT_LOD0.gltf'); j=d.j; mm=j['materials']
print('== poste par matiere'); R={}
for n in j['nodes']:
    if 'mesh' not in n: continue
    for p in j['meshes'][n['mesh']]['primitives']:
        m=mm[p['material']]['name']; r=R.setdefault(m,[0,0,collections.Counter()]); c=j['accessors'][p['indices']]['count']//3; r[0]+=c; r[1]+=j['accessors'][p['attributes']['POSITION']]['count']; r[2][n['name']]+=c
for m,r in sorted(R.items(),key=lambda e:-e[1][0]): print('%-20s %7d tri %7d som'%(m,r[0],r[1]),r[2].most_common(9))
print('== images poste')
for f in sorted(glob.glob(T+'CKP_*.png')): im=Image.open(f); print(os.path.basename(f),im.size,im.mode,'fichier %.1f Mo'%(os.path.getsize(f)/1e6))
