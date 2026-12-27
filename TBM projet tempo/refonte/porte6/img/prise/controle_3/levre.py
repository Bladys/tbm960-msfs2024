exec(open("sec.py").read().split("def dessine")[0])
for x in (-35,-20,0,20,35):
    ss=coupe(Gm["v"],Gm["tv"],lc+x)
    pts=np.array([p for s in ss for p in s[:2] if 3<p[0]<45 and 10<p[1]<30]); cr=np.array([p for s in ss if s[2] in set(ic.tolist()) for p in s[:2]])
    nose=pts[pts[:,0].argmax()]; rim=cr[cr[:,0].argmax()]
    # longueur le long de la coupe entre le nez et le bord du creux
    seg=[s for s in ss if s[2] not in set(ic.tolist()) and 24<(s[0][0]+s[1][0])/2 and 12<(s[0][1]+s[1][1])/2<32 and (s[0][1]+s[1][1])/2>nose[1]]
    L_=sum(np.hypot(s[0][0]-s[1][0],s[0][1]-s[1][1]) for s in seg)
    top=pts[(pts[:,0]<30)&(pts[:,0]>18)&(pts[:,1]<rim[1]-4)]
    print("x %+d : bord libre w %.1f z %.1f ; bord du creux w %.1f z %.1f ; levre (le long de la peau) %.1f mm ; epaisseur dessus-creux %.1f mm ; replat du dessus w 18->30 : z %.1f..%.1f"%(x,nose[0],nose[1],rim[0],rim[1],L_,cr[:,1].min()-np.median(top[:,1]),top[:,1].min(),top[:,1].max()))
