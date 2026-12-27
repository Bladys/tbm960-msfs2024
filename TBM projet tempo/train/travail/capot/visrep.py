from faisceau_b import *
v=np.load("faisceau_b.npy"); P,i=unpack(v); ca=cam(v[i:i+7],CA)
print("trou",np.round(P["trou"],2),"jl",np.round(P["jl"],3))
def pos(m): q=ca.peau(m,0,n=900); return None if q is None else [round(float(k),2) for k in q]
print("GAUCHE (image 12)")
for m in ((580,515),(545,567),(672,568),(740,533),(770,478),(850,430),(700,445),(615,642),(600,335),(760,330),(890,345)): print(m,pos(T12(*m)))
print("DROITE (image 11)")
for m in ((105,160),(108,184),(142,209),(352,233),(383,265),(293,302),(268,330),(205,348),(315,470),(300,585),(420,560),(395,515),(350,395)): print(m,pos(T11(*m)))
