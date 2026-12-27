exec(open("angle.py",encoding="utf8").read().split("best=[]")[0])
for az,el in ((188,48),(200,35),(176,55)):
    z=np.array([math.sin(az*RAD)*math.cos(el*RAD),math.sin(el*RAD),math.cos(az*RAD)*math.cos(el*RAD)]); print(az,el,(o-10.5*(E.T@z)).round(2),"face",round(float(-z@W[:,2]),2))
