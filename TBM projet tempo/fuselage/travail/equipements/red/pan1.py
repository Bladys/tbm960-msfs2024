import sys, json; sys.path.insert(0,"."); from mesure import *; from scipy.interpolate import RectBivariateSpline; from scipy.optimize import least_squares
for k in ("a960c","a980c"): CAM[k]=json.load(open("cam_%s.json"%k))
# surface : fuselage jusqu'au joint, prolongee (S.point accepte a > -73 ? on borne)
_x,_a=np.linspace(-20,20,81),np.linspace(-99,-73.2,53); X,A=np.meshgrid(_x,_a,indexing="ij"); P=S.toit(X.ravel(),A.ravel()).reshape(81,53,3); sp=RectBivariateSpline(_x,_a,P[...,1])
P3=lambda x,a: np.stack([np.asarray(x,float),sp.ev(np.asarray(x,float),np.asarray(a,float)),np.asarray(a,float)],-1)
def inv(ph,uv,x0=-3,a0=-85):
    f=lambda q: (cam(ph,P3([q[0]],[q[1]]))[0][0]-np.array(uv)); r=least_squares(f,[x0,a0],bounds=([-20,-99],[20,-73.2])); return r.x[0],r.x[1],float(np.abs(r.fun).max())
if __name__=="__main__":
    for ph in ("a960c","a960"):
        print(ph)
        for n,uv in dict(disque=(2084.5,1789.3),f1_arriere=(2027,1826),f1_milieu=(1915,1861),f1_avant=(1803,1893),f2_arriere=(2117,1865),f2_milieu=(2008,1901),f2_avant=(1900,1936),joint_g=(1735,1877),joint_d1=(1935,1965),joint_d2=(1965,1990),joint_d3=(2010,2037)).items(): print("  %-12s x %.2f a %.2f (reste %.1f px)"%(n,*inv(ph,uv)))
