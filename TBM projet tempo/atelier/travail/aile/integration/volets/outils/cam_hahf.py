"""convertit camHAHF.npy (perspective faible de mecavolet) au format de volet/vue_calee.py ; ecrit dans le dossier de la zone"""
import numpy as np; from PIL import Image
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/"
c=np.load(W+"mecavolet/camHAHF.npy"); (az,el,ro,e,u,v,k),O=c[:7],c[7:]; w,h=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg").size
d=np.array([np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az)]); r=np.array([np.sin(az),0,-np.cos(az)]); up=np.cross(d,r); up=up if up[1]>0 else -up; c_,s=np.cos(ro),np.sin(ro); D=1e6/k
R=np.stack([c_*r-s*up, -(s*r+c_*up), -d]); print("det",np.linalg.det(R),"taille",w,h)
t=np.arccos((np.trace(R)-1)/2); a=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*np.sin(t)); f=e*D
np.savez(W+"integration/volets/cam_hahf.npz",c=np.r_[(O+d*D)/25.4,a*t,np.log(f),u-w/2,v-h/2,0.0]); print("w=%d h=%d f=%.0f dist=%.0f in"%(w,h,f,D/25.4))
