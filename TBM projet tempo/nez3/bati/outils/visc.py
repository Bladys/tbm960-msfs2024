from vue import *
def cone(n, u):
    o, d = ray(n, u); best = None
    for t in np.linspace(5, 90, 17001):
        q = o + t * d; s = -3.85 - q[2]; r = np.hypot(q[0], q[1])
        if 30.5 < s < 50 and r < np.interp(s, [30.5, 37.7, 49.3], [9.1, 12.2, 12.1]): return q[:2].round(2).tolist(), round(float(s), 2), round(float(np.degrees(np.arctan2(q[1], q[0]))), 1)
print('vis laiton', cone('872', (549.5, 588)), cone('865', (355.5, 465)))
print(tri('vis laiton', {'872': (549.5, 588), '865': (355.5, 465)}))
