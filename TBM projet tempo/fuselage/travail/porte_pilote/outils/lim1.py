import io, contextlib, sys, math
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *
for y9, y3 in ((636, 649), (637, 649.5), (638, 650.5)):
    for x9, x3 in ((449, 39), (455, 62), (462, 95)): montre("limite", _980=(x9, y9 + (x9 - 449) * .16), _330=(x3, y3))
montre("PULL limite ext", _980=(448.8, 642.5), _330=(39, 656)); montre("PULL sommet ext", _980=(440, 640.5), _330=(10, 654))
