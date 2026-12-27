f = "Essais.cs"; t = open(f, encoding="utf-8").read()
def change(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:70]); t = t.replace(a, b)
change('if (O.ContainsKey("cap")) cap0 = O["cap"];', 'if (O.ContainsKey("cap")) cap0 = O["cap"]; bool lieu = O.ContainsKey("lat") && O.ContainsKey("lon"); if (lieu) { lat0 = O["lat"]; lon0 = O["lon"]; }')
change('Evt("PARKING_BRAKE_SET", 0); Evt("FLAPS_SET", 0); return true;', 'Evt("PARKING_BRAKE_SET", 0); Evt("FLAPS_SET", 0); return !lieu || Retour();')
open(f, "w", encoding="utf-8").write(t)
