/* 90_commun.js : ce que nos trois greffons ont en commun une fois dans le jeu */
G.erreur = function (ou, e) { const c = ou + " : " + (e && e.message || e); if (!G.defauts[c] && Object.keys(G.defauts).length < 60) { G.defauts[c] = 1; console.error("TBM960, " + c + "\n" + (e && e.stack || "")); } };
/* une fonction a nous qui echoue ne doit jamais arreter la page du jeu */
G.sur = function (ou, f, secours) { return function () { try { return f.apply(this, arguments); } catch (e) { G.erreur(ou, e); return secours; } }; };
/* boutons de defilement des alarmes, page d'accueil PFD des ecrans tactiles : memes sujets que la base, un par ecran pilote */
G.ecouteDefile = function (bus, L, bouge) { const s = bus.getSubscriber(); L.forEach(n => { s.on("cas_scroll_up_" + n).handle(G.sur("alarmes, monter", () => bouge(-1))); s.on("cas_scroll_down_" + n).handle(G.sur("alarmes, descendre", () => bouge(1))); }); };
/* meme protection pour les methodes que la page du jeu appelle elle-meme : une erreur a nous est ecrite dans la console, la page continue sans nous */
G.protege = function (C, noms) { noms.forEach(n => { C.prototype[n] = G.sur(n, C.prototype[n], n.slice(0, 6) === "render" ? null : undefined); }); return C; };
G.boucle = function (bus, ou, f) {
	let t0 = null;
	bus.getSubscriber().on("realTime").handle(t => { const dt = t0 === null ? 0.05 : G.borner((t - t0) / 1000, 0, 0.5); t0 = t; try { f(dt); } catch (e) { G.erreur(ou, e); } });
};
/* etat de l'ecran, envoye toutes les trois secondes aux ecrans tactiles (page Display Status) : version de nos pages, version de la page du jeu, images par
   seconde, erreurs (les notres, et celles que la page du jeu laisse echapper). Un ecran dont le greffon n'est pas charge n'envoie rien, et cela se voit */
G.statut = function (bus, common, nom) {
	const p = bus.getPublisher(), base = String(common.G3000Version && common.G3000Version.VERSION || "?"); let t = 0, n = 0;
	/* le bus du jeu avale les erreurs de ses abonnes et ne les ecrit que dans la console : on les note aussi, sans la donnee, qui change a chaque fois */
	if (!console.error.tbm960) { const vieux = console.error; console.error = function () { try { const m = /^EventBus: error in handler: (.*?)\. topic: (\w+)/.exec(String(arguments[0])); if (m) { const c = "bus " + m[2] + " : " + m[1]; if (!G.defauts[c] && Object.keys(G.defauts).length < 60) { G.defauts[c] = 1; } } } catch (x) { /* jamais d'erreur en notant une erreur */ } return vieux.apply(console, arguments); }; console.error.tbm960 = true; }
	window.addEventListener("error", e => { if (e && e.message) { G.erreur("page", e.message + ", " + String(e.filename || "").split("/").pop() + " " + e.lineno); } });
	G.boucle(bus, "etat", dt => { n++; t += dt; if (t < 3) { return; } const L = Object.keys(G.defauts); p.pub("tbm960_etat", { ecran: nom, version: G.VERSION || "?", base: base, ips: Math.round(n / t), nb: L.length, err: L.slice(0, 6).map(s => s.slice(0, 210)) }, true, false); t = 0; n = 0; });
};
/* boite noire des commandes : derniers ordres du poste recus par cet ecran (touches, boutons et molettes ; le jeu les envoie par leur nom a toutes les pages).
   Quand une commande semble sans effet, elle dit si l'ordre est arrive : page Display Status, ou lecture de greffon.commandes dans l'outil du kit */
G.Commandes = class {
	constructor(bus) { this.n = 0; this.L = []; bus.getSubscriber().on("hEvent").handle(G.sur("commandes", h => { if (/^(AS3000|TBM960)_/.test(h)) { this.n++; this.L.push([Date.now(), h]); if (this.L.length > 12) { this.L.shift(); } } })); }
	/* dernier ordre, nombre de fois de suite, age : « PFD 1 BARO INC x3, 12 s ago » */
	dernier() { const k = this.L.length; if (!k) { return ""; } const q = this.L[k - 1]; let i = k; while (i > 0 && this.L[i - 1][1] === q[1]) { i--; } return q[1].replace(/^(AS3000|TBM960)_/, "").replace(/_/g, " ") + (k - i > 1 ? " x" + (k - i) : "") + ", " + Math.max(0, Math.round((Date.now() - q[0]) / 1000)) + " s ago"; }
};
/* source de navigation au depart. La page du jeu ne la remet sur FMS qu'a une vraie mise sous tension : un vol commence au sol, courant deja mis, garde le reglage
   du fichier de depart du jeu, NAV 1. Une seule fois, a la prise en main ; en vol, rien n'est change (un vol sauvegarde peut etre sur un ILS) [E] */
G.SourceDepart = class {
	constructor(sdk, pub, enJeu) { this.sdk = sdk; this.pub = pub; this.enJeu = enJeu; this.fait = false; }
	maj() {
		if (this.fait || !this.enJeu()) { return; } this.fait = true;
		const courant = G.lire("CIRCUIT ON:" + G.num("circuit", "Circuit_MFD"), "bool") > 0.5;
		if (courant && G.lire("SIM ON GROUND", "bool") > 0.5 && !(G.lire("GPS DRIVES NAV1", "bool") > 0.5) && this.sdk.NavSourceType) { this.pub.pub("cdi_src_set", { type: this.sdk.NavSourceType.Gps, index: 1 }, true, true); }
	}
};
/* vrai quand le joueur a l'avion en main (apres « Ready to fly »). Sans cette information, on repond toujours oui */
G.enJeu = function (sdk) { let e = null; try { e = sdk.GameStateProvider.get(); } catch (x) { e = null; } return () => !e || typeof GameState === "undefined" || e.get() === GameState.ingame; };
/* cadence : vrai une fois toutes les p secondes */
G.Cadence = class { constructor(p) { this.p = p; this.t = p; } maj(dt) { this.t += dt; if (this.t < this.p) { return false; } this.t = 0; return true; } };
/* element HTML a nous, pose dans la page du jeu */
G.hote = function (sdk, style, monte) {
	const F = sdk.FSComponent, r = F.createRef();
	class Hote extends sdk.DisplayComponent {
		render() { return F.buildComponent("div", { ref: r, class: "tbm960-hote", style: style }); }
		onAfterRender() { try { monte(r.instance); } catch (e) { G.erreur("montage", e); } }
	}
	return F.buildComponent(Hote, {});
};
/* destination du plan de vol : nom et altitude du terrain, en pieds */
G.Destination = class {
	constructor(sdk, fms, chargeur) { this.sdk = sdk; this.fms = fms; this.c = chargeur; this.cle = ""; this.r = null; }
	maj() {
		let d = null; try { const p = this.fms.hasPrimaryFlightPlan() ? this.fms.getPrimaryFlightPlan() : null; d = p && p.destinationAirportIcao || null; } catch (e) { G.erreur("plan de vol", e); }
		const cle = d && d.ident ? d.type + "/" + d.region + "/" + d.ident : ""; if (cle === this.cle) { return this.r; }
		this.cle = cle; this.r = null;
		if (cle) { this.c.getFacility(this.sdk.FacilityType.Airport, d).then(a => { if (this.cle === cle && a) { this.r = { nom: d.ident, alt: Math.round(a.altitude * 3.28084) }; } }).catch(e => G.erreur("terrain " + d.ident, e)); }
		return this.r;
	}
};
/* pages de l'ecran central, montrables aussi dans le volet d'un ecran pilote. etat : { m, vues } tenu par le greffon */
G.VUES = [["tbm960-moteur", "Fuel and Powerplant", "SynMoteur"], ["tbm960-electricite", "Electrical", "SynElec"], ["tbm960-avion", "Airplane", "SynAvion"], ["tbm960-air", "Air and Ice Protection", "SynAir"]];
G.inscritVues = function (sdk, common, fabrique, etat) {
	const F = sdk.FSComponent;
	class Vue extends common.DisplayPaneView {
		constructor(p) { super(p); this.r = F.createRef(); this.page = null; this.l = 0; }
		onAfterRender() { this._title.set(this.props.titre); }
		/* la page n'est dessinee qu'a sa premiere ouverture */
		taille(l) { try { if (!this.page) { this.page = new G[this.props.dessin](this.r.instance, l); } this.page.ecran(l); this.l = l; } catch (e) { G.erreur("page " + this.props.titre, e); } }
		onResume(t, l) { this.taille(l); this.t = null; etat.vues.add(this); }
		onResize(t, l) { this.taille(l); }
		onPause() { etat.vues.delete(this); }
		onUpdate(t) { const dt = this.t === null ? 0.05 : G.borner((t - this.t) / 1000, 0, 0.5); this.t = t; if (this.page) { try { this.page.maj(etat.m, dt); } catch (e) { G.erreur("page " + this.props.titre, e); } } }
		render() { return F.buildComponent("div", { ref: this.r, class: "tbm960-page", style: "position:absolute;left:0px;top:0px;width:100%;height:100%;background:#000;overflow:hidden" }); }
	}
	G.VUES.forEach(v => fabrique.registerView(v[0], index => F.buildComponent(Vue, { index: index, titre: v[1], dessin: v[2] })));
};
/* luminosite des cinq ecrans : reglage 0 = AUTO, sinon 5 a 100 % ; la page du jeu ne fait que lire ces variables, c'est a l'avion de les ecrire.
   AUTO : capteur de lumiere du jeu, 0 a 4 000 (documentation du SDK 2024, instruments prets a poser) */
G.ECRANS = [["pfd1", "LUM_PFD1", "Pfd_Backlight_1"], ["mfd", "LUM_MFD", "Mfd_Backlight_1"], ["pfd2", "LUM_PFD2", "Pfd_Backlight_2"], ["gtc1", "LUM_GTC1", "Gtc_Backlight_1"], ["gtc2", "LUM_GTC2", "Gtc_Backlight_2"]];
G.Luminosite = class {
	constructor() { this.e = {}; this.a = null; }
	maj(dt) {
		const c = G.borner(G.lire("AMBIENT LIGHT SENSOR", "number") / 4000, 0, 1), v = 0.02 + 0.98 * c;
		this.a = this.a === null ? v : this.a + (v - this.a) * G.borner(dt / 1.5, 0, 1);        /* l'oeil et le vrai ecran s'adaptent en une seconde ou deux [E] */
		const mets = (n, x) => { x = Math.round(x * 1000) / 1000; if (this.e[n] !== x) { this.e[n] = x; G.ecrire("L:1:WTG3000_" + n, "number", x); } };
		mets("Auto_Backlight", this.a); G.ECRANS.forEach(q => { const r = G.L(q[1]); mets(q[2], r > 0 ? G.borner(r, 5, 100) / 100 : this.a); });
	}
};
