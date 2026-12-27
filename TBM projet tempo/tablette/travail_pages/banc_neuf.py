# Banc d'essai : neuf pages, terrains, plans, etats a montrer.
import pathlib, os
D = pathlib.Path(__file__).resolve().parent.parent / "ecran2" / "essai"
def retouche(nom, liste):
    f = D / nom; t = f.read_text(encoding="utf-8")
    for a, b in liste:
        assert t.count(a) == 1, (nom, t.count(a), a[:100]); t = t.replace(a, b)
    n = f.with_name(nom + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, len(t))
retouche("index.html", [('<script src="avion.js"></script>\n', '<script src="faux_reseau.js"></script>\n<script src="avion.js"></script>\n<script src="etats.js"></script>\n')])
retouche("faux_msfs.js", [
 ('"AMBIENT WIND DIRECTION": "degrees", "PLANE HEADING DEGREES TRUE": "degrees", "ENG ANTI ICE:1": "bool"\n', '"AMBIENT WIND DIRECTION": "degrees", "PLANE HEADING DEGREES TRUE": "degrees", "ENG ANTI ICE:1": "bool", "SEA LEVEL PRESSURE": "millibars", "PLANE LATITUDE": "degrees", "PLANE LONGITUDE": "degrees"\n'),
 ('|PAYLOAD STATION WEIGHT:[1-8])$/;', '|PAYLOAD STATION WEIGHT:[1-8]|FUELSYSTEM TANK QUANTITY:[12])$/;'),
 ('		FAUX.v[k] = valeur;\n', '		/* le jeu borne les reservoirs a leur contenance ; FAUX.sourd : noms dont il ignore l\'ecriture */\n		if (FAUX.sourd && FAUX.sourd.test(k)) { return Promise.resolve(); }\n		FAUX.v[k] = /^FUELSYSTEM TANK/.test(k) ? Math.min(150.5, Math.max(0, valeur)) : valeur;\n'),
])
retouche("avion.js", [
 ('"PRESSURE ALTITUDE": 480, "AMBIENT TEMPERATURE": 9, "AMBIENT WIND VELOCITY": 11, "AMBIENT WIND DIRECTION": 250, "PLANE HEADING DEGREES TRUE": 265, "BRAKE PARKING POSITION": 1 });', '"PRESSURE ALTITUDE": 1050, "AMBIENT TEMPERATURE": 9, "AMBIENT WIND VELOCITY": 11, "AMBIENT WIND DIRECTION": 250, "PLANE HEADING DEGREES TRUE": 265, "BRAKE PARKING POSITION": 1, "SEA LEVEL PRESSURE": 1021, "PLANE LATITUDE": 43.1855, "PLANE LONGITUDE": -0.0028 });      /* Tarbes */'),
 ('"PRESSURE ALTITUDE": 28000, "AMBIENT TEMPERATURE": -41, "BRAKE PARKING POSITION": 0 }); }', '"PRESSURE ALTITUDE": 28000, "AMBIENT TEMPERATURE": -41, "BRAKE PARKING POSITION": 0, "PLANE LATITUDE": 48.84, "PLANE LONGITUDE": 2.33 }); }'),
])
retouche("banc.js", [
 ('&page=1..8  &avance=secondes  &fige=1  &unites=0..7  &appui=nom,nom : boutons presses avant l\'affichage */', '&page=1..9  &avance=secondes  &fige=1  &unites=0..7  &appui=nom,nom : boutons presses avant l\'affichage  &etat=nom : etat de etats.js, choisit lui-meme le cas et la page */'),
 ('{ HORLOGE.decal += 100; AVION.pas(0.1); BANC.i.doUpdate(); }\n};\n', '''{ HORLOGE.decal += 100; AVION.pas(0.1); MINUTERIES.passer(); BANC.i.doUpdate(); }
};
/* pareil, en laissant passer les promesses entre deux pas : pour les reponses du reseau et du jeu */
BANC.attendre = async function (ms) { for (let k = 0; k < Math.round(ms / 100); k++) { BANC.avancer(100); for (let i = 0; i < 12; i++) { await 0; } } };
'''),
 ('s = d.querySelector("[import-script]").getAttribute("import-script"), c =', 's = Array.from(d.querySelectorAll("[import-script]")).map(e => e.getAttribute("import-script")), c ='),
 ('	await new Promise((r, x) => { const j = document.createElement("script"); j.src = s; j.onload = r; j.onerror = x; document.head.appendChild(j); });\n', '	for (const u of s) { await new Promise((r, x) => { const j = document.createElement("script"); j.src = u; j.onload = r; j.onerror = x; document.head.appendChild(j); }); }\n	await FAUX.charger();\n'),
 ('	if (!PARAM.get("fige"))', '	if (PARAM.get("etat")) { await ETATS.aller(PARAM.get("etat"), Number(PARAM.get("unites")) || 0); }\n	if (!PARAM.get("fige"))'),
])
