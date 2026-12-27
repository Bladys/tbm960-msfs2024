import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import *
import glob
for R,t in((SRC,'SRC'),(CMP,'CMP')):
    for m in("Fuselage","Train","Capot","Moteur","Helice"):
        for f in sorted(glob.glob(R+"TBM960_%s/model/*_LOD*.gltf"%m)):
            g=json.load(open(f,encoding='utf-8')); L=[i for i,x in enumerate(g['materials']) if x['name'].upper()=='LIGHTS']
            if not L: continue
            N=[]
            for n in g['nodes']:
                if 'mesh' in n and any(p.get('material') in L for p in g['meshes'][n['mesh']]['primitives']): N.append((n['name'],len(g['meshes'][n['mesh']]['primitives'])))
            print(t,os.path.basename(f),N,g['materials'][L[0]].get('emissiveFactor'),g['materials'][L[0]].get('extensions'))
