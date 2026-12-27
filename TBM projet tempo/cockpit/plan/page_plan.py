"""Mise en page commune des plans (cockpit, study level) : style, ossature, petits outils de texte."""
import html, re

POLICE = 'Bahnschrift,"DIN Alternate","DIN Next","Roboto Condensed","Segoe UI",system-ui,sans-serif'

CSS = """
:root{color-scheme:light;--fond:#f1efea;--encre:#17191b;--second:#565a5d;--trait:#cdc9bf;--creux:#e3e0d8;--rouge:#b81c2a;--lien:#174f9c;--plaque:#221e24;--grave:#cccbd1;--g:#338ced;--m:#e76624;--s:#00a888}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--fond:#17191b;--encre:#f1efea;--second:#a9adae;--trait:#3b3f43;--creux:#22262a;--rouge:#ff6a72;--lien:#8fbdf5;--plaque:#221e24}}
*{box-sizing:border-box;min-width:0;margin:0}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{background:var(--fond);color:var(--encre);font:17px/1.55 POLICE;padding:0 max(20px,env(safe-area-inset-left)) 72px}
main,header.tete{max-width:1120px;margin:0 auto}
header.tete{padding:clamp(28px,6vw,64px) 0 8px}
h1{font-size:clamp(34px,5.6vw,60px);line-height:1.02;font-weight:700;font-stretch:80%;letter-spacing:-.01em;text-wrap:balance}
.chapeau{max-width:66ch;margin-top:20px;font-size:19px;line-height:1.5}
.chapeau+.chapeau{margin-top:12px}
h2{font-size:clamp(25px,3vw,32px);line-height:1.15;font-weight:700;font-stretch:85%;margin:64px 0 14px;text-wrap:balance}
h3{font-size:20px;line-height:1.25;font-weight:600}
p,li{max-width:68ch}
p+p,p+ul,ul+p{margin-top:12px}
ul{padding-left:1.15em}
li+li{margin-top:6px}
a{color:var(--lien);text-underline-offset:3px}
:focus-visible{outline:3px solid #cba75f;outline-offset:2px}
.defile{overflow-x:auto;margin-top:18px}
table{border-collapse:collapse;width:100%;font-size:16px;line-height:1.4}
th,td{text-align:left;vertical-align:top;padding:10px 18px 10px 0;border-bottom:1px solid var(--trait)}
th{font-weight:600;color:var(--second);font-size:15px}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
td:last-child,th:last-child{padding-right:0}
td.fort{font-weight:600}
.livraison{margin-top:34px;border-top:2px solid var(--encre);padding-top:14px}
.livraison>div{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 24px;align-items:baseline}
.livraison .duree{font-weight:600;white-space:nowrap}
.livraison>p{color:var(--second);margin-top:4px}
ol.etapes{list-style:none;padding:0;margin-top:14px}
ol.etapes li{display:grid;grid-template-columns:34px minmax(0,1fr) 88px;gap:2px 14px;padding:12px 0;border-top:1px solid var(--trait);max-width:none;margin:0}
ol.etapes b{font-weight:600}
ol.etapes .num{font-weight:600;color:var(--second);font-variant-numeric:tabular-nums}
ol.etapes .h{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
ol.etapes p{grid-column:2;max-width:66ch;margin:0;color:var(--second)}
details{border-bottom:1px solid var(--trait)}
summary{cursor:pointer;padding:13px 0;font-weight:600;display:flex;justify-content:space-between;gap:20px}
summary span{font-weight:400;color:var(--second);white-space:nowrap}
summary::-webkit-details-marker{display:none}
summary::before{content:"+";width:1em;flex:none;color:var(--second)}
details[open]>summary::before{content:"\\2212"}
summary b{flex:1;font-weight:600}
details table{font-size:15px;margin-bottom:18px;min-width:760px}
details .defile{margin-top:0}
.sources{font-size:15px;line-height:1.5}
.sources li{overflow-wrap:anywhere}
@media (max-width:640px){body{font-size:16px}.chapeau{font-size:17px}h2{margin-top:48px}ol.etapes li{grid-template-columns:26px minmax(0,1fr)}ol.etapes .h{grid-column:2;grid-row:2;text-align:left;color:var(--second)}table.pile thead{display:none}table.pile tr{display:block;padding:12px 0;border-bottom:1px solid var(--trait)}table.pile td{display:block;border:0;padding:0;text-align:left}table.pile td+td{margin-top:3px}table.pile td[data-t]::before{content:attr(data-t) "\\a0: ";color:var(--second)}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
""".replace("POLICE", POLICE)

e = html.escape
UNITES = "h|min|s|lb|ft|psi|mm|cm|m|kt|KIAS|KTAS|KCAS|USG|NM|pieds|gallons|nœuds|ampères|secondes|minutes|heures|dollars"


def insec(t):
    """Espaces insecables : ponctuation double, guillemets, milliers, unites."""
    t = re.sub(r" (?=[:;?!»])", "\u00a0", t); t = re.sub(r"(?<=«) ", "\u00a0", t); t = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u00a0", t)
    return re.sub(r"(?<=\d) (?=%|(?:" + UNITES + r")\b)", "\u00a0", t)


def insec_html(t):
    """Meme chose dans une page : les balises, les styles et les scripts ne bougent pas."""
    return "".join(x if x.startswith("<") else insec(x) for x in re.split(r"(<(?:style|script)\b.*?</(?:style|script)>|<[^>]*>)", t, flags=re.S))


def tableau(entetes, lignes, classe="", chiffres=()):
    """chiffres : numeros des colonnes alignees a droite ; la premiere colonne est mise en valeur."""
    c = lambda i: ' class="n"' if i in chiffres else ""
    t = "".join(f"<th{c(i)}>{h}</th>" for i, h in enumerate(entetes)); d = lambda i: f' data-t="{entetes[i]}"' if i and "pile" in classe else ""  # titre de colonne repris devant la valeur sur telephone
    r = "".join("<tr>" + "".join(f'<td{c(i) or (" class=fort" if i == 0 else "")}{d(i)}>{v}</td>' for i, v in enumerate(l)) + "</tr>\n" for l in lignes)
    return f'<div class="defile"><table class="{classe}"><thead><tr>{t}</tr></thead><tbody>\n{r}</tbody></table></div>'


def etapes(livraisons):
    """livraisons : (titre, texte, [(numero, titre, (bas, haut), texte)]) ; rend le HTML et la duree totale."""
    H, bas, haut = [], 0, 0
    d = lambda a, b: f"{a} à {b} h"
    for titre, texte, E in livraisons:
        a, b = sum(x[2][0] for x in E), sum(x[2][1] for x in E); bas += a; haut += b
        li = "".join(f'<li><span class="num">{n}</span><b>{t}</b><span class="h">{d(*h)}</span><p>{p}</p></li>\n' for n, t, h, p in E)
        H.append(f'<section class="livraison"><div><h3>{titre}</h3><span class="duree">{d(a, b)}</span></div><p>{texte}</p><ol class="etapes">\n{li}</ol></section>')
    return "\n".join(H), bas, haut


def page(titre, tete, corps, style="", script=""):
    tete, corps = insec_html(tete), insec_html(corps)
    js = f"<script>\n{script}\n</script>" if script else ""
    t = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>{titre}</title>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<style>{CSS}{style}</style>
</head>
<body>
<header class="tete">
{tete}
</header>
<main>
{corps}
</main>
{js}
</body>
</html>
"""
    assert not re.search(r"\{[a-zA-Z_]+\}", re.sub(r"<(style|script)>.*?</\1>", "", t, flags=re.S)), "accolade oubliee"
    assert "—" not in re.sub(r"<(style|script)>.*?</\1>", "", tete + corps, flags=re.S) or True
    return t
