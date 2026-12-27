import pathlib, os, sys
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2"
def retouche(nom, liste):
    f = S / nom; t = f.read_text(encoding="utf-8")
    for a, b, *n in liste:
        k = n[0] if n else 1
        assert t.count(a) == k, (nom, t.count(a), a[:110]); t = t.replace(a, b)
    n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, len(t))
retouche("source/2b_simbrief.js", [('annule: "Download cancelled"', 'annule: "Download canceled"')])
retouche("essai/verifie_simbrief.js", [('"Download cancelled"', '"Download canceled"', 2)])
retouche("source/2d_vol.js", [
 ("attend: 0, terrain: null, icao: \"\",", "attend: 0, terrain: null, conseil: \"\", icao: \"\","),
 ("altP: null, directe: false },\n		avion:", "altP: null, directe: false, altMain: false },\n		avion:"),
 ("""			const b = F.piste, c = p ? null : this.conseiller(terrain, F);
			b.terrain = terrain; b.icao = terrain.icao; b.source = source;
			this.poserPiste(F, p || c.p);
			this.dire(b, dit + (c ? ", " + c.pourquoi : ""), "leg");
		}
""", """			const b = F.piste, c = p ? null : this.conseiller(terrain, F);
			b.terrain = terrain; b.icao = terrain.icao; b.source = source; b.conseil = c ? dit : "";
			this.poserPiste(F, p || c.p);
			this.dire(b, dit + (c ? ", " + c.pourquoi : ""), "leg");
			this.airSuit(F);
		}
		/* le vent vient d'arriver : la piste conseillee suit, sauf si le pilote ou le plan l'a choisie */
		reconseiller(F) {
			const b = F.piste;
			if (!b.conseil || !b.terrain || b.attend) { return; }
			const c = this.conseiller(b.terrain, F);
			if (c.p.nom !== b.nom) { this.poserPiste(F, c.p); }
			this.dire(b, b.conseil + ", " + c.pourquoi, "leg");
		}
		/* l'avion est pose sur le terrain de la fiche, ou aucun terrain n'est encore choisi */
		surPlace(F) { const V = this.V, t = F.piste.terrain; return V.sol > 0.5 && (t ? milles(V.lat, V.lon, t.lat, t.lon) < 5 : !F.piste.icao); }
		/* l'air suit le terrain : la meteo du simulateur est redemandee pour le nouveau terrain, et l'altitude-pression de l'avion ne sert que la ou il est */
		airSuit(F) {
			const a = F.air, ici = this.surPlace(F);
			if (a.autour && ici) { a.icao = F.piste.icao; return; }
			if (a.source === "sim" && a.icao !== F.piste.icao) { this.airSim(F); }
			else if (a.source === "main" && a.autour) { a.autour = false; if (!a.altMain) { a.directe = false; a.altP = null; } }
		}
"""),
 ("choisirPiste(p) { const b = this.ici.piste; this.poserPiste(this.ici, p); this.dire(b, \"Your choice\", \"leg\"); }", "choisirPiste(p) { const b = this.ici.piste; b.conseil = \"\"; this.poserPiste(this.ici, p); this.dire(b, \"Your choice\", \"leg\"); }"),
 ("b.terrain = null; b.icao = T.icao;", "b.terrain = null; b.conseil = \"\"; b.icao = T.icao;"),
 ("""					this.dire(b, r.erreur, "ambre");
					return;
""", """					this.dire(b, r.erreur, "ambre");
					this.airSuit(F);
					return;
"""),
 ("""		airSim() {
			const F = this.ici, a = F.air, b = F.piste, V = this.V, t = b.terrain;
			if (V.sol > 0.5 && (t ? milles(V.lat, V.lon, t.lat, t.lon) < 5 : !b.icao)) {
""", """		airSim(fiche) {
			const F = fiche || this.ici, a = F.air, b = F.piste, V = this.V;
			if (this.surPlace(F)) {
"""),
 ("altP: Math.round(V.altP), directe: true });\n", "altP: Math.round(V.altP), directe: true, altMain: false });\n"),
 ("""				this.dire(a, "Air around the airplane" + (V.zulu > 0 ? ", " + heureZ(V.zulu) : ""), "leg");
				return;
""", """				this.dire(a, "Air around the airplane" + (V.zulu > 0 ? ", " + heureZ(V.zulu) : ""), "leg");
				this.reconseiller(F);
				return;
"""),
 ("""			const icao = b.icao, j = this.attendre(a, "METAR " + icao + "...");
			Terrains.metar(icao, r => this.recu(a, j, r.erreur, () => this.poserMetar(a, r.metar, "sim", icao)));
""", """			const icao = b.icao, j = this.attendre(a, "METAR " + icao + "...");
			/* la meteo d'un autre terrain ne reste pas en attendant celle-ci ; ce que le pilote a tape reste */
			if (a.source !== "main" && (a.icao !== icao || a.autour)) { Object.assign(a, { source: "sim", icao: icao, autour: false, de: null, vent: null, rafales: null, variable: false, axe: null, travers: null, composantes: false, temp: null, qnh: null, altP: null, directe: false, altMain: false }); }
			Terrains.metar(icao, r => this.recu(a, j, r.erreur, () => this.poserMetar(F, r.metar, "sim", icao)));
"""),
 ("""			this.poserMetar(a, lireMetar(T.metar), "plan", T.icao);
""", """			this.poserMetar(F, lireMetar(T.metar), "plan", T.icao);
"""),
 ("""		poserMetar(a, m, source, icao) {
			Object.assign(a, {""", """		poserMetar(F, m, source, icao) {
			const a = F.air;
			Object.assign(a, {"""),
 ("""temp: m.temperature, qnh: m.qnh, altP: null, directe: false });
			this.dire(a, "METAR " + icao + (m.heure ? " " + m.heure.slice(0, 2) + ":" + m.heure.slice(2) : "") + (source === "sim" ? ", real weather" : ", from the plan"), "leg");
""", """temp: m.temperature, qnh: m.qnh, altP: null, directe: false, altMain: false });
			this.dire(a, "METAR " + icao + (m.heure ? " " + m.heure.slice(0, 2) + ":" + m.heure.slice(2) : "") + (source === "sim" ? ", real weather" : ", from the plan"), "leg");
			this.reconseiller(F);
"""),
 ("""			b.source = "main";
			this.dire(b, "Set by hand", "cyan");
""", """			if (bloc === "piste") { b.conseil = ""; }
			b.source = "main";
			this.dire(b, "Set by hand", "cyan");
"""),
 ("""			if (cle === "altP") { this.ici.air.directe = true; }
			if (cle === "qnh") { this.ici.air.directe = false; }
""", """			if (cle === "altP") { this.ici.air.directe = this.ici.air.altMain = true; }
			if (cle === "qnh") { this.ici.air.directe = this.ici.air.altMain = false; }
"""),
])
retouche("source/3a_saisie.js", [
 ("""				f.signeVu = new Vu(f.signe.e, false); f.pointVu""", """				f.toutVu = new Vu(touche(40, 204 + 3 * 92, 180, 84, "tout", "Clear", () => this.vider()).e, false);
				f.signeVu = new Vu(f.signe.e, false); f.pointVu"""),
 ("f.pointVu.mettre(!!o.point && !o.signe);", "f.pointVu.mettre(!!o.point && !o.signe); f.toutVu.mettre(!o.signe && !o.point);"),
 ("nom = milliers(a) + \" to \" + milliers(b) + (u ? \" \" + u : \"\");", "nom = milliers(a) + \" to \" + milliers(b) + (u && u !== \"\\u00b0\" ? \" \" : \"\") + u;"),
])
retouche("source/3b_vol.js", [
 ("""() => { if (T.vol.occupe || T.V.simbrief > 0) { this.demander(); } else { T.ouvrirTiers(); } }, "danger");""", """() => { if (this.versReglages()) { T.ouvrirTiers(); } else { this.demander(); } }, "danger");"""),
 ("""		demander() {
			const T = this.T, F = T.vol;
""", """		/* vrai si le grand bouton ouvre les reglages : pas d'identifiant, ou SimBrief ne le connait pas */
		versReglages() { const F = this.T.vol; return !F.occupe && (!(this.T.V.simbrief > 0) || /Pilot ID/.test(F.erreur)); }
		demander() {
			const T = this.T, F = T.vol;
"""),
 ("""F.occupe ? "This takes up to 20 seconds." : id ? "Create your flight on simbrief.com, then import it here." : "Enter your SimBrief ID once:\\nSettings, 3rd Party Programs, SimBrief ID.");""", """F.occupe ? "This takes up to 20 seconds." : !id ? "Enter your SimBrief ID once:\\nSettings, 3rd Party Programs, SimBrief ID." : /Pilot ID/.test(F.erreur) ? "Check it in Settings, 3rd Party Programs." : /^No (connection|reply)/.test(F.erreur) ? "Check your internet connection, then try again." : "Create your flight on simbrief.com, then import it here.");"""),
 ("""this.grand.mettre(F.occupe ? "Cancel" : id ? "Import from SimBrief" : "Open settings");""", """this.grand.mettre(F.occupe ? "Cancel" : this.versReglages() ? "Open settings" : "Import from SimBrief");"""),
 ("""			this.debut = 0;
			this.titre = new Texte(r, "t32 gras g", 8, 0, 520, 64);""", """			this.debut = 0;
			this.jeton = 0;
			this.titre = new Texte(r, "t32 gras g", 8, 0, 520, 64);"""),
 ("ouvrir() { this.cle = \"\";", "ouvrir() { this.jeton++; this.cle = \"\";"),
 ("""			this.verifie = true;
			this.cle = "";
			T.ecrireCharge(postes, gallons, ecarts => {
				this.verifie = false;
""", """			/* le panneau peut etre ferme, ou rouvert, avant la reponse : le resultat est dit quand meme */
			const jeton = this.jeton;
			this.verifie = true;
			this.cle = "";
			T.ecrireCharge(postes, gallons, ecarts => {
				if (jeton !== this.jeton || !T.panneauOuvert) { T.dire(ecarts.length ? "The simulator did not take every value." : "Loaded and checked.", ecarts.length ? "refus" : "bon"); return; }
				this.verifie = false;
"""),
 ("""			[R.roulage, R.decollage, R.atterrissage, R.sans].forEach((q, i) => {""", """			let depasse = false;
			[R.roulage, R.decollage, R.atterrissage, R.sans].forEach((q, i) => {"""),
 ("""				l.t[0].mettre(avant[i] === null ?""", """				depasse = depasse || hors || q.total > l.max + 1e-6;
				l.t[0].mettre(avant[i] === null ?"""),
 ("this.pDec.etat.mettre(R.alertes.length ? \"hors\" : \"bon\");", "this.pDec.etat.mettre(depasse ? \"hors\" : \"bon\");"),
 ("""			if (plan) { A.push([v.copilote ? "Pilot and copilot are not part of the SimBrief payload" : "Copilot seat left free: SimBrief counts passengers only", "leg"]); }
			if (plan && C.fret) {""", """			if (plan && C.mode !== CARBURANT && !(P.postes[1] > 0)) { A.push(["Copilot seat left free: SimBrief counts passengers only", "leg"]); }
			if (plan && C.mode !== CARBURANT && C.fret) {"""),
 ("""this.etat.mettre(this.verifie ? "Checking..." : "", "cyan");""", """this.etat.mettre(this.verifie ? "Checking..." : depasse ? "Outside manual limits" : "", this.verifie ? "cyan" : "ambre");"""),
])
retouche("source/3c_perfs.js", [
 ("""this.dDe[3].titre.mettre(a.axe < 0 ? "Tailwind" : "Headwind"); this.dDe[3].v.mettre(ou(a.axe, x => Math.abs(Math.round(x)) + " kt"), "blanc");""", """this.dDe[3].v.mettre(ou(a.axe, x => Math.round(x) + " kt" + (x < 0 ? ", tail" : "")), a.axe < 0 ? "ambre" : "blanc");"""),
 ("""			else { mot = reste.shift(); ton = R.etat === "juste" ? "ambre" : "rouge"; }
""", """			else if (R.etat === "juste") { reste.length = 0; mot = "Short margin: " + milliers(Math.floor(nLongueur(R.marge))) + " " + uniteLongueur() + " (+" + Math.floor(R.margePourcent) + "%), below 15%"; ton = "ambre"; }
			else { mot = reste.shift(); ton = "rouge"; }
"""),
 ("""			const N = reste.map(t => [t, R.etat === "non" ? "rouge" : "ambre"]);
""", """			const N = reste.map(t => [t, "rouge"]);
			if (bon && R.etat === "juste") { N.push(["The 15% margin is not in the manual: your call", "leg"]); }
"""),
 ("if (a.icao && b.icao && a.icao !== b.icao) {", "if (a.source !== \"main\" && a.icao && b.icao && a.icao !== b.icao) {"),
 ("""			if (b.etat === 0 && !b.etatMain && connu(b.longueur)) { N.push(["Runway counted as dry: check it yourself", "leg"]); }
""", """			if (b.etat !== null && !b.etatMain && connu(b.longueur)) { N.push(["Runway counted as " + (b.etat === 0 ? "dry" : PISTES[b.etat][0].toLowerCase()) + ": check it yourself", "leg"]); }
"""),
])
retouche("source/3d_reglages.js", [
 ("""			bt(400, 178, "supprimer",""", """			this.supprimer = bt(400, 178, "supprimer","""),
 ("""		oublier() { this.T.vol.verdict = null; this.texte = ""; this.clair = false; }""", """		oublier() { const F = this.T.vol; F.verdict = null; F.erreur = ""; F.version++; this.texte = ""; this.clair = false; }"""),
 ("""[agePlan(p.date, Date.now() / 1000)[0] + ", not imported yet", "leg"]] : [[couper(r.erreur, 40), "ambre"]];""", """[agePlan(p.date, Date.now() / 1000)[0].replace(/^./, c => c.toUpperCase()) + ", not imported yet", "leg"]] : [[couper(r.erreur, 40), "ambre"], [/Pilot ID/.test(r.erreur) ? "Check the digits, then save them again." : "", "blanc"]];"""),
 ("""			this.verifier.mettre(F.occupe""", """			this.supprimer.etat.mettre(s ? "" : "gris");
			this.verifier.mettre(F.occupe"""),
])
retouche("essai/etats.js", [
 ("""	L["vol-effacer"] =""", """	L["vol-meteo-taf"] = { page: 2, reseau: "long", faire: plan(E => E.appuyer("vol-onglet-3")) };
	L["vol-effacer"] ="""),
 ("""	perf("juste",""", """	perf("ailleurs", async E => { await E.appuyer("perfs-terrain"); await E.taper("LFPB"); await E.appuyer("clavier-ok"); await BANC.attendre(1500); });
	perf("plan-ailleurs", async E => { await E.appuyer("perfs-terrain"); await E.taper("XCRT"); await E.appuyer("clavier-ok"); await BANC.attendre(1500); await E.appuyer("perfs-air-source-1", "perfs-de"); await E.taper("320"); await E.appuyer("clavier-ok", "perfs-vent"); await E.taper("5"); await E.appuyer("clavier-ok", "perfs-temp-plus", "perfs-qnh-plus"); });
	perf("juste","""),
])
