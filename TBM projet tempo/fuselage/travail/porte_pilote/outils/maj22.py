t = open("blocs/60_champs.py", encoding="utf8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
r('"poche": C._polygone([tuple(v) for v in chaikin(POCHE)])}', '"poche": C._polygone([tuple(v) for v in chaikin(POCHE)]), "acc": C._polygone([(-142.9, 9.45), (-143.3, 13.0), (-113.5, 13.0), (-113.5, -.8), (-138.93, -.8), (-139.9, 1.55), (-140.6, 3.25)])}')
r('''f = i2(f, D - np.interp(a, [-131.0, -125.0, -121.0, -119.8], [.10, .24, .24, .34]) - d, .24)
    if nu == 3: return f''', '''
    if nu == 2: return f
    f = c2(f, D - AV_ACC(a) - d, .13)
    if nu == 3: return f''')
r("[.02, .20]); \n", "[.02, .20])\n") if "[.02, .20]); \n" in t else None
r('''    f = np.maximum(f, _G["creux"](P[:, [2, 1]]) + .28 * np.minimum(x - 21.0, 1.6) - .45)
''', '''    if nu == 5: return f
    f = c2(f, bout_acc(P), .05)
''')
r('''def f_acc(P, nu=0):
    """accoudoir ; nu = 1 : sans les logements ; 3, 4 : arrete avant le dessous, le bout avant"""''', '''def AV_ACC(a): return np.interp(a, [-131.0, -125.0, -121.0, -119.8], [.10, .24, .24, .34])          # avancee de la joue de l'accoudoir sur la face


def bout_acc(P): return _G["acc"](P[:, [2, 1]]) + .28 * np.minimum(P[:, 0] - 21.0, 1.6) - .45          # bout arriere, contre la paroi du creux


def f_acc(P, nu=0):
    """accoudoir ; nu = 1 : sans les logements ; 2, 3, 4, 5 : arrete avant la joue, le dessous, le bout avant, le bout arriere"""''')
r("    if f is f_acc: L += [(lambda P: f(P, 3)", "    if f is f_acc: L += [(lambda P: f(P, 2), lambda P: (lambda r: r[10] - AV_ACC(P[:, 2]) - r[2])(REL(P)), .13), (lambda P: f(P, 5), bout_acc, .05), (lambda P: f(P, 3)")
compile(t, "60", "exec"); open("blocs/60_champs.py", "w", encoding="utf8", newline="\n").write(t); print("ok")
