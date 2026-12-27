# Extrait le texte (sans les images) du journal complet du collegue arrete, pour retrouver le milieu coupe.
import json,sys
src,dst=sys.argv[1],sys.argv[2]
out=open(dst,'w',encoding='utf-8'); n=0; img=0
def txt(c):
    global img
    if isinstance(c,str): return c
    if isinstance(c,list):
        r=[]
        for b in c:
            if not isinstance(b,dict): r.append(str(b)); continue
            t=b.get('type')
            if t=='text': r.append(b['text'])
            elif t=='thinking': r.append('[PENSEE] '+b.get('thinking',''))
            elif t=='tool_use': r.append('[APPEL '+b.get('name','')+'] '+json.dumps(b.get('input',{}),ensure_ascii=False))
            elif t=='tool_result': r.append('[RESULTAT] '+txt(b.get('content','')))
            elif t=='image': img+=1; r.append('(image %d)'%img)
            else: r.append('['+str(t)+']')
        return '\n'.join(r)
    return str(c)
for l in open(src,encoding='utf-8'):
    try: o=json.loads(l)
    except Exception as e: continue
    m=o.get('message')
    if not m: continue
    n+=1
    out.write('\n@@@ %d %s %s\n%s\n'%(n,o.get('timestamp','')[11:19],m.get('role'),txt(m.get('content'))))
out.close(); print(n,'messages',img,'images')
