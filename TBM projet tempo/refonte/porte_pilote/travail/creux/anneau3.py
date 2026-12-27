exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
import mouvement_fus as K2
M=P.trous_()["anneau"]; F=np.load("fer.npy"); q=(F-M[:3,3])@M[:3,:3]; r=np.hypot(q[:,0],q[:,1]); v=np.degrees(np.arctan2(q[:,1],q[:,0]))%360
for a in range(120,300,10):
    k=(v>=a)&(v<a+10)&(q[:,2]<.15)&(q[:,2]>-1.3)
    if k.any(): print(a,"rayon mini ferrure %.3f a z %.2f"%(r[k].min(),q[k][r[k].argmin(),2]))
for t in (0,.02,.04,.07,.1):
    G=np.linalg.inv(K2.etat(pilote=t)["PORTE_PILOTE"]); f=f_bas(F@G[:3,:3].T+G[:3,3]); print("ouvert %.2f champ mini %.3f"%(t,f.min()))
