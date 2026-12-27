exec(open("poi_tg.py",encoding="utf8").read().split('print("predictions')[0])
print("grey bands (edges at a given height)")
for n,u,z in (("band A left",(474,600),None),("band A right",(487,600),None),("band A left low",(477,640),None),("band A right low",(489,640),None),("band B left",(602,600),None),("band B right",(615,600),None),("band B top left",(611.5,495),None),("band B top right",(618.5,495),None),("band C left",(681,600),None),("band C right",(693,600),None),("band D left",(1029,530),None),("band D right",(1039,530),None),("band D left low",(1029,600),None),("band D right low",(1040,600),None)):
    y=.66
    for _ in range(20):
        q=B.aty(u,-y); a,zz=q[0],q[2]
        y=yz(zz) if a<6.5 else np.interp(a,[6.9,7.5,8.0,8.1,8.5],[.655,.58,.515,.50,.445])*yz(zz)/.677
    print("  %-18s arm %.3f z %.3f |y| %.3f"%(n,q[0],q[2],y))
