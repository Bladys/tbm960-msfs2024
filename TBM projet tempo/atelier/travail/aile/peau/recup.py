import json, sys
src = r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\subagents\workflows\wf_487cff38-093\agent-abca8eb7193cf88c1.jsonl"
best = None
for l in open(src, encoding="utf-8"):
    if "pieces_aile_peau.py" not in l: continue
    try: d = json.loads(l)
    except Exception: continue
    c = (d.get("message") or {}).get("content")
    if not isinstance(c, list): continue
    for b in c:
        if b.get("type") == "tool_use" and b.get("name") == "Write" and b["input"].get("file_path", "").endswith("pieces_aile_peau.py"): best = b["input"]["content"]
print(len(best) if best else None, best[:60] if best else "")
open(sys.argv[1], "w", encoding="utf-8", newline="\n").write(best)
