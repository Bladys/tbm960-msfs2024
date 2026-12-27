W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:110]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("src/visionneur_modele.html", [
    ("header p{margin-top:4px;font-size:16px}\nheader h1,header p{transition:opacity .25s}\n",
     "header p{margin-top:12px;font-size:16px}\nheader h1,header p{transition:opacity .25s;width:fit-content;background:rgb(206 203 195/.78);box-shadow:0 0 0 6px rgb(206 203 195/.78);border-radius:2px}\n"),
    ("#ouvrir{position:absolute;right:16px;", "#ouvrir{position:absolute;z-index:4;right:16px;"),
    ("--colonnes:minmax(0,2.3fr) minmax(0,1fr) minmax(0,.9fr) minmax(0,1.2fr)", "--colonnes:minmax(0,1.9fr) minmax(0,1fr) minmax(0,.85fr) minmax(0,2fr)"),
    ("justify-self:end;z-index:3;box-shadow:-8px 0 30px #0003}", "justify-self:end;z-index:3;padding-top:68px;box-shadow:-8px 0 30px #0003}"),
    ("body{grid-template:minmax(0,1fr)/minmax(0,1fr) 330px}\n#pupitre{grid-area:1/2;overflow:auto}", "#b-fus{grid-template-columns:repeat(2,minmax(0,1fr))}#b-train{grid-template-columns:1fr}#fiche{bottom:62px}\nbody{grid-template:minmax(0,1fr)/minmax(0,1fr) auto}\n#pupitre{grid-area:1/2;overflow:auto;width:330px}"),
    ("#fiche{left:10px;bottom:10px;width:calc(100% - 20px);", "#fiche{left:10px;bottom:62px;width:calc(100% - 20px);"),
    ("if(uTamis>.5){if(k.a<.33)discard;k.a=1.;}", "float bord=1.;if(uTamis>.5){bord=clamp((k.a-.33)/max(fwidth(k.a),.001)+.5,0.,1.);if(bord<.02)discard;k.a=1.;}"),
    ("+grain(gl_FragCoord.xy)/255.,1.);}`;\nconst COMPTE", "+grain(gl_FragCoord.xy)/255.,bord);}`;\nconst COMPTE") if False else ("o=vec4(srgb(neutre(x*.98))+grain(gl_FragCoord.xy)/255.,1.);}`;", "o=vec4(srgb(neutre(x*.98))+grain(gl_FragCoord.xy)/255.,bord);}`;"),
    ('["V", [150, 158, 160, 255], [128, 128, 14, 0]], ', '["V", [150, 158, 160, 255], [128, 128, 14, 0]], ["VH", [14, 28, 64, 255], [128, 128, 14, 0]], '),
    ('const t = tex[p.a === "C" && opt.poli', 'const t = tex[p.a === "V" && p.n.startsWith("VITRE_HUBLOT") ? "VH" : p.a === "C" && opt.poli'),
    ('gl.uniform1f(u.uTamis, p.a === "G" || p.a === "e" || p.a === "i" ? 1 : 0); }', 'const ta = p.a === "G" || p.a === "e" || p.a === "i"; gl.uniform1f(u.uTamis, ta ? 1 : 0); gl[ta ? "enable" : "disable"](gl.SAMPLE_ALPHA_TO_COVERAGE) }'),
    ('P.forEach((p, i) => { if (visible(i) && p.a !== "V") peint(p, i) });\n', 'P.forEach((p, i) => { if (visible(i) && p.a !== "V") peint(p, i) }); gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);\n'),
    ("gl.uniform1f(u.uVerre, .10); for (const [, i] of od) peint(P[i], i); gl.uniform1f(u.uVerre, 0);", 'for (const [, i] of od) { gl.uniform1f(u.uVerre, P[i].n.startsWith("VITRE_HUBLOT") ? .62 : .10); peint(P[i], i) } gl.uniform1f(u.uVerre, 0);'),
    ("`Sommet de dérive à ${m2(y1 - sol)} du sol`", "`Sommet de dérive à ${m2(y1 - sol - Math.tan(.85 * RAD) * 338)} du sol`"),
    ("opt.entour = +b.dataset.entour; presse(", "opt.entour = +b.dataset.entour; setTimeout(recadre); presse("),
    ('${innerWidth > 560 ? "enfoncé de " : ""}', '${innerWidth > 1080 ? "enfoncé de " : ""}'),
    ("(W < 1.15 * H ? 118 : 16)", "(W < 1.15 * H || opt.cotes ? 118 : 16)"),
    ("Object.assign(cam, { az, el, r: 60 })", "Object.assign(cam, { az, el, r: 61 })"),
    ("895 ch à l'hélice, régulée à", "667 kW (895 SHP) à l'hélice, régulée à"),
    ('Math.abs(d) < .25 ? "au neutre" : nb(Math.abs(d), 0) + "° "', 'Math.abs(d) < .25 ? "au neutre" : nb(Math.abs(d), g[0].startsWith("tab") ? 1 : 0) + "° "'),
    ("tetes.forEach(t => { t.h.hidden = t.ul.hidden = t.l.every(i => rangs[i].li.hidden) }) };", 'tetes.forEach(t => { t.h.hidden = t.ul.hidden = t.l.every(i => rangs[i].li.hidden) }); aucune.hidden = tetes.some(t => !t.h.hidden) };'),
    ('const sansAccent = s =>', 'const aucune = cree("p", { textContent: "Aucune pièce ne correspond.", hidden: true }); $("#defile").append(aucune);\nconst sansAccent = s =>')])
patch("src/visionneur_donnees.py", [
    ('"KARMAN_CARENAGE", "KARMAN_VIS", "IMMAT_")', '"KARMAN_", "CABINE_TABLE", "CABINE_ACCOUDOIR", "CABINE_ECRAN_CONFORT", "IMMAT_")'),
    ('tout=bo(lambda p: p["a"] != "E" and not p["n"].startswith("GPU_CABLE"))', 'tout=bo(lambda p: p["a"] != "E" and not p["n"].startswith(("GPU_CABLE", "QUEUE_PERDITANCE")))'),
    ('"M": "relevé sur photos calées"', '"M": "relevé sur photos"'),
    ('S = np.vstack(S_); I = np.concatenate(I_);', '''def numerote(L):
    """pieces de meme nom : cote, puis rang de l'avant vers l'arriere, pour les distinguer dans la liste."""
    par = {}
    for p in L: par.setdefault((p["g"], p["l"]), []).append(p)
    for (g, l), Q in par.items():
        if len(Q) < 2 or any(p.get("m") is not None for p in Q): continue
        c = [np.array(p["lo"]) + np.array(p["t"]) / 2 for p in Q]; cote = ["" if abs(x[0]) < 1.5 else "gauche" if x[0] > 0 else "droite" for x in c]; tete, _, reste = l.partition(" (")
        for k in sorted(set(cote)):
            M = sorted((i for i, s in enumerate(cote) if s == k), key=lambda i: (-c[i][2], -c[i][1]))
            for n, i in enumerate(M, 1): Q[i]["l"] = tete + " (" + ", ".join(x for x in (k if len(set(cote)) > 1 or k else "", "n° %d" % n if len(M) > 1 else "") if x) + ")" + (" (" + reste if reste else "") if (len(M) > 1 or len(set(cote)) > 1) else l


numerote(pieces[n_h:])
S = np.vstack(S_); I = np.concatenate(I_);''')])
patch("src/fuselage/finitions.py", [("peinture extérieure (décor appliqué d'après la position)", "peinture extérieure, livrée")])
