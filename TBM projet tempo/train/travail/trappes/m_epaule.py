import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
for v in (.64,.60,.56,.50,.40):
    for u in (1.56,2.5,3.5): print("v %.2f u %.2f :"%(v,u)," ".join("b%.1f(%.1f;%.1f)"%(b,*q(1,u,v,-45.05-b)) for b in (2.17,3,3.7,4.4,5.4,6.4,8,10,12)))
