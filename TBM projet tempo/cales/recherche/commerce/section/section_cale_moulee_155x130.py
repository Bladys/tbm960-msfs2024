# Alternative : moulded 3-rib block 300 x 155 x 130 (Tarmac Equipements 30 cm), rib shape measured on the 2016 catalogue photo, scaled to the catalogue 155 x 130 ; mm
import numpy as np, json, os
H=os.path.dirname(os.path.abspath(__file__))
half=[(0,130),(5.5,129.6),(10.2,128.6),(13.6,126.8),(15.4,124.4),(16.0,121.8),(16.9,118.9),
(19.3,118.0),(21.4,116.6),(22.4,114.6),(22.9,111.6),(23.1,109.3),(23.5,107.0),(25.3,106.3),(27.7,105.1),(29.3,103.2),(30.1,100.4),(30.5,97.6),(31.2,93.6),
(33.2,92.8),(35.6,92.0),(36.6,90.2),(36.9,87.4),(35.6,85.6),(51.2,57.6),(53.2,57.2),(55.2,55.6),(56.8,52.8),(56.6,50.4),(56.3,48.6),(57.2,46.2),
(59.3,45.4),(61.5,44.0),(62.9,41.2),(63.0,38.8),(63.1,36.6),(63.9,34.2),(66.0,33.3),(68.6,32.2),(70.2,29.6),(70.1,27.0),(70.5,24.6),(72.0,21.4),
(74.2,20.4),(76.2,18.6),(77.0,15.6),(77.5,12.0),(77.3,9.2),(76.0,5.8),(73.6,2.9),(70.4,0.9),(67.0,0.0)]
for k in (4.2,3.2,2.2,1.2,0.35):
    c=14.*k; half+=[(c+2.8,0),(c+1.3,1.7),(c,2.0),(c-1.3,1.7),(c-2.8,0)]
half=np.array(half,float); half=half[half[:,0]>=0]; pol=np.vstack([half,half[::-1][:-1]*[-1,1]])
x1,z1=np.roll(pol[:,0],-1),np.roll(pol[:,1],-1); A=abs((pol[:,0]*z1-x1*pol[:,1]).sum()/2); an=A-np.pi*14**2; vol=an*300/1e6
print('points',len(pol),'W',np.ptp(pol[:,0]),'H',np.ptp(pol[:,1]),'area',round(A/100,1),'net',round(an/100,1),'volume',round(vol,2),'density at 3.9 kg',round(3.9/vol,2),'at 4.3',round(4.3/vol,2))
P={}
for nm,Rt,hw in (('main 18x5.5',223.5,190.5),('nose 5.00-5',177.8,160.0)):
    x,z=half.T; ins=np.abs(z-hw)<Rt; s=np.where(ins,np.sqrt(np.maximum(Rt*Rt-(z-hw)**2,0))+x,-1e9); i=int(s.argmax()); D=s[i]
    P[nm]=dict(centre_to_axle_mm=round(float(D),1),between_centres_mm=round(float(2*D),1),between_feet_mm=round(float(2*D-155),1),contact_height_mm=round(float(z[i]),1)); print(nm,P[nm])
json.dump(dict(units='mm',width=155,height=130,length=300,outline=pol.round(2).tolist(),hole=dict(x=0,z=48,dia=28),strip=dict(width=30,length=294,recess_top=[35.6,85.6],recess_bottom=[51.2,57.6]),spacing=P),open(H+'/section_cale_moulee_155x130.json','w'),indent=1)
np.savetxt(H+'/section_cale_moulee_155x130.csv',pol,fmt='%.2f',delimiter=',',header='x_mm,z_mm',comments='')
from PIL import Image,ImageDraw
K=8; I=Image.new('RGB',(155*K+160,130*K+160),'white'); dr=ImageDraw.Draw(I); T=lambda p:(80+(p[0]+77.5)*K,I.height-80-p[1]*K)
dr.polygon([T(p) for p in pol],fill=(48,48,48)); dr.ellipse([*T((-14,62)),*T((14,34))],fill='white')
for sg in (1,-1): dr.line([T((sg*35.9,85.3)),T((sg*51.2,57.9))],fill=(250,195,20),width=5)
I.save(H+'/section_cale_moulee_155x130.png'); print(I.size)
