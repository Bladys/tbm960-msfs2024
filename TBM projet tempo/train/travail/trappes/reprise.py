import json, io
J = r"C:\Users\Rays\.claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\subagents\workflows\wf_e8af12e6-a3f\agent-a2b0f0799f9c3622c.jsonl"
T = None
for l in open(J, encoding="utf-8"):
    try: d = json.loads(l)
    except Exception: continue
    m = d.get("message") or {}; c = m.get("content")
    if not isinstance(c, list): continue
    for b in c:
        if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Write" and str(b["input"].get("file_path", "")).replace("\\", "/").endswith("src/pieces_train_trappes.py"): T = b["input"]["content"]; print("Write trouve", d.get("timestamp"), len(T))
io.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes/nouveau.py", "w", encoding="utf-8", newline="\n").write(T)
