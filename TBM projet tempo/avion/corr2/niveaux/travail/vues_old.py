import sys
s = open('vues.py', encoding='utf-8').read().replace("R = pickle.load(open(sys.argv[1], 'rb'))", "R = {q: G('FUSELAGE', q, sys.argv[1] + '/').prims(F, lambda n: not n.startswith('GPU_CABLE')) for q in (1, 2, 3, 4)}")
exec(s)
