import sys,re,html
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
t=re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>','',t)
t=re.sub(r'(?i)</tr>','\n@@ROW@@\n',t)
t=re.sub(r'<[^>]+>',' ',t)
t=html.unescape(t)
rows=[re.sub(r'\s+',' ',r).strip() for r in t.split('@@ROW@@')]
open(sys.argv[2],'w',encoding='utf-8').write('\n'.join(rows))
