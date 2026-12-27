import numpy as np, importlib.util, io, contextlib
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
def load(n):
    s=importlib.util.spec_from_file_location(n,n+".py"); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
A=load("ba_gx"); B=load("ba_gr")
def tri(ua,ub):
    M=np.zeros((3,3)); v=np.zeros(3); R=[]
    for c,u in ((A,ua),(B,ub)):
        P,d=c.ray(u); d=d/np.linalg.norm(d); N=np.eye(3)-np.outer(d,d); M+=N; v+=N@P; R.append((P,d))
    X=np.linalg.solve(M,v); return X,max(float(np.linalg.norm(np.cross(X-P,d))) for P,d in R)*1000
def t(n,ua,ub): X,e=tri(ua,ub); print("   %-26s arm %.3f |y| %.3f z %.3f  (miss %.0f mm)"%(n,*X,e)); return X
if __name__=="__main__":
    print("check on known points"); t("exit front",(1044.9,235),(811.5,320)); t("static port",(544.7,270),(110.5,428.5)); t("yellow placard centre",(560.3,247),(157,381.7))
    print("rail on the fuselage side: fastener bumps")
    for n,a,b in (("1",(1067.2,376),(838.5,454.5)),("2",(1100.4,378.3),(858,451.5)),("3",(1135.5,380.3),(876.5,447.5)),("4",(1169,382.8),(893,444)),("5",(1204.5,386.3),(910.5,442.5))): t(n,a,b)
    print("rear strip"); t("top front corner",(1037,367.3),(818.5,451.5)); t("low front corner at wing",(1035,406),(831,488.5))
    for n,a,b in (("screw 1",(1032,374.7),(817,459)),("2",(1003,375),(800,464)),("3",(977,375),(781.5,469)),("4",(951.5,374.2),(762.5,474)),("5",(941.3,374.7),(755,476)),("6",(911.5,374.9),(730.5,483)),("7",(882.5,376),(704,491.5)),("8",(855.2,378.4),(675.5,501)),("last?",(830.5,381.3),(613.5,524))): t(n,a,b)
    print("oxygen door"); t("lock",(894.5,403.5),(725.5,518.5)); t("placard centre",(895,398.2),(723.5,511.8)); t("front edge top",(909,386),(731,497)); t("front edge low",(906,408),(737.5,517))
    def curve(P,Q,name,lo=.50,hi=.85):
        P=np.array(P,float); f=PchipInterpolator(P[:,0],P[:,1]); print(name)
        for u in Q:
            def g(y):
                X=B.aty(u,y); q=A.proj(A.cam,X)[0]
                return q[1]-float(f(q[0])) if P[0,0]<=q[0]<=P[-1,0] else np.nan
            ys=np.linspace(lo,hi,141); v=[g(y) for y in ys]
            for i in range(140):
                if np.isfinite(v[i]) and np.isfinite(v[i+1]) and v[i]*v[i+1]<0: y=brentq(g,ys[i],ys[i+1]); print("   %-14s arm %.3f |y| %.3f z %.3f"%(u,*B.aty(u,y)))
    curve([(1055,404.6),(1085,402.3),(1100,400.8),(1120,399),(1140,397.2),(1160,395.6),(1180,394.6),(1200,396.5),(1220,398.3),(1240,401.5),(1255,406.5),(1268,412)],[(838,478.5),(845,477),(852,475),(866,471),(880,467),(893,461.5),(902,456.5),(910,452.5)],"wing root rib, upper flange edge")
    curve([(825,373.6),(840,371),(865,369.5),(900,367.6),(945,366.6),(985,366.7),(1000,366.7),(1030,367)],[(810,453),(800,455),(780,459.5),(760,464),(740,469.5),(720,475),(700,481),(680,487.5),(660,494.5),(650,498)],"rear strip upper edge")
    curve([(1041,377),(1067,378.7),(1100,379.6),(1135,381.6),(1168,383.8),(1200,386.5),(1215,388)],[(825,459),(845,456),(865,452.5),(885,448),(905,444.7)],"rail line")
    curve([(1238,388),(1252,392),(1265,397),(1278.5,403.5),(1288,410),(1297,420)],[(926,440.8),(932,444.3),(937.5,447),(941,450)],"front curved rail")
