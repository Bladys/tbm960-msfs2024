import json,glob,os,numpy as np
R=r'C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\avion\revue2'
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NB={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def ouvre(f):
    g=json.load(open(f,encoding='utf-8'));B=[open(os.path.join(os.path.dirname(f),b['uri']),'rb').read() for b in g['buffers']]
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];t=CT[a['componentType']];n=NB[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride',0) or np.dtype(t).itemsize*n
        d=np.frombuffer(B[v['buffer']],np.uint8,count=s*(a['count']-1)+np.dtype(t).itemsize*n,offset=o);x=np.lib.stride_tricks.as_strided(d,(a['count'],np.dtype(t).itemsize*n),(s,1)).copy().view(t).reshape(-1,n)
        return x.astype(float)/(32767 if (a.get('normalized') and t==np.int16) else 1) if t!=np.uint32 and t!=np.uint16 or n>1 else x
    return g,acc
src=R+r'\model\TBM960_HELICE_LOD0.gltf';pk=[f for f in glob.glob(R+r'\paquet\Packages\**\TBM960_HELICE_LOD0.gltf',recursive=True)]
g,acc=ouvre(src)
for m in g['meshes']:
    for p in m['primitives']:
        print('SOURCE',m['name'],g['materials'][p['material']]['name'],'sommets',g['accessors'][p['attributes']['POSITION']]['count'],'tri',g['accessors'][p['indices']]['count']//3,'indices type',g['accessors'][p['indices']]['componentType'],list(p['attributes']))
for f in pk:
    g2,acc2=ouvre(f)
    for m in g2['meshes']:
        for p in m['primitives']:
            A=p['attributes'];a=g2['accessors'][A['POSITION']];e=p.get('extras',{}).get('ASOBO_primitive',{})
            print('PAQUET',m['name'],g2['materials'][p['material']]['name'],'sommets',a['count'],'comp',a['componentType'],a['type'],'indices',g2['accessors'][p['indices']]['count'],'tri',e.get('PrimitiveCount'),'vtx',e.get('VertexCount'),'base',e.get('BaseVertexIndex'),'start',e.get('StartIndex'),e.get('VertexType'))
