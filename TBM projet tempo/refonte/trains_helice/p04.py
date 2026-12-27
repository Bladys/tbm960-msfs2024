from pbr import *
t = tex("TBM960_AILE_ETIQUETTES_ALBD.png"); h, w = t.shape[:2]; L = []
for n, (u0, v0, u1, v1) in dict(pression=(.0034, .4365, .3028, .5528), jante=(.0034, .7148, .3863, .7872), petite=(.3066, .4365, .4522, .5147), verin=(.4604, .0034, .8331, .1958), coulisse=(.6621, .2797, .8458, .3990), bas=(.4560, .4365, .8140, .5132)).items():
    z = t[int(v0 * h):int(v1 * h) + 1, int(u0 * w):int(u1 * w) + 1].astype(float); a = z[..., 3:] / 255; L.append(Image.fromarray((z[..., :3] * a + np.array((200, 215, 200)) * (1 - a)).astype(np.uint8)))
W = max(i.size[0] for i in L); o = Image.new("RGB", (W * 2 + 10, sum(max(L[k].size[1], L[k + 1].size[1]) + 10 for k in (0, 2, 4))), (255, 0, 255)); y = 0
for k in (0, 2, 4): o.paste(L[k], (0, y)); o.paste(L[k + 1], (W + 10, y)); y += max(L[k].size[1], L[k + 1].size[1]) + 10
o.save(MOI + "travail/p04_etiq.png"); print(o.size, w, h)
S = charge_pbr(["TRAIN_GAUCHE"], dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=.95)))
rp(S, regarde((1.45, -.74, -3.75), (1.882, -.756, -4.089), .10), 1000, 800, MOI + "travail/p04_pression.png", soleil=(-.6, .6, .7))
rp(S, regarde((1.45, -1.12, -3.85), (1.92, -1.22, -4.15), .16), 1000, 800, MOI + "travail/p04_jante.png", soleil=(-.6, .6, .3))
