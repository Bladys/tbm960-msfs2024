F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py'
s=open(F,encoding='utf-8').read()
a='_rev = revolution\n'
assert s.count(a)==1
s=s.replace(a,'_rev, _rect = revolution, rect\n\n\ndef rect(l, h, r=0.0, cx=0.0, cy=0.0, pas=45): return _rect(l, h, r, cx, cy, pas)                 # coins en deux facettes\n')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
