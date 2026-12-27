B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cabine_parois/"
def rem(f, L):
    s = open(B + f, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    compile(s, f, "exec"); open(B + f, "w", encoding="utf-8", newline="\n").write(s)
rem("src/pieces_fus_cabine_parois.py", [
 ('revolution([(-.02, R_V), (.036, R_V - .006), (.055, 1.845), (.040, 1.705), (-.004, 1.665)], q(40), "noir_brillant", fins=["noir_mat", "noir_mat", "noir_brillant", "noir_brillant"]).T(M)', 'revolution([(-.02, R_V), (.050, R_V - .030), (.042, 1.705), (-.004, 1.665)], q(40), "noir_brillant", fins=["noir_mat", "noir_brillant", "noir_brillant"]).T(M)'),
 ('r = revolution([(-.09, 1.0), (.045, 1.0), (.120, .965), (.165, .900), (.170, .845), (.135, .775), (.070, .66), (.045, .45), (.040, 0)], 36, SABLE)', 'r = revolution([(-.09, 1.0), (.060, 1.0), (.140, .955), (.172, .870), (.135, .770), (.060, .62), (.040, 0)], 30, SABLE)'),
 ('q += revolution([(-.02, .335), (.060, .335), (.090, .305), (.095, .245), (max(h - .04, .14), .225), (max(h, .18), .19), (max(h, .18), 0)], 16, "inox")', 'q += revolution([(-.02, .335), (.070, .335), (.095, .300), (.095, .230), (max(h, .16), .21), (max(h, .16), 0)], 16, "inox")'),
 ('section=RB.demi_rond(.115, 6, 170)', 'section=RB.demi_rond(.115, 5, 170)'),
])
rem("src/bloc_cadre.py", [('g = leger(k, Cf, .0065, 3.0, plan=.0065)', 'g = leger(k, Cf, .0075, 3.4, plan=.0075)')])
print("ok")
