# Section of the ribbed rubber chock of the Geneva type (Vulcascot "standard" 170 x 150 profile), mm ; x across, z up, ground z = 0, extrude 300 along y
import numpy as np, json, os, sys
H=os.path.dirname(os.path.abspath(__file__))
# one sixth of the section : s along the side from its middle, h outward from the centre of the section
CH=12.5; h0=54.0
V=[(13.4,54.9),(21.6,55.3),(33.1,56.9),(44.8,58.5),(57.9,58.4),(69.2,53.3),(76.0,43.88)]   # valleys ; last one on the corner axis (60 deg)
B=[3.0,3.0,3.0,2.9,3.1,3.0]      # height of each rib above the chord of its two valleys
NP=11
def bump(a,b,hh):
    a,b=np.array(a),np.array(b); d=b-a; L=np.hypot(*d); d/=L; n=np.array([-d[1],d[0]]);  n=n if n@((a+b)/2)>0 else -n
    t=np.linspace(0,1,NP); w=1-np.abs(2*t-1)**2.8; return a+np.outer(t*L,d)+np.outer(w*hh,n)
half=[(0,h0),(CH,h0)]
for i in range(len(B)): half+=[tuple(p) for p in bump(V[i],V[i+1],B[i])[(0 if i==0 else 1):]]
half=np.array(half); R=lambda a: np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
side=np.vstack([half[::-1]*[-1,1],half[1:]])[:-1]        # from corner axis to corner axis, last corner point left to the next side
pol=np.vstack([side@R(-k*2*np.pi/3).T for k in range(3)]) # side normal +h (up) first, then rotated
pol=-pol                                                 # one side down, corner up
zmin=pol[:,1].min(); pol[:,1]-=zmin; zc=-zmin
o=np.arange(len(pol)); W=np.ptp(pol[:,0]); HH=np.ptp(pol[:,1]); x1,z1=np.roll(pol[:,0],-1),np.roll(pol[:,1],-1); A=abs((pol[:,0]*z1-x1*pol[:,1]).sum()/2)
print('points',len(pol),'width',W.round(1),'height',HH.round(1),'centre of the hole above ground',round(zc,1))
hole=20.; an=A-np.pi*hole**2/4; vol=an*300/1e6; print('area cm2',round(A/100,1),'net',round(an/100,1),'volume of 300 mm',round(vol,2),'dm3 ; catalogue 5.8 kg for 250 mm -> density',round(5.5/(an*250/1e6),3),'(0.3 kg of eyebolt deducted) ; block of 300 mm',round(5.5/250*300,2),'kg')
P=dict()
for nm,Rt,hw in (('main 18x5.5',223.5,190.5),('nose 5.00-5',177.8,160.0),('main tyre not deflected',223.5,223.5)):
    x,z=pol.T; ins=np.abs(z-hw)<Rt; dx=np.where(ins,np.sqrt(np.maximum(Rt*Rt-(z-hw)**2,0)),-1e9); s=(dx+x); i=int(np.argmax(np.where(ins,s,-1e9))); D=s[i]
    P[nm]=dict(centre_to_axle_mm=round(float(D),1),between_centres_mm=round(float(2*D),1),between_feet_mm=round(float(2*D-W),1),contact_height_mm=round(float(z[i]),1)); 
    # clearance over the strip centre : middle of the right side
    c=np.array([0,zc]); m=c+np.array([np.cos(np.radians(30)),np.sin(np.radians(30))])*h0; print(nm,P[nm],'strip clearance',round(float(np.hypot(D-m[0],hw-m[1])-Rt),2))
json.dump(dict(units='mm',width=round(float(W),1),height=round(float(HH),1),length=300,outline=[[round(float(a),2),round(float(b),2)] for a,b in pol],hole=dict(x=0,z=round(float(zc),1),dia=hole),
  strip=dict(width=25,length=294,centre_distance_from_section_centre=h0,normals_deg=[30,150],thickness=0.4),spacing=P),open(H+'/section_cale_type_geneve_167x152.json','w'),indent=1)
np.savetxt(H+'/section_cale_type_geneve_167x152.csv',pol,fmt='%.2f',delimiter=',',header='x_mm,z_mm',comments='')
from PIL import Image,ImageDraw
K=7; I=Image.new('RGB',(int(W*K)+160,int(HH*K)+160),'white'); dr=ImageDraw.Draw(I); T=lambda p:(80+(p[0]+W/2)*K,I.height-80-p[1]*K)
dr.polygon([T(p) for p in pol],fill=(48,48,48)); dr.ellipse([*T((-hole/2,zc+hole/2)),*T((hole/2,zc-hole/2))],fill='white')
for a in (30,150):
    n=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); t=np.array([-n[1],n[0]]); c=np.array([0,zc]); q=[c+n*h0+t*12.5,c+n*h0-t*12.5,c+n*(h0+.6)-t*12.5,c+n*(h0+.6)+t*12.5]; dr.polygon([T(p) for p in q],fill=(250,195,20))
dr.line([(0,I.height-80),(I.width,I.height-80)],fill=(180,0,0))
if len(sys.argv)>1:
    q=np.load(sys.argv[1])*167/170; q=np.vstack([q,q[:1]]); q=q*[1,1]; q[:,1]-=q[:,1].min(); dr.line([T(p) for p in q],fill=(0,200,255),width=2)
I.save(H+'/section_cale_type_geneve_167x152.png' if len(sys.argv)<2 else sys.argv[2]); print(I.size)
