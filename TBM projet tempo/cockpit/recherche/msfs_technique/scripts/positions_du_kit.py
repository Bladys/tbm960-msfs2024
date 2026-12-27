# Pour chaque fonction *_Settings_Config et *_Config_Parameters du kit : noms de positions attendus, variables et événements employés.
import glob, re, json, sys
K = "C:/MSFS 2024 SDK/ModelBehaviorDefs/Asobo_EX1/"
fn = {}
for f in glob.glob(K + "**/*.xml", recursive=True):
    t = open(f, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r'<ParametersFn\s+Name="([^"]+)"[^>]*>(.*?)</ParametersFn>', t, re.S):
        fn[m.group(1)] = (f.replace("\\", "/").replace(K, ""), m.group(2))
def lit(n, vus=()):
    if n not in fn or n in vus: return set(), set(), set(), set()
    f, c = fn[n]
    pos = set(re.findall(r"<POS_([A-Z0-9_]+?)_(?:CODE|CHECK)>", c))
    typ = set(re.findall(r"<VALUE_TYPE>([^<]+)<", c))
    var = set(re.findall(r"\(A:([^,)#]+?)(?::#[^,)]*)?,", c)) | set(re.findall(r"<SIMVAR[A-Z_]*>([^<#]+?)(?::#[^<]*)?<", c))
    evt = set(re.findall(r"K:(?:\d:)?([A-Z0-9_]+)", c))
    for s in re.findall(r'<UseParametersFn\s+Name="([^"]+)"', c):
        p2, t2, v2, e2 = lit(s, vus + (n,))
        pos |= p2; typ |= t2; var |= v2; evt |= e2
    return pos, typ, var, evt
out = {}
for n in sorted(fn):
    if n.endswith("_Settings_Config") or n.endswith("_Config_Parameters"):
        p, t, v, e = lit(n)
        out[n] = {"fichier": fn[n][0], "positions": sorted(p), "type_de_valeur": sorted(t), "variables": sorted(v)[:12], "evenements": sorted(e)[:14]}
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out))
a = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/brouillon/attribution.json", encoding="utf-8"))
for r in sorted({x["reglage_du_kit"] for x in a["commandes"] if x["reglage_du_kit"]} | {"ASOBO_Line_Breaker_Settings_Config", "ASOBO_Battery_State_Settings_Config", "ASOBO_External_Power_State_Settings_Config", "ASOBO_Generator_State_Settings_Config", "ASOBO_Circuit_Switch_Settings_Config", "ASOBO_Landing_Light_State_Settings_Config", "ASOBO_Taxi_Light_State_Settings_Config"}):
    o = out.get(r)
    print(r, "|", o and o["positions"], "|", o and o["type_de_valeur"], "|", o and o["variables"][:5], "|", o and o["evenements"][:6])
