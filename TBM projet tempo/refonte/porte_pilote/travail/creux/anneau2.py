exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
M=P.trous_()["anneau"]; print("centre",M[:3,3].round(2),"axe",M[:3,2].round(2))
W=np.array([[22.04,-4.34,-138.81],[22.44,-4.19,-138.65],[22.2,-4.27,-138.7],[22.1,-4.2,-138.7],[21.9,-4.06,-138.6]]); q=(W-M[:3,3])@M[:3,:3]; print(np.c_[np.hypot(q[:,0],q[:,1]),q[:,2],np.degrees(np.arctan2(q[:,1],q[:,0]))].round(2))
import itertools
B=P.BOSSE_BAS; print("bosses",len(B))
sv=B[-1] if len(B) else None
for v in range(0,360,15):
    l=[]
    for rr in (1.40,1.46,1.52,1.56,1.62):
        z=np.arange(-1.2,.6,.01); X=M[:3,3]+rr*np.cos(v*RAD)*M[:3,0]+rr*np.sin(v*RAD)*M[:3,1]+z[:,None]*M[:3,2]
        f=f_bas(X); s=np.nonzero(f<0)[0]; l.append((z[s[-1]] if len(s) else 9, z[s[0]] if len(s) else 9))
    print(v,X[60].round(1),["%.2f/%.2f"%x for x in l])
