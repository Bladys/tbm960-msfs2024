import runpy, io, contextlib
b = io.StringIO()
with contextlib.redirect_stdout(b): J = runpy.run_path("../travail/mesures/jour.py", run_name="j")
v = J["vue"]; v((7.8, 21, -152), (7.85, 32, -153.1), 26, "c_24.png", 800, 640); v((-2.5, 21.5, -136), (-2.5, 32.6, -137), 28, "c_ox.png", 800, 640); v((-.6, 23.5, -147.6), (-.6, 32.4, -148.3), 22, "c_27.png", 800, 640); v((-7, 21.5, -138), (-6.9, 32, -138.7), 28, "c_30.png", 800, 640)
from PIL import Image
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; w = Image.new("RGB", (1600, 1280))
for i, f in enumerate(("c_24.png", "c_ox.png", "c_27.png", "c_30.png")): w.paste(Image.open(S + f), ((i % 2) * 800, (i // 2) * 640))
w.save(S + "creux.png")
