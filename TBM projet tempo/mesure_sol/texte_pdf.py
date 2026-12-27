# -*- coding: utf-8 -*-
"""Extrait le texte brut d'un PDF simple (flux Flate, polices avec table ToUnicode). Lecture seule."""
import sys, re, zlib
d=open(sys.argv[1],'rb').read(); F=[]
for m in re.finditer(rb'stream\r?\n',d):
    try: F.append(zlib.decompressobj().decompress(d[m.end():]))
    except Exception: pass
T={}
for s in F:
    if b'beginbf' in s:
        for b in re.findall(rb'beginbfchar(.*?)endbfchar',s,re.S):
            for a,c in re.findall(rb'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>',b): T.setdefault(int(a,16),bytes.fromhex(c.decode()).decode('utf-16-be','ignore'))
        for b in re.findall(rb'beginbfrange(.*?)endbfrange',s,re.S):
            for a,e,c in re.findall(rb'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>',b):
                for i in range(int(a,16),min(int(e,16),int(a,16)+400)+1): T.setdefault(i,chr(int(c,16)+i-int(a,16)) if int(c,16)<0x110000 else '')
out=[]
for s in F:
    if b'BT' not in s or b'Tf' not in s: continue
    for x in re.findall(rb'\[(.*?)\]\s*TJ|(\((?:\\.|[^\\)])*\))\s*Tj|<([0-9A-Fa-f]+)>\s*Tj',s,re.S):
        t=''
        for h,l in re.findall(rb'<([0-9A-Fa-f]+)>|\(((?:\\.|[^\\)])*)\)',x[0] or x[1] or b'<'+x[2]+b'>'):
            if h: h=h.decode(); t+=''.join(T.get(int(h[i:i+4],16),'') for i in range(0,len(h),4))
            else: t+=l.decode('latin1')
        out.append(t)
z=''.join(o if o.endswith(' ') else o+'' for o in out); print(len(z)); 
for m in re.finditer(r'slope|sklon',z,re.I): print('...',z[max(0,m.start()-110):m.end()+150].replace('\n',' ')); 
