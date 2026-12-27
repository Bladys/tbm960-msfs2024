# unfold the sloping face that carries the strip (left front block of F-HAHF) for both photos ; measure strip width, rib pitch
import sys, numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cales/recherche/vues_tbm/outils")
from cam import proj
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter1d
D=sys.argv[1]
PV="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
F=dict(fhahf554=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg",fhahf651=PV+"TBM960_F-HAHF_2023-05_EBACE_EB237651_3840.jpg")
IM={k:np.asarray(Image.open(v).convert('RGB'),float) for k,v in F.items()}
mm=1/25.4
def face(ph,x0,x1,ac,yg,lac,sgn,dpx,flat=54.0,zc=61.3,nx=301,s0=-88,s1=88,ds=0.5):
    """s : mm along the slope from the middle of the side (+ = towards the apex) ; columns = along the block"""
    s=np.arange(s0,s1,ds); X=np.linspace(x0,x1,nx); a=np.radians(30)
    G,Sg=np.meshgrid(X,s); A=ac+np.tan(np.radians(lac))*(G-x1)
    u=sgn*(np.cos(a)*flat-np.sin(a)*Sg); z=zc+np.sin(a)*flat+np.cos(a)*Sg
    P=proj(ph,np.c_[G.ravel(),(yg+z*mm).ravel(),(A+u*mm).ravel()])+np.array(dpx)-0.5
    out=np.stack([map_coordinates(IM[ph][:,:,c],[P[:,1],P[:,0]],order=3).reshape(G.shape) for c in range(3)],-1)
    return s,X,out
L=300*mm; yG=-51.69-60/25.4
rows=[]
for ph,dpx in (('fhahf554',(-0.6,2.2)),('fhahf651',(0.0,-0.3))):
    for nm,(x0,x1,ac,lac,sgn) in dict(avant=(80.35-L,80.35,-148.65,-.9,1)).items():
        s,X,o=face(ph,x0,x1,ac,yG,lac,sgn,dpx)
        lum=o@[.299,.587,.114]; print(ph,nm,'shape',o.shape)
        # strip profile for ten slices along the block
        for i0 in range(0,300,30):
            p=np.median(lum[:,i0:i0+30],1); b=np.median(p); m=(np.abs(s)<40); k=np.where(m)[0][np.argmax(p[m])]; h=(p[k]+np.percentile(p[m],20))/2
            i=k
            while i>0 and p[i]>h: i-=1
            j=k
            while j<len(p)-1 and p[j]>h: j+=1
            print('   from inner end %3d-%3d mm : max %5.1f at s %5.1f ; half height width %4.1f (%.1f to %.1f)'%(i0,i0+30,p[k],s[k],s[j]-s[i],s[i],s[j]))
        im=np.clip(255*(np.clip(o,0,255)/255)**.55,0,255).astype(np.uint8)[::-1]; rows.append(Image.fromarray(im).resize((300*6,176*6),Image.BICUBIC))
w=Image.new('RGB',(rows[0].width,sum(r.height+8 for r in rows)),'red'); y=0
for r in rows: w.paste(r,(0,y)); y+=r.height+8
w.save(D+'/rect.png'); print(w.size)
