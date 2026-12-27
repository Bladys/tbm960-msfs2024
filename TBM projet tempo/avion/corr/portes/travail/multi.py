# multi.py -- <blend> <dossier> prefixe=.. liste=<json> [noms=a,b]
import sys, os, json
sys.dont_write_bytecode = True
SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/portes/src/fuselage/voir_fus.py"
m_A0 = sys.argv[sys.argv.index("--") + 1:]; m_q = dict(a.split("=", 1) for a in m_A0[2:]); m_L = json.load(open(m_q["liste"], encoding="utf-8")); m_no = m_q.get("noms", "").split(",") if m_q.get("noms") else None
sys.argv = sys.argv[:sys.argv.index("--") + 1] + m_A0[:2] + ["taille=" + m_q.get("taille", "1000"), "ech=" + m_q.get("ech", "32")]
__file__ = SRC; exec(compile(open(SRC, encoding="utf-8").read(), SRC, "exec"), globals())
for m_v in m_L:
    if m_no and m_v["n"] not in m_no: continue
    m_s, m_c = m_v.get("seul"), m_v.get("cache", [])
    for o in PIECES: o.hide_render = bool((m_s and not choisi(o, m_s)) or (m_c and choisi(o, m_c)))
    pose(K.lit(m_v.get("etat", ""))); SC.view_settings.exposure = m_v.get("ev", 0.0)
    vue(m_q.get("prefixe", "") + m_v["n"], m_v["c"], m_v["d"], m_v["l"], m_v.get("f", 85), m_v.get("r", .75))
