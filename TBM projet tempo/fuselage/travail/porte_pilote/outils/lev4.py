from lev3 import *
f = lambda P: "(%.2f %.2f %.2f)" % tuple(P)
cst = lambda v: (lambda a: np.full(np.shape(a), v))
print("arete avant du corps epais n330, x 20.5 / 20.8 / 21.1")
for x0 in (20.5, 20.8, 21.1): print(x0, *[f(surx(r330, p, cst(x0))) for p in [(135, 1025), (150, 1100), (160, 1200), (172, 1290), (190, 1400), (212, 1510)]])
print("camera n330", r330((400, 750))[0], "980", r980((400, 750))[0], "hls", rhc((400, 750))[0])
print("vent projete", p330(np.array([[22, 5.6, -119.3.__float__()]])), p980(np.array([[22, 5.6, -119.3]])), phc(np.array([[22, 5.6, -119.3]])))
# normale de la bouche : perpendiculaire au rayon de n330 (vue par la tranche), grand axe et petit axe de l'ellipse dans t980 et hls
_n = lambda v: np.asarray(v, float) / np.linalg.norm(v)
c = np.array([22.0, 5.6, -119.3])
def ell(n, pj, R=1.0):
    n = _n(n); u = _n(np.cross(n, [0, 1.0, 0])); v = np.cross(n, u); t = np.linspace(0, 2 * np.pi, 73); P = c + R * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v); q = pj(P); b = q.min(0), q.max(0); return np.round(np.r_[b[0], b[1] - b[0]], 0)
for n in ([-.45, .10, -.88], [-.6, .1, -.8], [-.3, .1, -.95], [-.45, .3, -.85], [-.6, .3, -.75], [-.7, .2, -.7], [-.8, .2, -.55]):
    print(n, "n330", ell(n, p330), "980", ell(n, p980), "hls", ell(n, phc))
print("gap n330 : x 20.6 / 22", *[f(surx(r330, p, cst(v))) for v in (20.6, 22.0) for p in [(445, 690), (425, 830), (395, 975)]])
print("panneau avant : bord bas de la rainure, coin", *[f(surx(r330, p, cst(v))) for v in (20.8, 22.0) for p in [(410, 900), (520, 880), (395, 975), (530, 950), (500, 660)]])
print("ouverture renfoncement x 20.9..", *[f(surx(r330, p, cst(v))) for v in (20.8, 22.0) for p in [(455, 985), (475, 1060), (490, 1120), (490, 1150), (350, 1172), (210, 1190)]])
print("plaque x 23", *[f(surx(r330, p, cst(v))) for v in (22.5, 23.5) for p in [(290, 1085), (465, 1055), (305, 1150), (490, 1110), (235, 1090), (250, 1170)]])
