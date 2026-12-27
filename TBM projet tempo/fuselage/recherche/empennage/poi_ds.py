import numpy as np, importlib.util, io, contextlib
s=importlib.util.spec_from_file_location("b","ba_ds.py"); b=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
def hw(arm):  # max half width of the fuselage, factory top view
    return np.interp(arm,[6.0,6.875,7.52,8.04,8.56,8.86,9.33,9.92,10.01],[.677,.662,.58,.51,.44,.40,.31,.222,.190])
def fus(uv, k=0.95):
    a=8.5
    for _ in range(30):
        q=b.aty(uv,k*hw(a)); a=q[0]
    return q
print("--- fin / rudder (y about 0.05)")
for n,uv,y in (("VOR R blade front outer tip",(799,673),.21),("VOR R blade bend (LE kink)",(770,652),.21),("VOR R blade rear outer tip",(677,644),.21),
  ("VOR R blade rear inner",(695,663),.06),("VOR foot front",(772,679),.06),("VOR foot rear",(717,672),.06),
  ("fin round panel centre / dark square",(671,528),.055),("square left",(660,528),.055),("square right",(681,528),.055),("square top",(671,517),.055),("square bottom",(671,539),.055),
  ("round panel left edge",(640,528),.055),("round panel bottom",(665,553),.055),
  ("rudder hinge slot (mid)",(713,824),.065),("slot rear",(702,831),.06),
  ("rudder panel left edge",(643,823),.05),("rudder panel top",(662,797),.05),("rudder panel right edge",(690,820),.05),
  ("screw below slot 1",(701,839),.065),("screw 2",(712,860),.065),("screw 3",(721,879),.065),
  ("rudder top wick base front",(443,399),.0),("wick base rear",(421,398),0),("wick tip",(366,395),0),
  ("rudder oblique joint rear",(454,526),.01),("oblique joint front",(530,485),.03),
  ("fin rear foot corner",(785,1041),.09),("rudder bottom front",(790,1036),.08),("rudder bottom rear seen",(690,1031),.03),("grommet",(820,1015),.09)):
    q=b.aty(uv,y); print("  %-36s arm %.3f z %.3f"%(n,q[0],q[2]))
print("--- fuselage side (y = 0.95 x half width)")
for n,uv,k in (("static port centre",(1009,1206),.95),("static port top",(1009,1199),.95),("static port bottom",(1009,1214),.95),("static ring text top",(1009,1194),.95),
  ("plate left(aft) top",(682,1104),.9),("plate right(fwd) bottom",(711,1117),.9),
  ("ELT door aft edge",(1054,1125),.95),("ELT door fwd edge",(1101,1128),.95),("ELT door top",(1078,1106),.95),("ELT door bottom",(1078,1145),.95),("red triangle",(1086,1128),.95),
  ("grille aft top",(1175,1288),.8),("grille fwd top",(1258,1307),.8),("grille aft bottom",(1171,1335),.75),("grille fwd bottom",(1255,1357),.75),
  ("lap line aft",(880,1202),.9),("lap line mid",(1010,1235),.9),("lap line fwd end",(1300,1304),.9),
  ("whip base aft",(1301,1066),.45),("whip base fwd",(1335,1069),.45),
  ("pod aft",(1320,1476),0.0),("pod fwd",(1380,1498),0.0)):
    if k==0: q=b.aty(uv,0.0)
    else: q=fus(uv,k)
    print("  %-28s arm %.3f y %.3f z %.3f"%(n,*q))
print("--- karman right side (y about .70)")
for n,uv,y in (("aft tip",(1628,1463),.66),("upper line 1660",(1660,1455),.68),("upper line 1700",(1700,1449),.69),("upper line 1760",(1760,1443),.70),("upper line 1860",(1860,1437),.71),
  ("lower line 1690",(1690,1480),.69),("lower line 1780",(1780,1500),.70),("lower line 1900",(1900,1530),.71),
  ("screw a",(1686,1459),.69),("screw b",(1724,1460),.70),("screw c",(1781,1453),.70),("screw d",(1838,1450),.71),("screw e",(1895,1450),.71),
  ("small door aft",(1837,1485),.72),("small door fwd",(1880,1485),.72),("door top",(1858,1467),.72),("door bottom",(1858,1502),.72),("door lock",(1858,1495),.72)):
    q=b.aty(uv,y); print("  %-28s arm %.3f z %.3f"%(n,q[0],q[2]))
print("whip tip", b.aty((1240,941),.2))
