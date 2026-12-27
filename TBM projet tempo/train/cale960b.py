import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from vol960 import *
p0 = np.array(json.load(open("cam_vol960.json")))
CH = np.array([(1035,760),(1083,778),(1100,786),(1145,799),(1168,808)], float); COIN = (1024,756.6)
Aa = np.linspace(-45, -84, 40)
def yv(x, a, k): return yp(x, a) - k*max(0, -55-a)
def xch(a, e): return 5.95 + e*(-45.05-a)/43
def residus(q, sig_pp=600):
    p, k, e, da, dx = q[:9], q[9], q[10], q[11], q[12]
    X = X3.copy()
    for i in range(1, len(X)): X[i,2] += da; X[i,0] += dx; X[i,1] -= k*max(0, -55-X[i,2])
    r = ((proj(p, X) - U)/W[:, None]).ravel(); c = proj(p, CER); r = np.r_[r, (c[:,0].max()-880.5)/1.5, (c[:,1].max()-594)/1.5, (c[:,1].min()-430)/1.5, (proj(p,[NAC])[0]-(1104,709))/5]
    r = np.r_[r, (proj(p, [(5.95, yv(5.95,-45.05,k), -45.05)])[0]-COIN)/2.5]
    H = proj(p, [(xch(a,e), yv(xch(a,e),a,k), a) for a in Aa])
    for m in CH:
        d = np.hypot(*(H-m).T); i = int(np.clip(d.argmin(), 1, len(H)-2)); t = H[i+1]-H[i-1]; n = np.array([-t[1], t[0]])/np.hypot(*t); r = np.r_[r, (n@(m-H[i]))/1.5]
    return np.r_[r, (p[7]-960)/sig_pp, (p[8]-540)/sig_pp, (k-.008)/.008, (e-.7)/.4, da/1.0, dx/.6]
S = {}
for sig in (300, 1200):
    s = least_squares(residus, np.r_[p0, .008, .7, 0, 0], x_scale=np.r_[.05,.05,.05,20,20,20,500,100,100,.005,.3,.5,.3], loss="soft_l1", max_nfev=600, args=(sig,)); S[sig] = s.x
    print("pp +-", sig, "cout %.2f" % s.cost, "camera", s.x[:9], "pente", s.x[9]*1000, "/1000  ecart charniere", s.x[10], "decalage ouies a, x", s.x[11:])
q = S[1200]; json.dump(list(q), open("cam_vol960b.json","w"))
p, k, e = q[:9], q[9], q[10]; R = Ro.from_rotvec(p[:3]).as_matrix(); O = p[3:6]
def ray(m): d = R.T @ np.array([(m[0]-p[7])/p[6], (m[1]-p[8])/p[6], 1.0]); return d/np.linalg.norm(d)
def sur(m, dy=0.0):
    d = ray(m); f = lambda t: (O+t*d)[1] - (yv(np.clip((O+t*d)[0],-16,16), (O+t*d)[2], k) + dy); D = np.linalg.norm(O-np.array([0,-25,-65.])); T = np.linspace(D-60, D+90, 601); v = [f(t) for t in T]
    for i in range(600):
        if v[i] < 0 <= v[i+1]:
            a, b = T[i], T[i+1]
            for _ in range(40): c = (a+b)/2; a, b = (c, b) if f(c) < 0 else (a, c)
            return O + a*d
if __name__ == "__main__":
    for (X,u,w), v in zip(PTS, proj(p, [(X[0]+q[12], X[1]-k*max(0,-55-X[2]-q[11]), X[2]+q[11]) for X,_,_ in PTS])): print(np.array(X), u, "ecart", v-np.array(u))
    c = proj(p, CER); print("cercle", c[:,0].max()-880.5, c[:,1].max()-594, c[:,1].min()-430)
    for n, m in dict(ch1=(1035,760), ch2=(1083,778), ch3=(1100,786), ch4=(1145,799), ch5=(1168,808), A=(1098,813), B=(1127,812.5), C=(1160,810), D=(1183,811), E=(1183,828), F=(1208,825), G=(1152,831), H=(1120,831), ligne_d1=(1040,793), ligne_d2=(1098,814), joint1=(1180,803), joint2=(1213,797)).items():
        print("%-9s %s" % (n, m), *(("   dy %.1f:" % dy) + ("-" if v is None else str(v)) for dy in (0, -.5, -1.0, -1.5) for v in [sur(m, dy)]))
