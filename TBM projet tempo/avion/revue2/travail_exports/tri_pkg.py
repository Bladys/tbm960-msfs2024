import json,glob,os,hashlib
R=r'C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\avion\revue2'
def tri(f):
    g=json.load(open(f,encoding='utf-8'));n=0
    for m in g['meshes']:
        for p in m['primitives']:
            e=p.get('extras',{}).get('ASOBO_primitive',{});n+=e['PrimitiveCount'] if 'PrimitiveCount' in e else g['accessors'][p['indices']]['count']//3
    return n,len(g['nodes']),sorted(a['name'] for a in g.get('animations',[]))
bad=0
for f in sorted(glob.glob(R+r'\paquet\Packages\**\TBM960_*_LOD*.gltf',recursive=True)):
    b=os.path.basename(f);s=os.path.join(R,'model',b)
    if not os.path.exists(s): print('absent de model',b);continue
    a,c=tri(f),tri(s);q=glob.glob(R+r'\paquet\PackageSources\**\\'+b,recursive=True);mm=all(hashlib.md5(open(x,'rb').read()).hexdigest()==hashlib.md5(open(s,'rb').read()).hexdigest() for x in q);bm=all(hashlib.md5(open(x[:-5]+'.bin','rb').read()).hexdigest()==hashlib.md5(open(s[:-5]+'.bin','rb').read()).hexdigest() for x in q)
    print(b,'paquet',a[0],'source',c[0],'OK' if a[0]==c[0] else 'ECART','anim',a[2]==c[2],'PackageSources identique',mm and bm)
