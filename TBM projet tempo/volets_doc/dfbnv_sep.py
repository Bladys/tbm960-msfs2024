from PIL import Image, ImageDraw
import numpy as np
Image.MAX_IMAGE_PIXELS=None
T='C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/'
sep=Image.open(T+'webfetch-1797928539246-xjk2z9.jpg').convert('RGB')
z=Image.open('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_photos/avions/z_DFBNV_sep_aile.png').convert('L'); print(z.size)
def loc(im,zc,ech):
    a=np.asarray(im.convert('L').resize((im.width//4,im.height//4))).astype(float); b=np.asarray(zc.resize((max(8,int(zc.width/ech/4)),max(8,int(zc.height/ech/4))))).astype(float)
    if b.shape[0]>a.shape[0] or b.shape[1]>a.shape[1]: return (0,0,0)
    A=np.fft.rfft2(a-a.mean()); B=np.fft.rfft2(b-b.mean(),a.shape); c=np.fft.irfft2(A*np.conj(B),a.shape)
    e=np.fft.irfft2(np.fft.rfft2((a-a.mean())**2)*np.conj(np.fft.rfft2(np.ones(b.shape),a.shape)),a.shape); n=c/np.sqrt(np.maximum(e,1)*((b-b.mean())**2).sum()); i=np.unravel_index(n.argmax(),n.shape); return n.max(),i[1]*4,i[0]*4
r=max((loc(sep,z,e)+(e,) for e in np.arange(.8,2.6,.1)),key=lambda t:t[0]); print(r)
s,ox,oy,e=r
def px(x,y): return (ox+x/e,oy+y/e)
def crop(im,c,w,h,z,g=1.0,k=1.6):
    b=(int(c[0]-w/2),int(c[1]-h/2),int(c[0]+w/2),int(c[1]+h/2)); a=im.crop(b).resize((w*z,h*z),Image.BICUBIC)
    a=a.point([min(255,int(255*min(1,(i/255*k))**g)) for i in range(256)]*3); d=ImageDraw.Draw(a)
    for x in range((b[0]//50+1)*50,b[2],50): d.line([((x-b[0])*z,0),((x-b[0])*z,14)],fill=(255,0,0)); d.text(((x-b[0])*z+2,2),str(x),fill=(255,60,0))
    for y in range((b[1]//50+1)*50,b[3],50): d.line([(0,(y-b[1])*z),(14,(y-b[1])*z)],fill=(255,0,0)); d.text((18,(y-b[1])*z-6),str(y),fill=(255,60,0))
    return a
im=[crop(sep,px(*c),int(260/e)+20,int(70/e)+12,7,.9,k) for c,k in (((180,495),1.5),((185,805),1.5),((180,1082),1.5))]
o=Image.new('RGB',(max(i.width for i in im),sum(i.height for i in im)+20),'white'); y=0
for i in im: o.paste(i,(0,y)); y+=i.height+10
o.save('volets_doc/dfbnv_sep_joints.png'); print(o.size)
