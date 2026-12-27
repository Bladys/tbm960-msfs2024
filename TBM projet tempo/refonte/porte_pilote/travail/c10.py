exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
trous_()
def fond(y,a):
    x=np.linspace(23,24.6,161); g=f_bas(np.stack([x,np.full(161,y),np.full(161,a)],1),1); i=np.nonzero(g<=0)[0]; return x[i[0]] if len(i) else 99
print("x_fond",x_fond(-124.8))
for R in (.88,1.1,1.35,1.6):
    print(R,[(t,round(float(fond(6.10+R*np.sin(t*RAD),-124.80+R*np.cos(t*RAD))),3)) for t in range(-10,171,20)])
