from gl import *;from rast import *
from PIL import Image
F=dict(TRAIN_AVANT=0.84,TRAIN_AVANT_DIRECTION=0.0)
S=Image.new('RGB',(2000,1000))
def arr(im): return Image.fromarray(((np.clip(im,0,1)*255) if im.dtype!=np.uint8 else im).astype(np.uint8))
for i,l in enumerate((0,1,2,3,4)):
    pr=G('TRAIN',l).prims(F,lambda n:not n.startswith(('ROUE_FLOUE','ROUE_COLL')))
    w=[p for p in pr if p['noeud'].startswith('ROUE')];print(l,[(p['noeud'],p['mat'],len(p['I'])) for p in w])
    c=np.concatenate([p['P'] for p in w]);c=(c.min(0)+c.max(0))/2
    im,*_=rendre(pr,cam(c+np.array([1.6,0.15,0.5]),c+np.array([0,.12,0]),32,400,500));S.paste(arr(im),(i*400,0))
    im,T,Z,Pi=rendre(pr,cam(c+np.array([-1.6,0.15,0.5]),c+np.array([0,.12,0]),32,400,500));S.paste(arr(im),(i*400,500))
S.save('img/roue.png')
