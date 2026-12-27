import sys; sys.path.insert(0, ".")
exec(open("ba_gx.py", encoding="utf8").read())
hwz=lambda z: float(np.interp(z,[1.003,1.067,1.132,1.197,1.262,1.327,1.45,1.60,1.80],[.440,.538,.590,.622,.648,.661,.672,.677,.672]))
def skin(uv, off=0.0):
    y=.66
    for _ in range(60): q=aty(uv,y); y=.5*y+.5*(hwz(q[2])+off)
    return q
def sh(t,L,f):
    print(t)
    for n,uv in L: q=f(uv); print("   %-30s arm %.3f |y| %.3f z %.3f"%(n,*q))
sh("--- edge/rail left on the fuselage skin after removal of the front upper strip (on skin)",
 [("rail rear end at joint",(1041,377)),("line x1067",(1067,378.7)),("line x1100",(1100,379.6)),("line x1135",(1135,381.6)),("line x1168",(1168,383.8)),("line x1200",(1200,386.5)),
  ("bolt 1",(1067.2,376)),("bolt 2",(1100.4,378.3)),("bolt 3",(1135.5,380.3)),("bolt 4",(1169,382.8)),("bolt 5",(1204.5,386.3)),("bolt 6",(1216.7,385.3)),
  ("front strip start",(1238,388)),("front strip 2",(1252,392)),("front strip 3",(1265,397)),("front strip bolt",(1278.5,403.5)),("front strip 4",(1288,410)),("front strip 5",(1297,420))],skin)
sh("--- wing root rib upper edge, plane |y| 0.757",
 [("x1085",(1085,402.3)),("x1100",(1100,400.8)),("x1120",(1120,399)),("x1140",(1140,397.2)),("x1160",(1160,395.6)),("x1180",(1180,394.6)),("x1200",(1200,396.5)),("x1220",(1220,398.3)),("x1240",(1240,401.5)),("x1255",(1255,406.5)),
  ("x1268",(1268,412)),("x1277",(1277,419)),("x1284",(1284,430)),("x1286",(1286,437)),("x1283 lower",(1283,446))],lambda uv: aty(uv,.757))
sh("--- rear strip (still in place) upper edge, on skin",
 [("x1030",(1030,367)),("x1000",(1000,366.7)),("x985",(985,366.7)),("x945",(945,366.6)),("x900",(900,367.6)),("x865",(865,369.5)),("x840",(840,371)),("x825",(825,373.6))],skin)
sh("--- rear strip screws, 1.2 cm outside the skin",
 [("s",(1032,374.7)),("s",(1003,375)),("s",(977,375)),("s",(951.5,374.2)),("s",(941.3,374.7)),("s",(911.5,374.9)),("s",(882.5,376)),("s",(855.2,378.4)),("s",(830.5,381.3))],lambda uv: skin(uv,.012))
sh("--- transverse joint, |y| .70 / .73",[("top",(1036,371)),("mid",(1035,385)),("low",(1035,402))],lambda uv: aty(uv,.70))
sh("--- oxygen door of the rear strip, |y| .70",[("placard left",(890,396.7)),("placard right",(900,396.7)),("placard bottom",(895,399.8)),("lock",(894.5,403.5)),("front edge top",(909,385)),("front edge bottom",(906,408))],lambda uv: aty(uv,.70))
sh("--- louvre on skin (|y| .45)",[("top rear",(602.3,303.5)),("top front",(632.5,311)),("bottom front",(638,335)),("bottom rear",(608,325))],lambda uv: aty(uv,.45))
sh("--- yellow placard below the ELT door, |y| .40",[("left",(557,247)),("right",(563.5,247)),("top",(560,243.3)),("bottom",(560,250.7))],lambda uv: aty(uv,.40))
print("--- fin features, y as given")
for n,uv,y in (("boot lower corner rear",(568.5,132.5),.075),("boot lower front",(579.5,125.5),.03),("boot screw 1",(564.8,143),.075),("boot front-corner screw",(573.6,134.5),.075),("boot splice line",(534,82),.03),
   ("fillet joint screw a",(581,163.5),.082),("b",(588.5,173.5),.085),("c",(596.5,184),.09),("rud panel screw top",(439.5,103.7),.06),("rud panel left",(431.4,111.7),.06),("rud panel bottom",(434.8,118),.06),("rud panel right",(443,109.4),.06),("rud panel top-left",(434,104.8),.06),
   ("tab top TE",(393.3,107.5),.0),("tab bottom hinge",(437,197),.03),("rudder bottom front",(485,195.5),.09),("fin foot line start",(485,198.7),.10),("fin foot line at x596",(596,187.3),.12)):
    q=aty(uv,y); print("   %-28s arm %.3f |y| %.3f z %.3f"%(n,*q))
