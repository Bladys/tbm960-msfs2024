import sys,re,html,glob,os
D=sys.argv[1]+'/doc_msfs'
for f in sorted(glob.glob(D+'/wt_g3000v2_*.md')):
    t=html.unescape(open(f,encoding='utf8').read())
    m=re.search(r'<ModelBehaviors>.*?</ModelBehaviors>',t,re.S)
    src=m.group(0) if m else t
    print('####',os.path.basename(f),'source',len(src))
    print('  gabarits:',', '.join(re.findall(r'<Template Name="([^"]+)"',src)))
    print('  fonctions:',', '.join(re.findall(r'<ParametersFn Name="([^"]+)"',src)))
    print('  evenements H:',sorted(set(re.findall(r'>H:([^)\s,]+)',src)))[:80])
    print('  variables L:',sorted(set(re.findall(r'L:([A-Za-z0-9_#]+)',src)))[:60])
    print('  noeuds/anims:',sorted(set(x for x in re.findall(r'<(?:NODE_ID|ANIM_NAME)[A-Z0-9_]*>([^<]+)<',src)))[:90])
