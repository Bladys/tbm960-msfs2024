from mes import *
p=PC.ferrures_tirant(1); m=[]
for q in np.unique(np.round(p.v,4),axis=0):
    s=-3.85-q[2]; l=float(PC.abscisse(s,y=float(q[1]))); X=PC.pt(s,l,1,0); m.append(((q-X)@PC.normale(s,l,1),q))
m.sort(key=lambda a:-a[0]); print(os.path.basename(SRC),"hors de la peau (+) :",[(round(float(a),3),np.round(q,2).tolist()) for a,q in m[:4]])
