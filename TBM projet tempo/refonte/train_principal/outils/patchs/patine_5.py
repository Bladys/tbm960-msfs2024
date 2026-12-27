# patine_aile.py : mailles du bruit en pouces (large le long du tube, fines autour), pour le trait du racleur
R = [
('''dy = y - yt - .030 * br(F, t, (2.2, .1, 2.2), 3, 479)''', '''dy = y - yt - .030 * br(F, t, (.45, 9.0, .45), 3, 479)'''),
('''np.clip(.42 + .38 * an + .55 * br(F, t, (3.5, .1, 3.5), 3, 480), 0, 1) * .80''', '''np.clip(.42 + .38 * an + .55 * br(F, t, (.30, 9.0, .30), 3, 480), 0, 1) * .80'''),
('''np.clip(1 - dy / (.10 + .30 * np.clip(br(F, t, (4.0, .05, 4.0), 2, 481) + .35, 0, 1)), 0, 1) * np.clip(1.5 * br(F, t, (11.0, .35, 11.0), 3, 482) + .25, 0, 1) * .62''', '''np.clip(1 - dy / (.10 + .30 * np.clip(br(F, t, (.22, 9.0, .22), 2, 481) + .35, 0, 1)), 0, 1) * np.clip(1.5 * br(F, t, (.075, 2.5, .075), 3, 482) + .25, 0, 1) * .62'''),
]
