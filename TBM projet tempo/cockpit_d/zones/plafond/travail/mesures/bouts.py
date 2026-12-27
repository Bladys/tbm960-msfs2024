import runpy, sys, io, contextlib
b = io.StringIO()
with contextlib.redirect_stdout(b): J = runpy.run_path("../travail/mesures/jour.py", run_name="j")
v = J["vue"]
v((11.4, 25.2, -135), (0, 30.5, -132), 88, "b_pil.png", 1500, 700); v((4, 22, -140), (10.5, 30.5, -133), 40, "b_g.png"); v((-4, 22, -140), (-10.5, 30.5, -133), 40, "b_d.png"); v((0, 20, -142), (0, 31.5, -140), 70, "b_ox.png")
