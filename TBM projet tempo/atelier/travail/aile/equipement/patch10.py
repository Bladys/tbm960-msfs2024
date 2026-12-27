import os
FD = os.environ["FDW"]
f = FD + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
rempl("F.rect(h, l, .16), d0=-.03, d1=.009", "F.rect(h, l, .12), d0=-.03, d1=.009")
rempl("for g in (0, 14, 28, 42, 56, 73, 90):", "for g in (0, 8, 16, 24, 32, 41, 64, 90):"); rempl('mat = "chrome" if i < 8 else', 'mat = "chrome" if i < 9 else')
rempl("pc = (dos[4] + dos[5]) / 2; nc = norme(np.cross((0, 1, 0), dos[5] - dos[4]))", "pc = (dos[5] + dos[6]) / 2; nc = norme(np.cross((0, 1, 0), dos[6] - dos[5]))")
rempl("(.115, rb - .36), (.120, 0)]", "(.118, rb - .36), (.118, 0)]")
rempl('l=3.70, h=3.70, forme="disque", plat="haut"', 'l=2.80, h=2.80, plat="haut"')
rempl("vis_plate(.46, 14, .012, .08)", "vis_plate(.46, 12, .012, .08)"); rempl("vis_plate(.25, 10, .008)", "vis_plate(.25, 8, .008)"); rempl("vis_plate(.30, 12) , ", "vis_plate(.30, 10), ") if "vis_plate(.30, 12) , " in s else rempl("T.seme(vis_plate(.30, 12), [pose(x, -134.83", "T.seme(vis_plate(.30, 10), [pose(x, -134.83")
rempl("th = np.linspace(0, PI, 13); e = .055", "th = np.linspace(0, PI, 11); e = .055"); rempl("rang(.80, .97, e + .03)", "rang(.93, .99, e + .02)")
open(f, "w", encoding="utf8").write(s)
f = FD + "/dessins_aile_equipement.py"; s = open(f, encoding="utf8").read()
rempl("i = toile(3.70, 3.70)", "i = toile(2.80, 2.80)"); rempl("s * 1.02 * U - g.width / 2", "s * 1.00 * U - g.width / 2"); rempl("fleche_courbe(d, m, m, 1.44 * U, s * 62, s * 118, .085 * U, BLANC)", "fleche_courbe(d, m, m, 1.255 * U, s * 60, s * 121, .080 * U, BLANC)")
rempl('d.text((m, m + .80 * U), "U.S. GALLONS"', 'd.text((m, m + .74 * U), "U.S. GALLONS"'); rempl('d.text((m, m + 1.18 * U), "FWD"', 'd.text((m, m + 1.03 * U), "FWD"'); rempl("[(m - .11 * U, m + 1.40 * U), (m + .11 * U, m + 1.40 * U), (m, m + 1.60 * U)]", "[(m - .10 * U, m + 1.20 * U), (m + .10 * U, m + 1.20 * U), (m, m + 1.37 * U)]")
open(f, "w", encoding="utf8").write(s)
