"""trois jeux + origine : reponses, capture d'altitude, reprise des ecarts de v5 et v6"""
from boucle import *
from choix import CAS, entre
J = {'origine': ((1, .01, 2), (1, .001, 1), 2., 1.), 'doux': ((1.5, .2, 3), (1.5, .2, 1), 2., 1.), 'conseille': ((2, .5, 4), (2, .5, 1), 2., 1.), 'ferme': ((3, 1, 6), (3, 1, 1), 2., 1.)}
def alt(pid, vs, v, z, T=90, I0=0., raf=0., kt=1., vm=2., am=1., tau=1.77):
    """montee a vs, capture (ecart <= vs/6) puis maintien du G3000 : +-10 ft morts, 100 a 500 ft/min"""
    s = np.sqrt((1 - 6.8756e-6 * z) ** 4.2559); W = v / s * 101.27; st = dict(z=-abs(vs) / 6 * 1.6, m=0, f0=0., d0=1.); H = []
    def ordre(t, th, a):
        g = th - a; vz = W * np.sin(np.radians(g)); st['z'] += vz * h / 60; e = st['z']; H.append(e)
        if st['m'] == 0 and abs(e) <= abs(vz) / 6: st.update(m=1, f0=g, d0=abs(e))
        if st['m'] == 1 and abs(e) <= 20: st['m'] = 2
        if st['m'] == 0: return np.degrees(np.arcsin(vs / W)) + a
        if st['m'] == 1: return st['f0'] * -e / st['d0'] + a
        c = min(500, max(100, 10 * abs(e))) * (abs(e) > 10); return np.degrees(np.arcsin(-np.sign(e) * c / W)) + a
    R = vol_p(pid, ordre, T, v, z, th0=np.degrees(np.arcsin(vs / W)), I0=I0, raf=raf, kt=kt, vm=vm, am=am, tau=tau); H = np.array(H); k = np.nonzero(H > -20)[0]
    return H.max(), (abs(H[-int(30 / h):]).max()), H, R
if __name__ == '__main__':
    for n, (pp, rr, vm, am) in J.items():
        print('=====', n, 'pitchPID', pp, 'rollPID', rr)
        for nom, o, t0, i0 in (('assiette 7,7 -> 0, compensateur decale (v6)', 0., 7.7, 2.5), ('assiette 0 -> 5', 5., 0., 0.), ('assiette 0 -> 2', 2., 0., 0.)):
            print('  %-46s' % nom, ' '.join('%4.1fs +%.1f' % (entre(R, o, .5), max(0, (np.sign(o - t0) * (R[:, 2] - o)).max())) for v, a in CAS for R in [vol_p(pp, o, 30, v, a, th0=t0, I0=i0, vm=vm, am=am)]))
        for nom, o, p0, b in (('inclinaison 0 -> 25', 25., 0., 0.), ('inclinaison 36 -> 25, besoin decale 0,026 (v5)', 25., 36., -.026), ('inclinaison -25 -> 25', 25., -25., 0.)):
            print('  %-46s' % nom, ' '.join('%4.1fs +%.1f' % (entre(R, o, 1), max(0, (np.sign(o - p0) * (R[:, 2] - o)).max())) for v, a in CAS for R in [vol_r(rr, o, 40, v, a, ph0=p0, besoin=b)]), ' taux a mi course %.1f' % abs(np.interp(4, *(lambda R: (R[:, 0], R[:, 3]))(vol_r(rr, o, 40, 160, 8000, ph0=p0, besoin=b)))))
        A = [alt(pp, w, v, a, I0=i, vm=vm, am=am) for v, a in CAS for w, i in ((1500, 0.), (1500, 1.), (800, 0.))]; B = [alt(pp, 1500, v, a, vm=vm, am=am, raf=.4, kt=kt, tau=ta) for v, a in CAS for kt in (.5, 2) for ta in (1., 2.5)]
        print('  altitude : depassement maxi %.0f ft, ecart maxi 60-90 s %.0f ft ; air agite et effet x0,5 a x2 : %.0f, %.0f ft' % (max(x[0] for x in A), max(x[1] for x in A), max(x[0] for x in B), max(x[1] for x in B)))
