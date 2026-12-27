"""Rough proportions of the nose gear from the TBM 980 POH figure 7.4.4 (isometric line art).

Points are in the frame of the enlarged picture (24 px per PDF point).
Isometric image axes: forward = s(-cos30, sin30), left = s(cos30, sin30), down = s(0, 1), s = 0.8165 S.
A circle normal to the lateral axis is an ellipse: major axis = S*D along (0.5, -0.866), ratio 0.577.
"""
import math

import numpy as np

C30, S30 = math.cos(math.radians(30)), 0.5
U = np.array([S30, -C30])   # major axis direction of a circle normal to the lateral axis
V = np.array([C30, S30])    # minor axis direction = projected lateral axis


def bez(p, n=9):
    p = [np.array(q, float) for q in p]
    out = []
    for t in np.linspace(0, 1, n):
        out.append((1-t)**3*p[0] + 3*(1-t)**2*t*p[1] + 3*(1-t)*t*t*p[2] + t**3*p[3])
    return out


def fit(points, free_ratio=True):
    """least squares ellipse with axes along U and V: ((q-c).U/a)^2 + ((q-c).V/b)^2 = 1"""
    q = np.array(points)
    x, y = q @ U, q @ V
    # A x^2 + B x + C y^2 + E y = 1  (generic, axis aligned in the U,V frame)
    M = np.column_stack([x*x, x, y*y, y])
    A, B, C, E = np.linalg.lstsq(M, np.ones(len(x)), rcond=None)[0]
    x0, y0 = -B/(2*A), -E/(2*C)
    k = 1 + A*x0*x0 + C*y0*y0
    a, b = math.sqrt(k/A), math.sqrt(k/C)
    c = x0*U + y0*V
    return c, a, b


near = bez([(327, 1361), (385, 1391), (477, 1335), (532, 1236)]) + bez([(532, 1236), (583, 1144), (585, 1045), (535, 1008)])
far = bez([(378, 961), (299, 990), (225, 1093), (211, 1191)]) + bez([(211, 1191), (204, 1247), (218, 1292), (249, 1312)])
rim = bez([(465, 1067), (420, 1069), (368, 1121), (347, 1184)]) + bez([(347, 1184), (325, 1247), (344, 1297), (388, 1296)]) + bez([(388, 1296), (415, 1295), (447, 1275), (473, 1242)])
cn, an, bn = fit(near)
cf, af, bf = fit(far)
cr, ar, br = fit(rim)
for n, c, a, b in (("tyre near side", cn, an, bn), ("tyre far side", cf, af, bf), ("rim circle", cr, ar, br)):
    print(f"{n}: centre {c.round(1)} semi-major {a:.1f} semi-minor {b:.1f} ratio {b/a:.3f} (isometric 0.577)")
S_D = an + af                       # S * D, mean of both sides
s_unit = 0.8165                     # image length of a unit axis vector, in S
wheel = (cn + cf)/2
print("wheel centre (mid plane)", wheel.round(1), " S*D =", round(S_D, 1))
w = np.linalg.norm(cn - cf)/s_unit/S_D
print("silhouette width of the tyre / D =", round(w, 3), "(real 125.7/360.7 = 0.348 max section)")


def solve(delta, lateral=0.0):
    """image displacement -> (forward, down) in wheel diameters for a given lateral part (in D)"""
    d = np.array(delta, float)/(s_unit*S_D) - lateral*np.array([C30, S30])
    f = -d[0]/C30
    return f, d[1] - S30*f


# trunnion axis: ends of both bosses
right_end = np.array([(663+634)/2, (393+442)/2])          # aircraft left boss, outer end
left_end = np.array([(413+379)/2, (244+308)/2])           # aircraft right boss, outer end
print("trunnion axis slope", round(math.degrees(math.atan2(*(right_end-left_end)[::-1])), 1), "deg; half span/D",
      round(np.linalg.norm(right_end-left_end)/2/s_unit/S_D, 3))
mid = (right_end+left_end)/2
top = np.array([569, 266.])                                 # top of the leg barrel
foot = np.array([447, 900.])                                # collar at the foot of the sliding tube
f, d = solve(foot-top)
print(f"leg axis: rake {math.degrees(math.atan2(f, d)):.1f} deg (foot forward), top to collar {math.hypot(f, d):.2f} D")
# where the leg axis passes nearest to the trunnion axis (same lateral position assumed = centre plane)
t = np.linalg.solve(np.column_stack([foot-top, -(right_end-left_end)]), left_end-top)
x = top + t[0]*(foot-top)
print("leg axis crosses the trunnion line at", x.round(1), "fraction of the boss span", round(t[1], 2))
f, d = solve(wheel-x)
print(f"trunnion to axle: forward {f:.2f} D, down {d:.2f} D, length {math.hypot(f, d):.2f} D, angle {math.degrees(math.atan2(f, d)):.1f} deg")
D = 360.7
print(f"  with D = 360.7 mm: forward {f*D:.0f} mm, down {d*D:.0f} mm, length {math.hypot(f, d)*D:.0f} mm")
# lateral position of the wheel plane against the leg axis
f2, d2 = solve(wheel-foot)
print(f"collar to axle: forward {f2:.2f} D, down {d2:.2f} D")
