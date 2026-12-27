import csv, sys
F, phase, t0, t1, pas = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
L = [l for l in open(F, encoding="utf-8-sig") if not l.startswith("#")]; a = None; der = -9; p = None
for r in csv.DictReader(L):
    try: t = float(r["t"]); i = float(r["itt"])
    except (ValueError, TypeError): continue
    if not r["phase"].startswith(phase):
        if a is not None: break
        continue
    if a is None: a = t
    t -= a
    if t0 <= t <= t1 and t - der >= pas:
        print("  %7.2f s  itt %6.2f %s  ng %5.1f debit %4.0f couple %5.1f np %5.0f egale" % (t, i, "" if p is None else "%+7.2f/s" % ((i - p) / (t - der)), float(r["ng"]), float(r["debit"]), float(r["couple"]) / 24.42, float(r["np"]))); der, p = t, i
