import re,html,sys,io
sys.stdout.reconfigure(encoding='utf-8')
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
t=re.sub(r'<(script|style)[\s\S]*?</\1>','',t); t=re.sub(r'</t[dh]>',' | ',t); t=re.sub(r'<(tr|p|li|h\d|br)[^>]*>','\n',t); t=html.unescape(re.sub(r'<[^>]+>','',t)); t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
a=t.find(sys.argv[2],int(sys.argv[4]) if len(sys.argv)>4 else 0); print(len(t),a); print(t[a:a+int(sys.argv[3])])
