# -*- coding: utf-8 -*-
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
for a in (-47.4,-47.5,-47.6,-47.7,-47.8):
    print("a %.2f"%a," ".join("(%.3f,%.3f)->(%.1f;%.1f)"%(u,v,*q(-1,u,v,a)) for u,v in ((.235,.505),(.25,.46),(.262,.40),(.28,.32),(.285,.25),(.285,.215),(.5,.215),(.7,.215),(.88,.215))))
print("tube a -47.33 centre",q(-1,.115,.385,-47.33)," -47.2",q(-1,.115,.385,-47.2)," -47.1",q(-1,.115,.385,-47.1))
# boulons dores : photo (90,313) (104,340) (118,363)
for b in (.50,1.38,2.25): print("boulon b",b," ".join("v %.2f (%.1f;%.1f)"%(v,*q(-1,.61,v,-45.05-b)) for v in (.17,.24,.30)))
