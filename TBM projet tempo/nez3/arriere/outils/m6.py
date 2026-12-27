import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils')
from cam import *
from m5 import pt
print('\n=====')
print('rebord avant haut', tri({'877': (878, 611), '874': (1041, 749)})); print('rebord avant bas', tri({'877': (873, 635), '874': (1040, 762)}))
for q in ((465, 905), (522, 920), (561, 928), (599, 934)): print('bande basse haut 877', pt('877', q, 1).round(2))
for q in ((465, 916.5), (522, 938.5)): print('bande basse bas 877', pt('877', q, 0).round(2))
for n, L in {'aretes av haut': {'877': (347, 583), '854': (462, 565), '906': (941, 672), '874': (690, 706)}, 'arete avant bas': {'854': (476, 800), '906': (946, 935)}}.items(): print(n, tri(L))
# cercles de la sortie dans quatre vues : bouche et bride
o = Image.new('RGB', (1840, 1400), 'white'); d0 = 0
for i, n in enumerate(('877', '854', '906', '874')):
    c = proj(n, (22.9, -.3, -62.5))[0, :2]; k = 9.0; r = 50 if n != '854' else 45; b = (c[0] - r, c[1] - r * .75, c[0] + r, c[1] + r * .75); im = photo(n, *b, k); d = ImageDraw.Draw(im)
    for (x, y, a), R, col in (((22.70 + .85, -.28, -62.5), .55, (255, 0, 0)), ((22.74, -.28, -62.5), .86, (0, 255, 255)), ((22.80, -.28, -62.5), .60, (255, 255, 0))):
        t = np.linspace(0, 2 * np.pi, 73); P = np.stack([np.full(73, x), y + R * np.sin(t), a + R * np.cos(t)], 1); u = (proj(n, P)[:, :2] - b[:2]) * k; d.line([tuple(q) for q in u], fill=col, width=2)
    o.paste(im.resize((915, 690)), ((i % 2) * 920, (i // 2) * 700))
o.save(D + '/img/sortie.png')
