	/* ============================== 9 bis. SimBrief ============================== */

	/*
	 * Lit un plan de vol SimBrief, puis place sa charge dans l'avion. Rien n'est ecrit dans le simulateur ici : la page montre le resultat, puis l'ecrit.
	 * Forme des reponses et sources : ../recherche_simbrief.md, partie 6. Essais : essai/verifie_simbrief.js.
	 * L'identifiant SimBrief est personnel : il ne va que dans l'adresse de la demande, jamais dans un message, dans le journal ni dans le plan rendu.
	 *
	 * adresse(id)            adresse de la demande ; "" si l'identifiant n'est pas fait de 1 a 9 chiffres (0 = aucun)
	 * lire(texte)            { erreur: "" ou texte anglais court, plan: null ou Plan }
	 * attente()              ms a laisser passer avant la prochaine demande, 0 si elle peut partir
	 * telecharger(id, fini)  fini({ erreur, plan }) est appele une fois et une seule, toujours apres le retour de telecharger, meme apres une annulation ; rend la fonction qui annule
	 * repartir(opts)         voir au-dessus de la fonction
	 * controler(opts)        meme resultat pour une charge deja en place, sans rien deplacer : { postes (8 masses, lb), gallons, etapeLb, roulageLb }
	 *
	 * Plan : masses en livres, null pour toute donnee absente (en JavaScript null + null = 0 : verifier avant d'additionner). Textes sur une ligne, coupes a 2000 signes.
	 *   vol (indicatif), immat, type, date (fabrication du plan, s depuis 1970), uniteRecue ("lb" ou "kg"), route, niveau (ft), distance (nm, le long de la route), duree et bloc (s),
	 *   ventMoyen (kt, + de face), ecartIsa (deg C), passagers, massePassager (une personne, sans bagage), bagages (total), fret, charge (total annonce par le plan, a comparer),
	 *   depart, arrivee, degagement (le premier, ou null) : { icao, nom, piste, altitude (ft), lat, lon, metar, taf }
	 *   masses : { vide, sans, decollage, atterrissage, maxSans, maxDecollage, maxAtterrissage } ; ces limites sont celles du profil SimBrief, pas celles du manuel
	 *   carburant : { bloc (roulage compris), roulage, etape, degagement, reserve, imprevu, extra, mini (au decollage), atterrissage }
	 *   points : [{ nom, type, voie, niveau (ft), distance (nm, troncon qui finit au point), temps (s depuis le decollage), carburant (lb restant), cap (magnetique), ventDe, vent (kt) }], [] si absents
	 */
	const SimBrief = (function () {
		const ATTENTE = 20000, ECART = 5000;      /* ms : reponse attendue au plus, temps entre deux demandes au moins */
		/* gallons inutilisables de chaque reservoir [O 2.3.2] ; livres par gallon : valeur du jeu [M] et de chargement() ; l'echelle de la figure 6.4.4 du manuel donne 6,67 */
		const INUTILISABLE = 4.5, DENSITE = 6.7;
		const DIT = {
			identifiant: "Enter your SimBrief Pilot ID first", inconnu: "SimBrief does not know this Pilot ID", aucun: "No flight plan on SimBrief: generate one first",
			incomplet: "Flight plan without departure or destination", unite: "Flight plan without a weight unit", illisible: "SimBrief reply cannot be read", erreur: "SimBrief reported an error",
			reseau: "No connection to SimBrief", delai: "No reply from SimBrief after 20 s", occupe: "Download already in progress", annule: "Download canceled"
		};
		const refus = texte => ({ erreur: texte, plan: null });

		/* ---- lecture : json=1 (tout en texte, vides en {}) et json=v2 (listes directes, dates ISO, durees HH:MM:SS) ---- */
		const objet = x => x !== null && typeof x === "object" && !Array.isArray(x);
		const section = (o, nom) => objet(o[nom]) ? o[nom] : {};
		const premier = x => Array.isArray(x) ? x[0] : x;
		/* texte sur une seule ligne ; null si absent, vide, {} ou [] */
		function mot(x) {
			const t = typeof x === "string" ? x : typeof x === "number" && isFinite(x) ? String(x) : "";
			return t.replace(/[\u0000-\u001f\u007f\s]+/g, " ").trim().slice(0, 2000) || null;
		}
		/* nombre, ou texte qui n'est qu'un nombre ; P et M sont les signes des plans : "M010" = -10 = vent de face */
		function nombre(x) {
			if (typeof x === "number") { return isFinite(x) ? x : null; }
			const m = typeof x === "string" ? /^\s*([-+PM]?)(\d+\.?\d*|\.\d+)\s*$/.exec(x) : null;
			if (!m) { return null; }
			const n = Number(m[2]);
			return n > 0 && (m[1] === "-" || m[1] === "M") ? -n : n;
		}
		const positif = x => { const n = nombre(x); return n !== null && n >= 0 ? n : null; };
		function duree(x) {
			const m = typeof x === "string" ? /^\s*(\d{1,3}):([0-5]\d):([0-5]\d)\s*$/.exec(x) : null;
			return m ? Number(m[1]) * 3600 + Number(m[2]) * 60 + Number(m[3]) : positif(x);
		}
		/* secondes depuis 1970, ou ISO 8601 lu a la main : sans fuseau, les vieux moteurs ne sont pas d'accord entre eux ; ici c'est du temps universel */
		function instant(x) {
			const m = typeof x === "string" ? /^\s*(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d)(?::(\d\d)(?:\.\d+)?)?\s*(?:Z|([-+])(\d\d):?(\d\d))?\s*$/i.exec(x) : null;
			if (!m) { const n = positif(x); return n !== null && n > 1e9 && n < 1e10 ? n : null; }
			const q = m.map(v => Number(v) || 0);
			if (q[2] < 1 || q[2] > 12 || q[3] < 1 || q[3] > 31 || q[4] > 23 || q[5] > 59 || q[6] > 59) { return null; }
			return Date.UTC(q[1], q[2] - 1, q[3], q[4], q[5], q[6]) / 1000 - (m[7] === "-" ? -1 : 1) * (q[8] * 3600 + q[9] * 60);
		}
		function terrain(a, metar, taf) {
			if (!objet(a) || !mot(a.icao_code)) { return null; }
			return {
				icao: mot(a.icao_code).toUpperCase(), nom: mot(a.name), piste: mot(a.plan_rwy), altitude: nombre(a.elevation), lat: nombre(a.pos_lat), lon: nombre(a.pos_long),
				metar: mot(a.metar) || mot(metar), taf: mot(a.taf) || mot(taf)
			};
		}

		function lire(texte) {
			let o = null;
			try { o = JSON.parse(texte); } catch (e) { return refus(DIT.illisible); }
			if (!objet(o) || !(o.fetch || o.origin)) { return refus(DIT.illisible); }
			const statut = mot(section(o, "fetch").status);
			if (statut && !/^success/i.test(statut)) { return refus(/unknown user/i.test(statut) ? DIT.inconnu : /no flight ?plan/i.test(statut) ? DIT.aucun : DIT.erreur); }
			const G = section(o, "general"), A = section(o, "aircraft"), W = section(o, "weights"), F = section(o, "fuel"), T = section(o, "times"), M = section(o, "weather");
			const depart = terrain(o.origin, M.orig_metar, M.orig_taf), arrivee = terrain(o.destination, M.dest_metar, M.dest_taf);
			if (!depart || !arrivee) { return refus(depart || arrivee ? DIT.incomplet : DIT.aucun); }
			/* sans unite, un chiffre peut etre faux du simple au double : pas de plan */
			const u = /^(lb|kg)s?$/i.exec(mot(section(o, "params").units) || "");
			if (!u) { return refus(DIT.unite); }
			const unite = u[1].toLowerCase(), lb = x => { const n = positif(x); return n === null ? null : unite === "kg" ? n / KILO : n; };

			/* cargo = bagages + fret, payload = passagers x masse + cargo (reponses du support, partie 6). Sans fret connu, tout le cargo est compte en bagages.
			   Si les deux nombres de passagers different, on garde celui qui retombe sur la charge annoncee */
			const cargo = lb(W.cargo), fret = lb(W.freight_added), charge = lb(W.payload), massePassager = lb(W.pax_weight), sac = lb(W.bag_weight), sacs = positif(W.bag_count);
			const prevus = positif(W.pax_count), reels = positif(W.pax_count_actual), ecart = n => Math.abs(n * massePassager + cargo - charge);
			const reelsMieux = prevus === null || (reels !== null && massePassager !== null && cargo !== null && charge !== null && ecart(reels) < ecart(prevus));
			const vent = nombre(G.avg_wind_comp), compagnie = (mot(G.icao_airline) || "") + (mot(G.flight_number) || "");
			let L = objet(o.navlog) ? o.navlog.fix : o.navlog;
			L = Array.isArray(L) ? L : [L];
			return {
				erreur: "",
				plan: {
					vol: mot(section(o, "atc").callsign) || compagnie || null, immat: mot(A.reg), type: mot(A.icaocode) || mot(A.icao_code), date: instant(section(o, "params").time_generated), uniteRecue: unite,
					depart: depart, arrivee: arrivee, degagement: terrain(premier(o.alternate), premier(M.altn_metar), premier(M.altn_taf)),
					route: mot(G.route), niveau: positif(G.initial_altitude), distance: positif(G.route_distance), duree: duree(T.est_time_enroute), bloc: duree(T.est_block),
					ventMoyen: vent === null ? null : 0 - vent, ecartIsa: nombre(G.avg_temp_dev),
					passagers: reelsMieux ? reels : prevus, massePassager: massePassager, bagages: cargo !== null && cargo >= fret ? cargo - fret : sacs !== null && sac !== null ? sacs * sac : null, fret: fret, charge: charge,
					masses: { vide: lb(W.oew), sans: lb(W.est_zfw), decollage: lb(W.est_tow), atterrissage: lb(W.est_ldw), maxSans: lb(W.max_zfw), maxDecollage: lb(W.max_tow), maxAtterrissage: lb(W.max_ldw) },
					carburant: {
						bloc: lb(F.plan_ramp), roulage: lb(F.taxi), etape: lb(F.enroute_burn), degagement: lb(F.alternate_burn), reserve: lb(F.reserve), imprevu: lb(F.contingency), extra: lb(F.extra),
						mini: lb(F.min_takeoff), atterrissage: lb(F.plan_landing)
					},
					points: L.filter(p => objet(p) && (mot(p.ident) || mot(p.name))).map(p => ({
						nom: mot(p.ident) || mot(p.name), type: mot(p.type), voie: mot(p.via_airway), niveau: nombre(p.altitude_feet), distance: positif(p.distance), temps: duree(p.time_total),
						carburant: lb(p.fuel_plan_onboard), cap: positif(p.heading_mag), ventDe: positif(p.wind_dir), vent: positif(p.wind_spd)
					}))
				}
			};
		}

		/* ---- telechargement ---- */
		let enCours = null, derniere = -ECART;

		function adresse(id) { return /^[1-9]\d{0,8}$/.test(String(id).trim()) ? "https://www.simbrief.com/api/xml.fetcher.php?userid=" + String(id).trim() + "&json=1" : ""; }

		/* ms a laisser passer avant la prochaine demande ; 0 : tout de suite */
		function attente() { const r = derniere + ECART - Date.now(); return r > 0 && r <= ECART ? r : 0; }

		function telecharger(id, fini) {
			let x = null, garde = 0, rendu = false;
			/* la premiere issue compte, les suivantes sont ignorees. fini est appele juste apres, jamais pendant l'appel de telecharger : la page recevrait sa reponse avant la fonction qui annule */
			const rendre = r => {
				if (rendu) { return; }
				rendu = true;
				clearTimeout(garde);
				if (enCours === rendre) { enCours = null; }
				setTimeout(() => fini(r), 0);
			};
			const couper = () => { if (x) { try { x.abort(); } catch (e) { /* deja finie */ } } };
			const annuler = () => { if (!rendu) { rendre(refus(DIT.annule)); couper(); } };
			const url = adresse(id), t = Date.now(), reste = derniere + ECART - t;
			if (!url || enCours || (reste > 0 && reste <= ECART)) {
				rendre(refus(!url ? DIT.identifiant : enCours ? DIT.occupe : "Wait " + Math.ceil(reste / 1000) + " s before the next download"));
				return annuler;
			}
			enCours = rendre;
			derniere = t;
			garde = setTimeout(() => { rendre(refus(DIT.delai)); couper(); }, ATTENTE);
			/* une erreur HTTP a aussi un corps : SimBrief y dit pourquoi. Sans code HTTP, il n'y a pas eu de reponse */
			const recu = () => {
				const code = x.status, r = code ? lire(x.responseText) : refus(DIT.reseau), sens = r.erreur && r.erreur !== DIT.illisible;
				rendre(!code || code === 200 || sens ? r : refus("SimBrief refused the request (HTTP " + code + ")"));
			};
			try {
				x = new XMLHttpRequest();
				x.onload = recu;
				x.onerror = recu;
				x.open("GET", url, true);
				x.send();      /* demande simple : aucun en-tete ajoute, sinon le navigateur pose une question prealable que SimBrief refuse */
			} catch (e) {
				rendre(refus(DIT.reseau));      /* le texte de l'erreur peut contenir l'adresse, donc l'identifiant : on ne le garde pas */
			}
			return annuler;
		}

		/* ---- repartition ---- */

		/* sortie du domaine du manuel, en % de corde : negative = trop avant, positive = trop arriere, 0 = dedans */
		function sortie(cg, w) {
			const a = interpoler(CENTRAGE_AVANT, w), b = interpoler(CENTRAGE_ARRIERE, w);
			return cg < a ? cg - a : cg > b ? cg - b : 0;
		}
		/* place dans la plage permise : 0 = au milieu, 1 = sur une limite */
		function decentrage(C) {
			const a = interpoler(CENTRAGE_AVANT, C.total), b = interpoler(CENTRAGE_ARRIERE, C.total);
			return Math.abs(2 * (C.cg - a) / (b - a) - 1);
		}
		/* la limite avant monte au-dessus de 7394 lb ; au roulage, tout ce haut du domaine est decale de 35 lb (meme regle que limites()) */
		const COUDE = CENTRAGE_AVANT[CENTRAGE_AVANT.length - 2][0], ROULAGE = MASSES.roulage - MASSES.decollage;
		const PALIERS = CENTRAGE_AVANT.concat(CENTRAGE_ARRIERE).map(q => q[0]);

		/*
		 * Etats de l'avion pour une charge P (8 postes, lb) : R roulage, T decollage, L atterrissage, Z sans carburant, et liste a controler.
		 * Le carburant qui se vide deplace le centrage (avertissement du manuel [O 2.5.4]) : on controle aussi les masses ou une limite change de pente. Entre deux de ces masses la limite est
		 * droite, et la pire sortie est toujours a un bout (verifie livre par livre dans les essais).
		 */
		function etudier(P, F, roulage, etape) {
			const etat = f => chargement({ s1: P[0], s2: P[1], s3: P[2], s4: P[3], s5: P[4], s6: P[5], s7: P[6], s8: P[7], masse: 0, gauche: f / DENSITE / 2, droite: f / DENSITE / 2 });
			const R = etat(F), T = etat(F - roulage), L = etat(F - roulage - etape), Z = etat(0);
			const S = [{ nom: "ramp", C: R, w: R.total > COUDE ? R.total - ROULAGE : R.total }, { nom: "takeoff", C: T, w: T.total }, { nom: "landing", C: L, w: L.total }, { nom: "zero fuel", C: Z, w: Z.total }];
			PALIERS.forEach(w => { if (w > Z.total && w < T.total) { S.push({ nom: "in flight", C: etat(w - Z.total), w: w }); } });
			return { R: R, T: T, L: L, Z: Z, S: S, pire: S.reduce((m, e) => Math.max(m, Math.abs(sortie(e.C.cg, e.w))), 0), milieu: Math.max(decentrage(T), decentrage(L)) };
		}

		/* depassements arrondis vers le haut : jamais "0 lb over" */
		const livres = masseHaut, gallonsUS = g => milliers(Math.ceil(nVolume(g) - 1e-6)) + " " + uniteVolume();
		const gens = n => n + (n > 1 ? " passengers" : " passenger");

		/*
		 * Entree : pilote, copilote (0 = siege libre), massePassager, bagages (fret compris), etapeLb, roulageLb en livres ; passagers = nombre ;
		 *   gallons = carburant UTILISABLE voulu, roulage compris : carburant.bloc / 6.7 pour un plan, chargement(V).carburant / 6.7 pour l'avion tel qu'il est.
		 *   Depuis un plan p : passagers p.passagers, massePassager p.massePassager, bagages p.bagages + p.fret, gallons p.carburant.bloc / 6.7, etapeLb p.carburant.etape, roulageLb p.carburant.roulage ;
		 *   pilote et copilote viennent de la tablette, SimBrief ne les donne pas. Une valeur null, negative ou qui n'est pas un nombre compte pour 0, et c'est dit.
		 * Sortie : postes = livres a ecrire dans PAYLOAD STATION WEIGHT:1 a :8 ;
		 *   gallons = [gauche, droite] a ECRIRE dans FUELSYSTEM TANK QUANTITY:1 et :2, avec les 4,5 gal inutilisables de chaque reservoir ; le jeu les relit SANS [M le 24/12/2026 : 84,05 ecrits,
		 *   79,55 relus]. Dans les masses, comme dans le manuel, ils font partie de l'avion vide ;
		 *   roulage, decollage, atterrissage, sans = chargement() a ces quatre moments ; hors = vrai si le centrage sort du domaine a un moment quelconque, meme en vol ;
		 *   alertes = ce qui n'est pas charge, puis les limites depassees ; notes = ce qui a ete fait.
		 * Choix, dans l'ordre : ne pas sortir du domaine du manuel, ou le moins possible ; laisser libre le siege copilote ; rester au milieu de la plage de centrage, au plus mauvais des deux
		 *   moments, decollage ou atterrissage ; partager entre la gauche et la droite. Toutes les places et tous les partages de 5 en 5 lb sont essayes.
		 */
		function repartir(opts) {
			const alertes = [], notes = [], jeu = toleranceMasse(), lu = cle => typeof opts[cle] === "number" && isFinite(opts[cle]) && opts[cle] >= 0 ? opts[cle] : null;
			const borne = (x, maxi, dire, tolere) => { if (x > maxi + (tolere || 1e-6)) { alertes.push(dire(x - maxi)); } return Math.min(x, maxi); };
			const trop = nom => d => nom + ": " + livres(d) + " over the seat limit (estimated), not loaded";

			/* ce qui peut entrer dans l'avion */
			const pilote = borne(lu("pilote") || 0, POSTES[0].max, trop("Pilot"), jeu), copilote = borne(lu("copilote") || 0, POSTES[1].max, trop("Copilot"), jeu);
			if (!pilote) { alertes.push("No pilot weight"); }
			const places = [2, 3, 4, 5].concat(copilote ? [] : [1]);
			let n = Math.round(lu("passagers") || 0), masse1 = lu("massePassager") || 0;
			if (n && !masse1) { alertes.push("No passenger weight: " + gens(n) + " not loaded"); n = 0; }
			if (n > places.length) { alertes.push(gens(n - places.length) + " without a seat, not loaded"); n = places.length; }
			if (n) { masse1 = borne(masse1, Math.min.apply(null, places.map(i => POSTES[i].max)), trop(n > 1 ? "Each passenger" : "Passenger"), jeu); }
			const ar = POSTES[6].max, av = POSTES[7].max, bagages = borne(lu("bagages") || 0, ar + av, d => "Baggage: " + livres(d) + " over the two compartments, not loaded", jeu);
			const Q = doser(lu, borne, alertes, notes, [["passagers", "No passenger count: none loaded"], ["bagages", "No baggage weight: none loaded"]]), utile = Q.utile, F = Q.F, roulage = Q.roulage, etape = Q.etape;

			/* part des bagages mise a l'avant : multiples de 5 lb, et les deux bouts de ce qui est possible */
			const a0 = Math.max(0, bagages - ar), a1 = Math.min(av, bagages), partages = [a0];
			for (let a = 5 * Math.floor(a0 / 5 + 1); a < a1; a += 5) { partages.push(a); }
			if (a1 > a0) { partages.push(a1); }

			let x = null;
			for (let c = 0; c < 1 << places.length; c++) {      /* un bit par place : 1 = occupee */
				const assis = places.filter((p, k) => c >> k & 1);
				if (assis.length !== n) { continue; }
				partages.forEach(a => {
					const P = [pilote, copilote, 0, 0, 0, 0, bagages - a, a];
					assis.forEach(p => { P[p] = masse1; });
					const E = etudier(P, F, roulage, etape), note = [E.pire, assis.indexOf(1) < 0 ? 0 : 1, E.milieu, Math.abs(P[0] - P[1] + P[2] - P[3] + P[4] - P[5])];
					let k = 0;
					while (x && k < 3 && Math.abs(note[k] - x.note[k]) < 1e-9) { k++; }
					if (!x || note[k] < x.note[k] - 1e-9) { x = { P: P, E: E, note: note, assis: assis }; }
				});
			}

			depassements(x.E, alertes);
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
			/* limites depassees. Au-dessus de 7394 lb la masse admise depend du centrage : 7394 lb a 23,8 %, 7615 lb a 34,4 % [O 2.5] */
			const admise = cg => interpoler(CENTRAGE_AVANT.slice(-2).map(q => [q[1], q[0]]), cg);
			[["Ramp", E.R, admise(E.R.cg) + ROULAGE, MASSES.roulage], ["Takeoff", E.T, admise(E.T.cg), MASSES.decollage], ["Landing", E.L, MASSES.atterrissage, 0], ["Zero fuel", E.Z, MASSES.sansCarburant, 0]].forEach(q => {
				if (q[1].total > q[2] + 1e-6) { alertes.push(q[0] + " weight " + livres(q[1].total - q[2]) + " over the limit (" + masse(q[2]) + (q[2] < q[3] - 0.5 ? " at this C.G.)" : ")")); }
			});
			[["forward", -1], ["aft", 1]].forEach(q => {
				const S = E.S.map(e => ({ nom: e.nom, d: q[1] * sortie(e.C.cg, q[1] < 0 ? Math.min(e.w, COUDE) : e.w) })).filter(e => e.d > 1e-6), noms = S.filter(e => e.nom !== "in flight").map(e => e.nom);
				if (S.length) { alertes.push("C.G. too far " + q[0] + " by " + dec(Math.ceil(10 * S.reduce((m, e) => Math.max(m, e.d), 0) - 1e-6) / 10, 1) + "%: " + (noms.length ? noms.join(", ") : "in flight, as fuel burns")); }
			});
		}

		function rendre(P, E, utile, alertes, notes) {
			const plein = utile / 2 + INUTILISABLE;
			notes.push("Fuel: " + dec(nVolume(utile / 2), 1) + " " + uniteVolume() + " usable in each tank, plus " + dec(nVolume(INUTILISABLE), 1) + " unusable");
			return { postes: P, gallons: [plein, plein], roulage: E.R, decollage: E.T, atterrissage: E.L, sans: E.Z, hors: E.pire > 1e-6, alertes: alertes, notes: notes };
		}

		/* charge deja en place : les memes controles, sans rien deplacer ni limiter ; une masse au-dessus du maximum du poste est annoncee */
		function controler(opts) {
			const alertes = [], notes = [], lu = cle => typeof opts[cle] === "number" && isFinite(opts[cle]) && opts[cle] >= 0 ? opts[cle] : null;
			const borne = (x, maxi, dire) => { if (x > maxi + 1e-6) { alertes.push(dire(x - maxi)); return maxi; } return x; };
			const P = POSTES.map((p, i) => { const w = opts.postes[i]; return typeof w === "number" && isFinite(w) && w > 0 ? w : 0; });
			P.forEach((w, i) => { if (w > POSTES[i].max + 0.5) { alertes.push(POSTES[i].nom + ": " + livres(w - POSTES[i].max) + " over the " + (i < 6 ? "seat limit (estimated)" : "compartment limit")); } });
			const Q = doser(lu, borne, alertes, notes, []), E = etudier(P, Q.F, Q.roulage, Q.etape);
			depassements(E, alertes);
			return rendre(P, E, Q.utile, alertes, notes);
		}

		return { adresse: adresse, lire: lire, attente: attente, telecharger: telecharger, repartir: repartir, controler: controler };
	})();

