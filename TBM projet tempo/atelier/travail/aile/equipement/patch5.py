import os
f = os.environ["FDW"] + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
rempl("D(cercle(0, 0, 1.16, 24)), [(-.14, -.04)", "D(cercle(0, 0, 1.16, 20)), [(-.14, -.04)")
rempl('(.030, .64), (.018, .40)], 24, "alu_noir_fond")', '(.030, .64), (.018, .40)], 20, "alu_noir_fond")')
rempl('(.066, .525), (.02, .49)], 20, "joint_noir")', '(.066, .525), (.02, .49)], 16, "joint_noir")')
rempl('(-1.05, rb - .20)], 24, "alu_noir_fond"', '(-1.05, rb - .20)], 20, "alu_noir_fond"')
rempl('"EQ_PITOT_TUBE", triangles=560', '"EQ_PITOT_TUBE", triangles=480')
open(f, "w", encoding="utf8").write(s)
