import numpy as np, importlib.util, io, contextlib
s=importlib.util.spec_from_file_location("b","ba_nr.py"); b=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
def hw(arm): return np.interp(arm,[6.0,6.875,7.52,8.04,8.56,8.86,9.33,9.92,10.01],[.677,.662,.58,.51,.44,.40,.31,.222,.190])
def fus(uv,k):
    a=8.5
    for _ in range(60): q=b.aty(uv,k*hw(a)); a=.5*a+.5*q[0]
    return q
def show(n,q): print("  %-40s arm %.3f y %.3f z %.3f"%(n,*q))
for k in (.9,.97):
    print("ELT door k",k)
    for n,uv in (("left edge upper",(622,2285)),("left edge lower",(612,2380)),("right edge upper",(766,2285)),("right edge lower",(753,2380)),("top mid",(690,2253)),("bottom mid",(680,2426)),
      ("triangle TL",(689,2300)),("triangle TR",(758,2303)),("triangle tip",(716,2369)),("latch L",(629,2337)),("latch R",(677,2337)),("latch top",(650,2325)),("latch bottom",(650,2350))): show(n,fus(uv,k))
for k in (.95,1.0):
    print("static / louvre k",k)
    for n,uv in (("static L",(511,2710)),("static R",(552,2710)),("static T",(531,2676)),("static B",(531,2743)),("static hole up",(530,2701)),("static hole lo",(529,2719)),
      ("louvre outer rear top corner",(1098,2985)),("louvre top mid",(1250,2995)),("louvre outer front top",(1395,3045)),("louvre outer front low",(1412,3140)),("louvre outer rear low",(1125,3140)),
      ("slot group rear start",(1127,3060)),("slot group rear end",(1255,3090)),("divider R",(1275,3100)),("slot group front end",(1395,3110)),
      ("fastener 1",(1108,2993)),("fastener 2",(1136,2988)),("fastener 3",(1168,2997)),("fastener 4",(1201,3005)),("fastener 5",(1234,3012)),("fastener 6",(1267,3021)),("fastener 7",(1301,3030)),("fastener 8",(1335,3039)),("fastener 9",(1368,3049))): show(n,fus(uv,k))
print("whip antenna"); 
for y in (.18,.22,.25): show("tip y=%.2f"%y,b.aty((1196,1388),y)); show("lowest visible y=%.2f"%y,b.aty((1385,1590),y))
print("registration"); show("N top left",fus((714,2510),1.0)); show("N bottom left",fus((818,2925),1.0)); show("N top right",fus((903,2502),1.0))
print("windows y=.655")
for n,uv in (("win A rear edge",(2714,2100)),("win A front edge",(3092,2000)),("win A top",(2990,1925)),("win B rear edge",(3595,2100))): show(n,b.aty(uv,.655))
print("fin fillet top curve y=0")
for uv in ((835,1388),(935,1477),(1010,1517),(1100,1547),(1200,1580),(1300,1600),(1390,1617)): show(str(uv),b.aty(uv,0.0))
