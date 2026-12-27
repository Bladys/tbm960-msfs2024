# Retouches des morceaux existants : 1_base.js, 2b_simbrief.js. Chaque remplacement doit trouver son texte une fois et une seule.
import pathlib, os
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2" / "source"
def retouche(nom, liste):
    f = S / nom; t = f.read_text(encoding="utf-8")
    for avant, apres in liste:
        assert t.count(avant) == 1, (nom, t.count(avant), avant[:90])
        t = t.replace(avant, apres)
    n = f.with_name(nom + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, "ok")

retouche("1_base.js", [
 (" * Option : ?page=1 a 8 ouvre une page precise", " * Option : ?page=1 a 9 ouvre une page precise"),
 ("	const LARGEUR = 1464, HAUTEUR = 984;\n", "	const LARGEUR = 1464, HAUTEUR = 984;\n\n	/* rang des pages dans le menu, valeur de TAB_PAGE */\n	const PAGE = { accueil: 1, vol: 2, moteur: 3, masse: 4, sol: 5, entretien: 6, vibrations: 7, perfs: 8, reglages: 9 };\n"),
 ("		capVrai: [\"PLANE HEADING DEGREES TRUE\", \"degrees\", 10], separateur: [\"ENG ANTI ICE:1\", \"bool\", 10]\n",
  "		capVrai: [\"PLANE HEADING DEGREES TRUE\", \"degrees\", 10], separateur: [\"ENG ANTI ICE:1\", \"bool\", 10],\n		qnh: [\"SEA LEVEL PRESSURE\", \"millibars\", 10], lat: [\"PLANE LATITUDE\", \"degrees\", 10], lon: [\"PLANE LONGITUDE\", \"degrees\", 10],\n		/* identifiant SimBrief, personnel : lu pour la demande et la page Settings seulement, jamais dans un message ni dans le journal */\n		simbrief: [PRE + \"SIMBRIEF_ID\", \"number\", 10]\n"),
 ("		poser(cle, valeur) { this.v[cle] = valeur; this.garde[cle] = this.image + 4; }\n",
  "		poser(cle, valeur) { this.v[cle] = valeur; this.garde[cle] = this.image + 4; }\n		/* ce que le jeu a vraiment garde, sans tenir compte d'une valeur posee */\n		relire(cle) { delete this.garde[cle]; this.lireUne(cle); return this.v[cle]; }\n"),
 ("	function deux(n) { return (n < 10 ? \"0\" : \"\") + n; }\n",
  "	function deux(n) { return (n < 10 ? \"0\" : \"\") + n; }\n\n	const connu = x => typeof x === \"number\" && isFinite(x);\n\n	/* cran suivant (s = 1) ou precedent (s = -1) d'une graduation de pas a : 487 avec un pas de 10 donne 490 ou 480 */\n	const cran = (x, a, s) => (s > 0 ? Math.floor(x / a + 0.001) + 1 : Math.ceil(x / a - 0.001) - 1) * a;\n\n	/* texte coupe a n signes */\n	const couper = (t, n) => t.length > n ? t.slice(0, n - 3).replace(/[ ,.]+$/, \"\") + \"...\" : t;\n"),
])

retouche("2b_simbrief.js", [
 ("	 * repartir(opts)         voir au-dessus de la fonction\n", "	 * repartir(opts)         voir au-dessus de la fonction\n	 * controler(opts)        meme resultat pour une charge deja en place, sans rien deplacer : { postes (8 masses, lb), gallons, etapeLb, roulageLb }\n"),
 ("""			const utile = borne(lu("gallons") || 0, 2 * RESERVOIR, d => "Fuel: " + gallonsUS(d) + " over the tanks, not loaded"), F = utile * DENSITE;
			if (lu("gallons") === null) { alertes.push("No fuel quantity: checked with empty tanks"); }
			[["passagers", "No passenger count: none loaded"], ["bagages", "No baggage weight: none loaded"], ["roulageLb", "No taxi fuel: takeoff checked at ramp weight"], ["etapeLb", "No trip fuel: landing checked at takeoff weight"]]
				.forEach(q => { if (lu(q[0]) === null) { notes.push(q[1]); } });
			const besoin = (lu("roulageLb") || 0) + (lu("etapeLb") || 0), roulage = Math.min(lu("roulageLb") || 0, F), etape = Math.min(lu("etapeLb") || 0, F - roulage);
			if (besoin > F + 0.5) { alertes.push("Fuel short by " + livres(besoin - F) + " for taxi and trip"); }
""", """			const Q = doser(lu, borne, alertes, notes, [["passagers", "No passenger count: none loaded"], ["bagages", "No baggage weight: none loaded"]]), utile = Q.utile, F = Q.F, roulage = Q.roulage, etape = Q.etape;
"""),
 ("""			/* limites depassees. Au-dessus de 7394 lb""", """			depassements(x.E, alertes);
			const E = x.E, P = x.P, rangee = (i, nom) => { const k = x.assis.filter(p => p === i || p === i + 1).length; return k ? [k + nom] : []; };
			if (n) { notes.push("Passengers: " + rangee(2, " mid").concat(rangee(4, " rear"), x.assis.indexOf(1) < 0 ? [] : ["1 in the copilot seat"]).join(", ")); }
			if (n && n < 5 && x.assis.indexOf(1) >= 0) { notes.push("Copilot seat used for the C.G., cabin seats free"); }
			if (bagages) { notes.push("Baggage: " + masse(P[7]) + " FWD, " + masse(P[6]) + " AFT"); }
			return rendre(P, E, utile, alertes, notes);
		}

		/* carburant : ce qui tient dans les reservoirs, puis ce qui est brule au roulage et en route */
		function doser(lu, borne, alertes, notes, absents) {
			const utile = borne(lu("gallons") || 0, 2 * RESERVOIR, d => "Fuel: " + gallonsUS(d) + " over the tanks, not loaded"), F = utile * DENSITE;
			if (lu("gallons") === null) { alertes.push("No fuel quantity: checked with empty tanks"); }
			absents.concat([["roulageLb", "No taxi fuel: takeoff checked at ramp weight"], ["etapeLb", "No trip fuel: landing checked at takeoff weight"]]).forEach(q => { if (lu(q[0]) === null) { notes.push(q[1]); } });
			const besoin = (lu("roulageLb") || 0) + (lu("etapeLb") || 0), roulage = Math.min(lu("roulageLb") || 0, F), etape = Math.min(lu("etapeLb") || 0, F - roulage);
			if (besoin > F + 0.5) { alertes.push("Fuel short by " + livres(besoin - F) + " for taxi and trip"); }
			return { utile: utile, F: F, roulage: roulage, etape: etape };
		}

		function depassements(E, alertes) {
			/* limites depassees. Au-dessus de 7394 lb"""),
 ("""			const E = x.E, admise = cg =>""", """			const admise = cg =>"""),
 ("""			});

			const P = x.P, rangee = (i, nom) => { const k = x.assis.filter(p => p === i || p === i + 1).length; return k ? [k + nom] : []; };
			if (n) { notes.push("Passengers: " + rangee(2, " mid").concat(rangee(4, " rear"), x.assis.indexOf(1) < 0 ? [] : ["1 in the copilot seat"]).join(", ")); }
			if (n && n < 5 && x.assis.indexOf(1) >= 0) { notes.push("Copilot seat used for the C.G., cabin seats free"); }
			if (bagages) { notes.push("Baggage: " + masse(P[7]) + " FWD, " + masse(P[6]) + " AFT"); }
			const plein""", """			});
		}

		function rendre(P, E, utile, alertes, notes) {
			const plein"""),
 ("""		return { adresse: adresse, lire: lire, telecharger: telecharger, repartir: repartir };""", """		/* charge deja en place : les memes controles, sans rien deplacer ni limiter ; une masse au-dessus du maximum du poste est annoncee */
		function controler(opts) {
			const alertes = [], notes = [], lu = cle => typeof opts[cle] === "number" && isFinite(opts[cle]) && opts[cle] >= 0 ? opts[cle] : null;
			const borne = (x, maxi, dire) => { if (x > maxi + 1e-6) { alertes.push(dire(x - maxi)); return maxi; } return x; };
			const P = POSTES.map((p, i) => { const w = opts.postes[i]; return typeof w === "number" && isFinite(w) && w > 0 ? w : 0; });
			P.forEach((w, i) => { if (w > POSTES[i].max + 0.5) { alertes.push(POSTES[i].nom + ": " + livres(w - POSTES[i].max) + " over the " + (i < 6 ? "seat limit (estimated)" : "compartment limit")); } });
			const Q = doser(lu, borne, alertes, notes, []), E = etudier(P, Q.F, Q.roulage, Q.etape);
			depassements(E, alertes);
			return rendre(P, E, Q.utile, alertes, notes);
		}

		return { adresse: adresse, lire: lire, telecharger: telecharger, repartir: repartir, controler: controler };"""),
])
