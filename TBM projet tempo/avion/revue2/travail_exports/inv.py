import json,glob,os,sys
M='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/model/'
for f in ['TBM960_HELICE_LOD0','TBM960_CAPOT_LOD0','TBM960_MOTEUR_LOD0','TBM960_TRAIN_LOD0','TBM960_FUSELAGE_LOD0']:
    g=json.load(open(M+f+'.gltf',encoding='utf8'))
    print('=====',f,list(g.keys()), g.get('extensionsUsed'), g.get('extensionsRequired'))
    print(' asset',g['asset'], 'scenes',[ (s.get('name'),len(s['nodes'])) for s in g['scenes']])
    for i,m in enumerate(g['materials']):
        print(' MAT',i,json.dumps(m,ensure_ascii=False))
    print(' IMG',[im.get('uri') for im in g.get('images',[])])
    print(' ANIM',[(a.get('name'),len(a['channels'])) for a in g.get('animations',[])])
