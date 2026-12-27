import sys
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
a = "def d_base(x): return .175 * (y_haut(x, G.LEVRE_B(x)) - y_bas(x, G.LEVRE_B(x)))      # profondeur du panneau devant le chapeau\n"
b = "def d_base(x): x = np.asarray(x, float); q = x.ravel(); a = np.asarray(G.LEVRE_B(q)); return (.175 * (y_haut(q, a) - y_bas(q, a))).reshape(x.shape)      # profondeur du panneau devant le chapeau\n"
assert s.count(a) == 1; s = s.replace(a, b); open(f, "w", encoding="utf-8", newline="\n").write(s)
