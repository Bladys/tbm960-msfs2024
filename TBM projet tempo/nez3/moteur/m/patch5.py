import io
D='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/moteur/src/'
def f(n,subs):
    s=io.open(D+n,encoding='utf-8',newline='').read()
    for a,b in subs: assert s.count(a)==1,(n,s.count(a),a[:100]); s=s.replace(a,b)
    io.open(D+n,'w',encoding='utf-8',newline='').write(s); print(n,len(subs))
f('pieces_moteur.py',[
('b = np.array([(1.12, 1.9, z), (1.12, -2.35, z)] + [(*polaire(1.12, -a) + np.array([0, -2.35]), z) for a in range(15, 166, 15)] + [(-1.12, -2.35, z), (-1.12, -1.7, z)])',
 'b = np.array([(1.18, 1.9, z), (1.18, -2.43, z)] + [(*polaire(1.18, -a) + np.array([0, -2.43]), z) for a in range(15, 166, 15)] + [(-1.18, -2.43, z), (-1.18, -1.7, z)])'),
('bloc(rect(3.10, 6.9, 1.10, .41), 8.42, z, .06, f).T(M)','bloc(rect(3.16, 7.3, 1.10, .40, -.20), 7.5, z, .06, f).T(M)'),
('coude([(1.40, 1.9, z), (1.40, -3.05, z), (1.76, -3.05, z), (1.76, 1.9, z)], .17)','coude([(1.48, 1.9, z), (1.48, -3.05, z), (1.84, -3.05, z), (1.84, 1.9, z)], .17)'),
('pe(6.78, -7.42, 24.6), pe(6.78, -7.45, 37.6), pe(6.35, -7.12, 42.6)','pe(6.95, -7.62, 24.9), pe(6.95, -7.62, 37.6), pe(6.35, -7.12, 42.6)'),
('b = [pe(6.7, -5.9, 25.7), pe(7.75, -6.55, 27.0), pe(7.8, -6.65, 37.6)','b = [pe(6.7, -5.9, 25.7), pe(7.9, -6.70, 27.0), pe(7.95, -6.75, 37.6)'),
('manchette((6.78, -7.45), .40) + manchette((7.8, -6.65), .30)','manchette((6.95, -7.62), .40) + manchette((7.95, -6.75), .30)'),
('pol(9.75, 137, 33.0), pol(9.62, 138, 31.0), pol(9.75, 141, 29.9), pe(-8.1, 5.6, i - .4), pe(-8.45, 4.2, i - 1.2)], .15, .8, 10, "inox_poli")','pol(9.78, 137, 33.0), pol(9.95, 138, 31.2), pol(10.15, 141, i + 1.05), pol(10.18, 145, i - .15), pol(9.95, 150.5, i - 1.0), pol(9.15, 153, i - 1.3)], .15, .6, 10, "inox_poli")'),
('for th, R, r in ((262, 9.55, .15), (268, 9.75, .19), (275, 9.6, .15)):','for th, R, r in ((262, 9.70, .15), (268, 9.75, .19), (275, 9.70, .15)):'),
('((27.0, 9.95, 10.15), (42.6, 9.36, 9.36)','((27.0, 10.10, 10.15), (42.6, 9.36, 9.36)'),
('(-3.7, -10.05), (-1.4, -10.35), (.9, -10.15), (3.0, -9.75), (5.2, -9.55)','(-3.7, -10.05), (-1.4, -10.50), (.9, -10.45), (3.0, -9.95), (5.2, -9.55)'),
('N = np.where(corps, R + (np.maximum(flanc, R) - R) * u[:, 0]**2, R)','N = np.where(corps, R + (np.maximum(flanc, R) - R) * u[:, 0]**2 * np.where(u[:, 0] > 0, 1, .55), R)      # a droite, la place du capteur de couple'),
('+ couronne(ecrou(.17, tige_=.10, n=8), nb, e, r_b, 3) + couronne(ecrou(.17, tige_=t_ar','+ couronne(ecrou(.17, tige_=max(t_ar, .04), n=8), nb, e, r_b, 3) + couronne(ecrou(.17, tige_=t_ar'),
])
