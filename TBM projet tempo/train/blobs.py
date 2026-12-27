# Suit, dans la transcription d'un agent, quelle page etait affichee a chaque capture enregistree.
import sys,json,re,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding="utf-8")
cur="?"; n=0; last=""
for l in open(sys.argv[1],encoding="utf-8"):
    try: d=json.loads(l)
    except: continue
    s=json.dumps(d,ensure_ascii=False)
    if d.get("type")=="assistant":
        for c in d["message"].get("content",[]):
            if c.get("type")=="tool_use":
                t=json.dumps(c["input"],ensure_ascii=False); u=re.findall(r"https?://[^\s\"\\')]+?\.(?:jpg|jpeg|png|webp)",t)
                if u: cur=u[-1]
                last=t
    for b in re.findall(r"mcp-Claude_Browser-blob-(\d+-\w+)\.jpg",s):
        print(b,"|",cur[-70:],"|",re.sub(r"\s+"," ",last)[-int(sys.argv[2]):])
