p="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src/faisceau_volant.py"
t=open(p,encoding="utf8").read(); n0=len(t)
def R(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:60]); t=t.replace(a,b)
R('''def dep(q): n = len(NOMS); return q[:3 * n].reshape(-1, 3), q[3 * n:3 * n + 3], np.r_[0, q[3 * n + 3:3 * n + 5]], q[3 * n + 5], q[3 * n + 6]''','''POSES = [(im, k) for im in IMS for k in (1, -1)]            # une pose par photo et par volant ; recul du volant gauche de D = 0
def dep(q): n = len(NOMS); return q[:3 * n].reshape(-1, 3), q[3 * n:3 * n + 6], np.r_[0, q[3 * n + 6:3 * n + 11]], q[3 * n + 11], q[3 * n + 12]''')
R('''im, k = O[c][:2]; i = IMS.index(im);''','''im, k = O[c][:2]; i = POSES.index((im, k));''')
R('''[(sl - SL) / np.radians(.5), (yt - YT) / .04]])''','''[(sl - SL) / np.radians(.5), (yt - YT) / .04], [(ph[2 * i] - ph[2 * i + 1]) / .02 for i in range(3)], [(s[2 * i] - s[2 * i + 1]) / .15 for i in range(3)]])''')
R('''np.r_[P0.ravel(), 0, 0, 0, 0, 0, SL, YT], x_scale=np.r_[np.full(P0.size, .1), [.05] * 3, .1, .1, .01, .02]''','''np.r_[P0.ravel(), np.zeros(11), SL, YT], x_scale=np.r_[np.full(P0.size, .1), [.05] * 6, [.1] * 5, .01, .02]''')
R('''print("cout %.1f ; roulis D %.2f E %.2f A %.2f deg ; recul E %.2f A %.2f in ; pente %.2f deg ; y au trou %.3f" % (s.cost, *np.degrees(ph), sh[1], sh[2], np.degrees(sl), yt))''','''print("cout %.1f ; pente %.2f deg ; y au trou %.3f" % (s.cost, np.degrees(sl), yt), {"%s%+d" % POSES[i]: ("roulis %.2f deg" % np.degrees(ph[i]), "recul %.2f in" % sh[i]) for i in range(6)})''')
R('''roulis=dict(zip(IMS, ph.tolist())), recul=dict(zip(IMS, sh.tolist()))''','''roulis={"%s%+d" % k: v for k, v in zip(POSES, ph.tolist())}, recul={"%s%+d" % k: v for k, v in zip(POSES, sh.tolist())}''')
open(p,"w",encoding="utf8").write(t); print("ok",n0,len(t))
