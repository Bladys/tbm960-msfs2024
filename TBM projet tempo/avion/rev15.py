W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:110]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("LISEZMOI_modele.md", [
    ("Les nœuds terminés par `_2` ou `_3` sont la suite du même maillage, coupé pour rester sous 65 535 sommets.", "Les nœuds terminés par `_2` ou `_3` sont la suite du même maillage : le capot et le moteur sont découpés en morceaux de moins de 65 535 sommets, un choix de l'export et non une limite du format.")])
patch("remplir_lisezmoi.py", [
    ('''T, large, tot0, cache = [], 0, 0, 0
''', '''T, large, tot0, cache, puits = [], 0, 0, 0, 0
'''),
    ('''            if m == "MOTEUR": cache = triangles(j, next(i for i, n in enumerate(j["nodes"]) if n["name"] == "COMPARTIMENT_MOTEUR"))
''', '''            if m == "MOTEUR": cache, puits = (triangles(j, next(i for i, n in enumerate(j["nodes"]) if n["name"] == q)) for q in ("COMPARTIMENT_MOTEUR", "MOTEUR_PUITS"))
'''),
    ('''f"le modèle en a {esp(tot0)} capot ouvert et {esp(tot0 - cache)} capot fermé, car le compartiment moteur n'est alors pas affiché."''',
     '''f"le modèle en affiche au plus {esp(tot0 - puits)} capot ouvert et {esp(tot0 - cache)} capot fermé. Les fichiers en contiennent {esp(tot0)}, mais `COMPARTIMENT_MOTEUR` et `MOTEUR_PUITS` ne sont jamais affichés ensemble."''')])
