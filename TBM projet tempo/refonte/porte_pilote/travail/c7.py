exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
trous_()
for y in (.10,-.5,-1.5,-2.5,-3.1):
    o=[]
    for a in (-124.8,-124,-121,-120.4,-120.0,-119.7,-119.4):
        x=np.linspace(21,24.4,341); g=f_bas(np.stack([x,np.full(341,y),np.full(341,a)],1)); k=np.nonzero(g<=0)[0]; e=np.nonzero((g[:-1]>0)&(g[1:]<=0))[0]; o.append("%.2f"%x[e[-1]+1] if len(e) else "-")
    print("y %.1f fond x (a -124.8 .. -119.4)"%y,o)
