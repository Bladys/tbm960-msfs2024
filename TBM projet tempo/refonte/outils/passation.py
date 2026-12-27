# -*- coding: utf-8 -*-
"""Ecrit T/refonte/<zone>/PASSATION.md pour chaque auteur arrete : dernier resume de son travail, puis ses derniers messages et commandes.
   python passation.py   (lit les journaux des equipes, n'ecrit que les PASSATION.md)"""
import glob, json, os
S = "C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/subagents/workflows/"; R = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"
def textes(c):
    if isinstance(c, str): return c
    return "\n".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")
for w in ("wf_edab1625-0f6", "wf_83451b03-eb7", "wf_45ac5306-757", "wf_7d5e1322-30c", "wf_d2aa55d3-325"):
    for l in open(S + w + "/journal.jsonl", encoding="utf8"):
        o = json.loads(l)
        if o.get("type") != "started" or not o.get("label", "").startswith("auteur:"): continue
        z = o["label"].split(":")[1]; f = S + w + "/agent-%s.jsonl" % o["agentId"]; resume = ""; A = []
        for x in open(f, encoding="utf8", errors="replace"):
            try: e = json.loads(x)
            except Exception: continue
            m = e.get("message") or {}; c = m.get("content") or ""
            if e.get("isCompactSummary"): resume = textes(c); A = []; continue
            if e.get("type") == "assistant" and isinstance(c, list):
                for b in c:
                    if b.get("type") == "text" and b["text"].strip(): A.append("- **dit** : " + b["text"].strip()[:1500])
                    elif b.get("type") == "tool_use": i = b["input"]; A.append("- `%s` %s" % (b["name"], (i.get("description") or "") + " " + json.dumps({k: v for k, v in i.items() if k != "description"}, ensure_ascii=False)[:900]))
            elif e.get("type") == "user" and isinstance(c, list):
                for b in c:
                    if b.get("type") == "tool_result": t = textes(b.get("content") or ""); A.append("    - resultat : " + t.strip().replace("\n", " / ")[-450:]) if t.strip() else None
        while sum(map(len, A)) > 60000: A.pop(0)
        s = "# Passation : %s\n\nTon prédécesseur a été arrêté en plein travail pour un changement de réglage, pas pour une faute. Ses fichiers sont en place. Le dernier geste a pu être coupé : vérifie-le.\n\n## Résumé de son travail\n\n%s\n\n## Ce qu'il a fait ensuite, dans l'ordre\n\n%s\n" % (z, resume or "(aucun résumé : tout est ci-dessous, et dans JOURNAL.md)", "\n".join(A))
        open(R + z + "/PASSATION.md", "w", encoding="utf8").write(s); print(z, "resume", len(resume), "suite", len(A), "octets", len(s))
