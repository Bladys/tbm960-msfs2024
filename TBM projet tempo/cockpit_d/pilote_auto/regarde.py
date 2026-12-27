from donnees import *
np.set_printoptions(linewidth=220, precision=4, suppress=True)
d = lit('v6'); t = d['t']; print('dt', np.median(np.diff(t)), len(t))
th, q = liss(t, -d['PLANE PITCH DEGREES'], .4); tr = d['ELEVATOR TRIM POSITION']; fd = -d['AUTOPILOT FLIGHT DIRECTOR PITCH']
print('  t   assiette  q   ordre  trim  alpha  Vi  dtrim')
for a in np.arange(0, 27, .5):
    i = np.argmin(abs(t - a)); print('%5.1f %7.3f %7.3f %7.3f %7.4f %6.3f %6.1f' % (t[i], th[i], q[i], fd[i], tr[i], d['INCIDENCE ALPHA'][i], d['AIRSPEED INDICATED'][i]))
i = (t > 5.4) & (t < 7.4)
print(np.c_[t, -d['PLANE PITCH DEGREES'], fd, tr, d['INCIDENCE ALPHA']][i][::4])
