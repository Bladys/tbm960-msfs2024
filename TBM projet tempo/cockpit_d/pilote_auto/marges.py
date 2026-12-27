from jeux import *
print('origine, equilibre decale de 2,5 deg : altitude maxi au-dessus de la cible %.0f ft, ecart 60-90 s %.0f ft' % alt((1, .01, 2), 1500, 150, 6300, I0=2.5)[:2])
for n, (pp, rr, vm, am) in J.items():
    if n == 'origine': continue
    print(n, 'conseille meme cas :', [round(float(x)) for x in alt(pp, 1500, 150, 6300, I0=2.5, vm=vm, am=am)[:2]])
    for kt in (1, 2, 3, 4, 6, 8, 12):
        a = max(np.ptp(vol_p(pp, 5., 40, v, z, kt=kt, tau=ta, vm=vm, am=am)[-500:, 2]) for v, z in CAS for ta in (1., 1.77, 2.5)); b = max(np.ptp(vol_r(rr, 25., 40, v, z, kt=kt, tau=ta)[-500:, 2]) for v, z in CAS for ta in (.05, .48, 1.)); print('   effet x%d : oscillation restante tangage %.2f, roulis %.2f' % (kt, a, b))
