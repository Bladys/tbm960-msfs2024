from vue import *
O = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/bati/ph/'
def R(s): return float(np.interp(s, [30.5, 37.7, 49.3], [9.1, 12.2, 12.1]))
def trait(d, n, box, k, P, c, w=2):
    X = [((x - box[0]) * k, (y - box[1]) * k) for x, y in pr(n, np.array(P))[:, :2]]; d.line(X, fill=c, width=w)
def cone(n, box, k, nom):
    a = zoom(n, *box, k, True); d = ImageDraw.Draw(a); f = ImageFont.load_default(12)
    for s, c in ((30.5, (255, 0, 255)), (34, (255, 160, 0)), (37.7, (255, 255, 0)), (43.1, (0, 255, 255)), (49.3, (0, 255, 0))):
        r = R(s); trait(d, n, box, k, [(r * np.cos(t), r * np.sin(t), -3.85 - s) for t in np.radians(np.arange(-60, 100, 4))], c)
    for y in (8, 6, 4, 2, 0, -2, -4, -6, -8):
        P = [((R(s) ** 2 - y * y) ** .5, y, -3.85 - s) for s in np.linspace(30.5, 49.3, 12)]; trait(d, n, box, k, P, (255, 255, 255), 1); q = pr(n, np.array(P))[3]; d.text(((q[0] - box[0]) * k, (q[1] - box[1]) * k), '%g' % y, fill=(255, 0, 0), font=f)
    a.save(O + nom, quality=90); return a.size
print(cone('906', (560, 360, 960, 760), 2.4, 'co906.jpg'), cone('877', (0, 240, 480, 720), 2.0, 'co877.jpg'), cone('854', (200, 360, 640, 800), 2.2, 'co854.jpg'), cone('873', (120, 440, 560, 880), 2.2, 'co873.jpg'))
I = [Image.open(O + n) for n in ('co906.jpg', 'co877.jpg', 'co854.jpg', 'co873.jpg')]; o = Image.new('RGB', (1940, 1940), 'white')
for k, i in enumerate(I): o.paste(i, ((k % 2) * 972, (k // 2) * 972))
o.save(O + 'CO.jpg', quality=88)
