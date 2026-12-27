"""ai_*.cfg et systems_lacet.cfg : memes tailles, a l'octet pres, que les fichiers installes, pour un essai sans recompiler"""
import os
i = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(i, '..', 'integration', 'essai', 'paquet', 'PackageSources', 'SimObjects', 'Airplanes', 'Rays_TBM960_Cockpit', 'common', 'config')
def lit(n): return open(os.path.join(S, n), 'rb').read()
def un(b, a, n): assert b.count(a) == 1, a; return b.replace(a, n)
def ecrit(n, b, t): assert len(b) <= t, (n, len(b), t); b = b + b' ' * (t - len(b)); open(os.path.join(i, n), 'wb').write(b); print(n, len(b), t)
a = lit('ai.cfg')
for n, p, r in (('origine', None, None), ('doux', b'1.5, 0.2, 3.0, 1.0, 5.0', b'1.5, 0.2, 1.0, 8.0, 8.0'), ('conseille', b'2.0, 0.5, 4.0, 1.0, 5.0', b'2.0, 0.5, 1.0, 8.0, 8.0'), ('ferme', b'3.0, 1.0, 6.0, 1.0, 5.0', b'3.0, 1.0, 1.0, 8.0, 8.0')):
    b = a
    if p: b = un(un(b, b'pitchPID = 1.0, 0.01, 2.0, 0.6, 5.0', b'pitchPID = ' + p), b'rollPID = 1.0, 0.001, 1.0, 0.5, 8.0', b'rollPID = ' + r)
    ecrit('ai_%s.cfg' % n, b, len(a))
s = lit('systems.cfg'); c = un(s, b'\nyaw_damper_gain = 1\n', b'\nyaw_damper_gain = 1\nyaw_damper_rudder_gain = 1\n'); c = un(c, ' ; il tient'.encode() if False else '; Un grand coup de manche pendant plus d\'une seconde déconnecte [D, défaut]\n'.encode(), b'; Coup de manche : deconnecte [D]\n'); ecrit('systems_lacet.cfg', c, len(s))
