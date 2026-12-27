import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils')
from cam import *
k = 9.0 * 915 / 900
def o_(n): c = proj(n, (22.9, -.3, -62.5))[0, :2]; r = 50 if n != '854' else 45; return np.array([c[0] - r, c[1] - r * .75]), (9.0 * 915 / 900 if n != '854' else 9.0 * 915 / 810)
def px(n, u): b, kk = o_(n); return b + np.array(u) / kk
Mo = {'877': (291, 366), '854': (293, 357), '906': (318, 412), '874': (295, 372)}; Br = {'854': (470, 345), '906': (460, 400), '874': (465, 355)}
m, e = tri({n: px(n, u) for n, u in Mo.items()}); b, e2 = tri({n: px(n, u) for n, u in Br.items()}); print('bouche', m.round(2), e, 'bride', b.round(2), e2)
for sub in (('854', '874'), ('877', '854', '874')):
    m2, e3 = tri({n: px(n, Mo[n]) for n in sub}); print(sub, m2.round(2), e3)
b2, e3 = tri({n: px(n, Br[n]) for n in ('854', '874')}); print('bride 854 874', b2.round(2), e3)
for n in Mo:
    Z = proj(n, m)[0, 2]; kk = o_(n)[1]; print(n, 'px/in', CAM[n]['f'] / Z)
print('R bouche 877', 492 / 2 / o_('877')[1] / (CAM['877']['f'] / proj('877', m)[0, 2]), '854', (535 - 180) / 2 / o_('854')[1] / (CAM['854']['f'] / proj('854', m)[0, 2]), '906', (1280 - 945) / 2 / o_('906')[1] / (CAM['906']['f'] / proj('906', m)[0, 2]), '874', (1240 - 905) / 2 / o_('874')[1] / (CAM['874']['f'] / proj('874', m)[0, 2]))
print('R bride 854', (605 - 85) / 2 / o_('854')[1] / (CAM['854']['f'] / proj('854', b)[0, 2]), '906', (1365 - 835) / 2 / o_('906')[1] / (CAM['906']['f'] / proj('906', b)[0, 2]), '874', (1310 - 800) / 2 / o_('874')[1] / (CAM['874']['f'] / proj('874', b)[0, 2]))
