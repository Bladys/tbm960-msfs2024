import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from vol960 import *
p = np.array(json.load(open("cam_vol960.json"))); R = Ro.from_rotvec(p[:3]).as_matrix(); O = p[3:6]
def ray(m): d = R.T @ np.array([(m[0]-p[7])/p[6], (m[1]-p[8])/p[6], 1.0]); return d/np.linalg.norm(d)
def ventre(m, dy=0.0):
    d = ray(m); f = lambda t: (O+t*d)[1] - (yp((O+t*d)[0], (O+t*d)[2]) + dy); T = np.linspace(300, 900, 1201); v = [f(t) for t in T]
    for i in range(1200):
        if v[i] < 0 <= v[i+1]:
            a, b = T[i], T[i+1]
            for _ in range(40): c = (a+b)/2; a, b = (c, b) if f(c) < 0 else (a, c)
            return O + a*d
def plan(m, axe, val): d = ray(m); return O + (val-O[axe])/d[axe]*d
if __name__ == "__main__":
    print("position", O, "direction vers le train", (np.array([0,-25,-65.])-O)/np.linalg.norm(np.array([0,-25,-65.])-O))
    for n, m in dict(ch1=(1035,760), ch2=(1083,778), ch3=(1100,786), ch4=(1145,799), ch5=(1168,808), A=(1098,813), B=(1127,812.5), C=(1160,810), D=(1183,811), E=(1183,828), F=(1208,825), G=(1152,831), Hh=(1120,831), ovale_g=(1130,786), ovale_d=(1162,786), ovale_h=(1146,781), ovale_b=(1146,791), ligne_d1=(1040,793), ligne_d2=(1098,814), bas_silh=(1160,850)).items():
        r = [ventre(m, q) for q in (0, -.5)]; print("%-9s %s   0: %s   -0,5: %s" % (n, m, *(("-" if v is None else v) for v in r)))
