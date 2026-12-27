# modele et effort du dernier echange de chaque agent actif depuis <minutes> (10 par defaut)
import glob, os, re, sys, time, json, collections
S = "C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/subagents/"; mn = float(sys.argv[1]) if len(sys.argv) > 1 else 10; N = {}
for j in glob.glob(S + "workflows/*/journal.jsonl"):
    for l in open(j, encoding="utf8"):
        try: o = json.loads(l); N[o["agentId"]] = o["label"]
        except Exception: pass
C = collections.Counter()
for f in glob.glob(S + "agent-*.jsonl") + glob.glob(S + "workflows/*/agent-*.jsonl"):
    if time.time() - os.path.getmtime(f) > mn * 60: continue
    a = os.path.basename(f)[6:-6]; h = open(f, "rb"); h.seek(max(0, os.path.getsize(f) - 400000)); r = ("?", "?", "?")
    for l in h.read().decode("utf8", "replace").split("\n"):
        e, m, t = re.search(r'"effort":"(\w+)"', l), re.search(r'"model":"(claude-[^"]+)"', l), re.search(r'"timestamp":"[^T]*T([\d:]+)', l)
        if e and m and t: r = (m[1], e[1], t[1])
    try: n = N.get(a) or json.load(open(f[:-6] + ".meta.json", encoding="utf8")).get("description", "")
    except Exception: n = ""
    C[r[:2]] += 1; print("%-18s %-24s %-5s %s  %s" % (a, *r, n))
print(dict(C))
