exec(open("poi_g06.py",encoding="utf8").read().split('print("direction')[0])
g=lambda x,y:(670+x/9.0909,400+y/9.0909)
print("door top line (left roof), z 2.387 and 2.42")
for n,p in (("front end",(950,1160)),("rear end",(1200,1700))):
    for z in (2.36,2.40,2.44): q=A.atz(g(*p),z); print("   %-10s z %.2f arm %.3f y %.3f"%(n,z,q[0],q[1]))
print("roof antennas, z 2.55 (top of the housings)")
for n,p in (("twin lobe centre",(925,535)),("twin lobe left lobe",(893,540)),("twin lobe right lobe",(960,520)),("square one",(1090,900)),("small round",(1252,1255)),("VHF foot front",(1312,1418)),("VHF foot rear",(1365,1485))):
    for z in (2.52,2.56): q=A.atz(g(*p),z); print("   %-20s z %.2f arm %.3f y %+.3f"%(n,z,q[0],q[1]))
f=lambda X,Y:(730+X/5,640+Y/5)
print("whip and right side"); 
for n,p,z in (("whip tip",(745,28),2.80),("whip foot",(700,2),2.47)): q=A.atz(f(*p),z); print("   %-14s arm %.3f y %+.3f"%(n,q[0],q[1]))
print("fin thickness from above: boot rear edge at the foot, fin left/right"); 
for n,p,z in (("boot rear left foot",(815,425),2.77),("boot rear top",(900,425),4.11),("fin/fillet shoulder",(735,185),2.87)): q=A.atz(f(*p),z); print("   %-20s arm %.3f y %+.3f"%(n,q[0],q[1]))
