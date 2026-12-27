# Cameras des photos dans le repere de l'avion H (x gauche, y haut, a vers le nez, pouces) : X_cam = R H + t, x_px = c + f X/Z, y vers le bas.
# H = k A Ry(lacet) J + b : J repere brut des photos, k = 0,985 (jante de 6,5 in), essieu statique a (a -46,3 ; y -47,6)
import json, math, numpy as np
import lit2 as L
K_=.985; TH=math.radians(14.6); c,s=math.cos(TH),math.sin(TH); A=np.array([[1,0,0],[0,c,s],[0,-s,c]]); b=np.array([0,-47.6-.29*K_*s,-46.3-.29*K_*c]); print("b",b)
out={}
for k,lacet in (("aopa",0.0),("aopaA",-1.5),("n961",0.0),("fhahf",0.0)):
    w=L.cam[k.replace("aopaA","aopa")]; R=L.Rot.from_rotvec(w[:3]).as_matrix(); t=w[3:6]+R@np.array([0,L.YA,0]); q=math.radians(lacet)
    Y=np.array([[math.cos(q),0,-math.sin(q)],[0,1,0],[math.sin(q),0,math.cos(q)]])      # tourne l'avion par rapport a la jambe, autour de l'axe vertical
    M=Y@A; Rh=R@M.T; th=K_*t-Rh@b if lacet==0 else K_*t-Rh@(b)                             # J = M^T (H-b)/k ; X = (R M^T)(H-b)+k t
    out[k]=dict(f=float(w[6]*1000),c=[float(x) for x in L.C[k.replace("aopaA","aopa")]],R=Rh.tolist(),t=th.tolist(),braquage=float(math.degrees(w[7])),compression=float(w[8]*K_))
    print(k,"position camera",np.round(-Rh.T@th,1),"f",round(w[6]*1000),"braquage %.2f"%math.degrees(w[7]),"compression %.2f"%(w[8]*K_))
json.dump(out,open("cameras.json","w"),indent=1)
V={"3l95vt":("aopa",900,1900,2300),"28kemb":("aopa",1250,2000,1500),"7b222a":("aopa",1350,2950,1150),"6prd11":("aopa",1450,3500,1000),"q49cpv":("aopa",1400,3850,1500),"ia07gt":("aopa",1300,4850,1600),
   "lksn93":("n961",4500,2330,420),"hx0frf":("n961",4050,2180,800),"ydy4d3":("fhahf",990,1830,330),"wg3kyn":("fhahf",1050,1700,600)}
json.dump({k:dict(photo=v[0],x0=v[1],y0=v[2],w=v[3],fichier="vues/%s.jpg"%k) for k,v in V.items()},open("vues.json","w"),indent=1)
