import sys, json
A=sys.argv[sys.argv.index("--")+1:]; sys.path[:0]=[A[0],A[1]]; sys.dont_write_bytecode=True
import numpy as np, math, pieces_aile_saumon as Z
MM=1/25.4; d={}
for k,L in (("BORD",Z.VIS_BORD),("GLACE",Z.VIS_GLACE)):
    for i,(q,v) in enumerate(L): d["%s%d"%(k,i)]=np.asarray(Z.pt(np.array([q]),np.array([v])))[0].tolist()
for i,(x,y) in enumerate(((0,0),(137.2,0),(0,82.5),(137.2,82.5))): d["PHARE%d"%i]=(np.asarray(Z.M_PHARE)@np.r_[Z.mmf(x,y),0,1])[:3].tolist()
F=np.asarray(Z.FEN); d["FEN"]=np.asarray(Z.pt(F[:,0],F[:,1])).tolist(); d["M_PHARE"]=np.asarray(Z.M_PHARE).tolist(); d["R_FEU"]=np.asarray(Z.R_FEU).tolist(); d["O_FEU"]=np.asarray(Z.O_FEU).tolist()
json.dump(d,open(A[2],"w")); print("RES",{k:np.round(v,2).tolist() for k,v in d.items() if k not in ("FEN",)})
