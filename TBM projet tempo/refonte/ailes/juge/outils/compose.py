import json, sys
from PIL import Image, ImageDraw, ImageFont
T = 'H:/TBM 980/TBM 960/TBM projet tempo'; J = T + '/refonte/ailes/juge/'
d = json.load(open(J + 'outils/photos_juge.json', encoding='utf8'))
for n in (sys.argv[1:] or d['vues']):
    v = d['vues'][n]; p = Image.open(T + '/fuselage/pointage/photos/%s.jpg' % v['photo']).convert('RGB').crop((v['x0'], v['y0'], v['x0'] + v['w'], v['y0'] + v['h']))
    r = Image.open(J + 'images/r_%s.png' % n).convert('RGB'); W = 1600; p = p.resize((W, round(W * p.height / p.width)), Image.LANCZOS); r = r.resize((W, p.height), Image.LANCZOS)
    S = Image.new('RGB', (W, 2 * p.height + 30), 'white'); S.paste(p, (0, 0)); S.paste(r, (0, p.height + 30)); ImageDraw.Draw(S).text((8, p.height + 6), 'en haut : photo du vrai ; en bas : notre modele', fill='black', font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 18))
    S.save(J + 'images/cote_%s.jpg' % n, quality=90); print('cote_%s.jpg' % n)
