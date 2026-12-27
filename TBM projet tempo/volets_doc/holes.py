import warnings, sys, io, contextlib
warnings.filterwarnings("ignore")
sys.path.insert(0,'volets_doc')
with contextlib.redirect_stdout(io.StringIO()):
    from ell import G, pts
    from rectif import plan, Ji, X
    from arcfit import circ
import numpy as np
s=Ji@X
def circ_all(k,n=14):
    P=np.vstack([plan(pts(it,n)) for it in G[k]['items'] if it[0]=='c']); return circ(P)
print('trous: numero, centre dessine, diametre (unites)')
for k in (229,232,244,122,124,195,196,197,198,199,200,201,202,205,206,207,208,220,221,222):
    c,e=circ_all(k); print(k,'%.2f %.2f'%tuple(c[:2]),'D %.2f'%(2*c[2]),'ecart %.3f'%e)
print('trous de la platine ramenes au plan de la face proche du rail (profondeur 13.3)')
dp=[]
for a,b in ((208,(125.30,-47.20)),(207,(185.92,-37.25))):
    c,_=circ_all(a); d=(np.array(c[:2])-np.array(b)); dp.append(d@s/(s@s)); print(a,'decalage',d,'profondeur',d@s/(s@s),'reste',d-(d@s/(s@s))*s)
p=np.mean(dp); print('profondeur platine',p)
for k in (195,196,197,198,199,200,201,202,205,206,207,208):
    c,_=circ_all(k); print(k,np.round(np.array(c[:2])-p*s,2))
