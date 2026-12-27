from m_cam import *
x=np.array(json.load(open(W+"travail/trappes/cam3l.json"))); C=json.load(open(W+"cameras.json")); ph=VUES[V]["photo"]; C[ph]["R"]=(Rv(np.radians(x[:3]))@R0).tolist(); C[ph]["t"]=(t0+x[3:6]).tolist(); C[ph]["f"]=float(f0*(1+x[6])); json.dump(C,open(W+"travail/trappes/cameras_moi.json","w")); print("camera ecrite",x[7:])
