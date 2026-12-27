import re, sys, collections
L = []; S = collections.defaultdict(lambda: [0, 0, ""]); pre = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("ESC_", "RAMPE", "MP_", "SOUTE_", "GPU_", "ISSUE_")
for t in open(sys.argv[1], encoding="utf-8", errors="replace"):
    m = re.match(r"ENVERS (\S+) : ([\d.]+) %[^,]*, (\d+) pixels ; (.*)", t)
    if not m: continue
    n = int(m[3]); L.append((n, m[1]))
    for q in re.finditer(r"(\w+) (\d+)% vers \[([^\]]*)\]", m[4]):
        if q[1].startswith(pre):
            k = n * int(q[2]) / 100; s = S[q[1]]; s[0] += k; s[1] += 1
            if k > s[2 + 0:][0:1].count("") * 0 + (s[3] if len(s) > 3 else -1): s[2:] = ["%s (%d px) vers %s" % (m[1], k, q[3]), k]
print(len(L), "vues ;", sum(1 for n, _ in L if n > 30), "avec plus de 30 pixels d'envers")
for k, s in sorted(S.items(), key=lambda t: -t[1][0]): print("%-28s %8d px au total, %3d vues ; pire : %s" % (k, s[0], s[1], s[2]))
