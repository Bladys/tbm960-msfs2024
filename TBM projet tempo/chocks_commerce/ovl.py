# lay my catalogue-type section (scaled) on the F-HAHF end face, through the solved cameras of the photo topic ; find scale, position, compare rib count
import sys, json, numpy as np
sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cales/recherche/vues_tbm/outils")
sys.dont_write_bytecode=True
from cam import proj, coupe, C
from PIL import Image, ImageDraw
O,D=sys.argv[1:3]
PV="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
F=dict(fhahf554=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg",fhahf651=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237651_3840.jpg")
S=json.load(open(O+'/section/section_cale_type_geneve_167x152.json')); pol=np.array(S['outline']); mm=1/25.4; L=300*mm
yG=-51.69-60/25.4
def bloc(x0,x1,ac,yg,lac,face,k=1.0,dz=None):
    A=lambda x:ac+np.tan(np.radians(lac))*(x-x1); p=pol*k; out=[]
    q=np.vstack([p,p[:1]])
    for x in (x1,x0): out.append((np.c_[np.full(len(q),x),yg+q[:,1]*mm,A(x)+q[:,0]*mm],(0,255,0) if x==x1 else (0,120,0)))
    zc=S['hole']['z']*k; t=np.linspace(0,2*np.pi,49)
    out.append((np.c_[np.full(49,x1),yg+(zc+30*np.sin(t))*mm,A(x1)+30*np.cos(t)*mm],(255,60,255)))
    # rib crests along the block on the outer slope
    n=len(p); r=np.hypot(p[:,0],p[:,1]-zc)
    for i in range(n):
        w=[r[(i+j)%n] for j in range(-5,6)]
        if r[i]==max(w) and p[i,0]*face>0 and p[i,1]>4: out.append((np.array([[x,yg+p[i,1]*mm,A(x)+p[i,0]*mm] for x in (x0,x1)]),(0,170,255)))
    c=54.0*k; a=np.radians(30); m=np.array([face*np.cos(a)*c,zc+np.sin(a)*c]); tt=np.array([-face*np.sin(a),np.cos(a)])*12.5
    P=[m-tt,m+tt]; out.append((np.array([[x0,yg+P[0][1]*mm,A(x0)+P[0][0]*mm],[x1,yg+P[0][1]*mm,A(x1)+P[0][0]*mm],[x1,yg+P[1][1]*mm,A(x1)+P[1][0]*mm],[x0,yg+P[1][1]*mm,A(x0)+P[1][0]*mm],[x0,yg+P[0][1]*mm,A(x0)+P[0][0]*mm]]),(255,255,0)))
    return out
def des(ph,box,k,bl,out,g=.5):
    im=Image.open(F[ph]).convert('RGB').crop(box).resize(((box[2]-box[0])*k,(box[3]-box[1])*k),Image.LANCZOS).point([min(255,int(255*(i/255)**g)) for i in range(256)]*3)
    raw=im.copy(); d=ImageDraw.Draw(im)
    for X,c in bl:
        P=(proj(ph,X)-[box[0],box[1]])*k; d.line([tuple(p) for p in P],fill=c,width=1)
    w=Image.new('RGB',(im.width,im.height*2+6),'white'); w.paste(raw,(0,0)); w.paste(im,(0,im.height+6)); w.save(out); print(out,w.size)
b=bloc(80.35-L,80.35,-148.65,yG,-.9,1)
des('fhahf554',(1670,1570,1800,1645),14,b,D+'/ovl554.png')
des('fhahf651',(1860,1605,1990,1685),14,b,D+'/ovl651.png')
