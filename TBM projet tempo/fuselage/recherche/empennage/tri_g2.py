exec(open("tri_g.py",encoding="utf8").read().split('if __name__')[0])
print("last screw of the tail piece (p9_13) for assumed |y|");
for y in (.66,.62,.58,.54,.50): print("  ",y,np.round(B.aty((613.5,524),y),3))
print("trailing edge corner of the wing root (p9_13)");
for y in (.70,.73,.757,.78): print("  ",y,np.round(B.aty((768.5,535),y),3))
print("wing/fairing joint line up to the corner, |y| .74");
for u in ((831,488.5),(820,497),(810,505.5),(800,513.5),(790,520),(780,527),(768.5,535)): print("  ",u,np.round(B.aty(u,.74),3))
print("crease, lower boundary of the lit side face, |y| .70 .66 .62 ...")
for u,y in (((740,533.5),.71),((700,531.5),.69),((660,530),.66),((640,529),.64),((620,528),.62)): print("  ",u,y,np.round(B.aty(u,y),3))
print("rear edge of the oxygen door"); 
for u,y in (((709,501.5),.675),((714,526.5),.71)): print("  ",u,np.round(B.aty(u,y),3))
print("outer trace of the front strip on the wing upper skin (z from the root rib curve)")
Z=np.array([(4.343,1.075),(4.384,1.161),(4.423,1.192),(4.480,1.215),(4.545,1.235),(4.632,1.246),(4.721,1.250),(4.811,1.254),(4.902,1.244),(4.994,1.231),(5.088,1.216),(5.184,1.202),(5.257,1.190),(5.51,1.150)])
for u in ((872,484),(886,474),(901,464),(916,457)):
    y=.80
    for _ in range(60):
        q=B.aty(u,y); zt=np.interp(q[0],Z[:,0],Z[:,1])+.10*(y-.757)
        # move y so that z matches
        q2=B.aty(u,y+.01); dz=(q2[2]-q[2])/.01-.10
        y=y-(q[2]-zt)/dz*.7
    print("  ",u,"|y| %.3f arm %.3f z %.3f"%(y,q[0],q[2]))
print("dorsal line of the 850 (plane y=0) p9_13")
for u in ((0,88),(20,107),(40,125),(60,143),(80,162),(100,178),(110,185),(120,190),(130,194.5),(150,200),(180,206),(210,211.5),(240,217),(270,222),(300,227),(330,231)): q=B.aty(u,0.0); print("   arm %.3f z %.3f"%(q[0],q[2]))
print("whip: tip and foot"); 
for u in ((232.5,174.5),(292,264)): print("  ",np.round(B.aty(u,.22),3))
print("fillet lower edge screws (p9_13), |y| .13 .. .2")
for u in ((167.5,267.5),(207,265),(244.5,262.5),(281,260.5),(315.5,258.7)): print("  ",np.round(B.aty(u,.15),3))
