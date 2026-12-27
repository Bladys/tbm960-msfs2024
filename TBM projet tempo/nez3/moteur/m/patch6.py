import io
D='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/moteur/src/'
def f(n,subs):
    s=io.open(D+n,encoding='utf-8',newline='').read()
    for a,b in subs: assert s.count(a)==1,(n,s.count(a),a[:100]); s=s.replace(a,b)
    io.open(D+n,'w',encoding='utf-8',newline='').write(s); print(n,len(subs))
f('pieces_moteur.py',[
('(sphere de rayon 2,85 qui debouche a 2,8 in de l\'axe de la plaque)','(paraboloide d\'axe la plaque, qui debouche a 2,9 in de cet axe)'),
('b = u @ np.array([6.2 * c, .55]); d = b * b - (6.2**2 + .55**2 + (e - 5.95)**2 - 2.85**2); fond = np.where((b > 0) & corps, b - np.where(d > 0, 1, -1.5) * np.sqrt(abs(d)), 99.0); h',
 'g = 3.2 + .345 * ((e - 5.95)**2 + .3); b = u[:, 0] * c + .38 * u[:, 1]; d = b * b - 1.38 * u[:, 1]**2 * g; fond = np.where((u[:, 0] * c > 0) & (d > 0) & corps, 2 * g / np.maximum(b + np.sqrt(np.maximum(d, 0)), .05), 99.0); h'),
])
