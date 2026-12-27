import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, cam
for nom,f,W,H in (('p1','p1_cam1.npy',1645,721),('p2','p2_cam3.npy',1364,866),('p3','p3_cam1.npy',1085,1082)):
    p=np.load('mesure_sol/'+f)
    P=np.array([[76.26,-53.66,-161.08],[-76.26,-53.66,-161.08],[-76.26,-46.2,-161.08],[0,-54.3,-46.2],[95,-53.6,-161],[68,-53.6,-150]],float)
    print(nom,np.round(cam.projette(p,P),1).tolist(),'profondeur',np.round(cam.profondeur(p,P),1).tolist())
