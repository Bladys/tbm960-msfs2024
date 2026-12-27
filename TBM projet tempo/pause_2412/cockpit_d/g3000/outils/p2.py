# profil en pixels natifs (1920 x 1200) : segments non noirs, avec couleur moyenne ; h:y:x0-x1 ou v:x:y0-y1
import sys, numpy as np
from PIL import Image
im=np.asarray(Image.open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/16c_mfd_capture_moteur_coupe.jpg').convert('RGB')).astype(int)
def cl(c):
    r,g,b=(int(x) for x in c); M=max(r,g,b)
    if M<55: return '.'
    if min(r,g,b)>170: return 'B'
    if abs(r-g)<28 and abs(g-b)<28: return 'g'
    if r>120 and g>120 and b<130: return 'J'
    if r>1.6*max(g,b): return 'R'
    if g>1.3*max(r,b): return 'V'
    if g>90 and b>90 and r<0.75*min(g,b): return 'C'
    return '?'
for s in sys.argv[1:]:
    a,p,z=s.split(':'); p=int(p); u,v=(int(x) for x in z.split('-'))
    L=im[p,u:v] if a=='h' else im[u:v,p]
    t=''.join(cl(c) for c in L); o=[]; i=0
    while i<len(t):
        j=i
        while j<len(t) and t[j]==t[i]: j+=1
        if t[i]!='.':
            m=L[i:j].mean(axis=0).astype(int); o.append('%s[%d-%d)%s'%(t[i],u+i,u+j,'' if t[i] in 'B' else '(%d,%d,%d)'%tuple(m)))
        i=j
    print(('y=' if a=='h' else 'x=')+str(p),' '.join(o))
