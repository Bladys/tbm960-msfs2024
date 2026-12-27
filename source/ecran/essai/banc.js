/* Banc d'essai : charge la vraie page de l'ecran, joue le vol, mesure le cout.
   Adresse : ?page=pfd|mfd &t=390 ou &moment=finale &cas=decrochage &pause=1 &vitesse=5 &outils=0 */
"use strict";

const PARAM = new URLSearchParams(location.search);
const LOCAL = location.protocol === "file:";
const DOSSIER = (LOCAL ? "../sortie/html_ui" : "") + "/Pages/VCockpit/Instruments/Rays/TBM960/Ecran/";

/* horloge du vol : l'ecran voit passer le temps joue, meme si la page tourne au ralenti en arriere-plan */
const chrono = performance.now.bind(performance);
let horlogeVol = 1000;
performance.now = () => horlogeVol;

const BANC = {
	t: 0, vitesse: Number(PARAM.get("vitesse") || 1), pause: PARAM.get("pause") === "1", cas: PARAM.get("cas") || "",
	calageVol: { mb: 1013.25, std: false }, ecran: null, dernier: null,
	temps: [], page: [], lectures: [], intervalles: [],
	calage(mb, std) { this.calageVol = { mb: mb, std: std }; this.poser(); },
	poser() {
		const e = etatDuVol(this.t, this.calageVol), c = CAS[this.cas];
		if (c) {
			const mb = e.calageMb, std = e.calageStd;
			Object.assign(e, c.e);
			if (c.e.calageMb !== undefined && this.calageTouche) { e.calageMb = mb; e.calageStd = std; }
		}
		FAUX.etat = e;
	},
	aller(t) { this.t = t; this.poser(); },
	/* une image du jeu : mesure du JavaScript, puis de la mise en page qu'il provoque */
	image(dt) {
		if (!this.pause) { this.t = Math.min(899, this.t + dt * this.vitesse); }
		horlogeVol += dt * 1000 * (this.pause ? 1 : this.vitesse);
		this.poser();
		FAUX.lectures = 0;
		const a = chrono();
		this.ecran.doUpdate();
		const b = chrono();
		void this.ecran.offsetHeight;
		const c = chrono();
		this.garder(this.temps, b - a); this.garder(this.page, c - b); this.garder(this.lectures, FAUX.lectures);
	},
	garder(l, v) { l.push(v); if (l.length > 3000) { l.shift(); } },
	vider() { this.temps.length = this.page.length = this.lectures.length = this.intervalles.length = 0; },
	/* fait avancer n images de suite sans attendre l'ecran */
	avancer(n, dt) { const p = this.pause; for (let i = 0; i < n; i++) { this.pause = p; this.image(dt === undefined ? 1 / 60 : dt); } },
	resume(l) {
		if (!l.length) { return null; }
		const s = l.slice().sort((x, y) => x - y), q = p => +s[Math.min(s.length - 1, Math.floor(p * s.length))].toFixed(3);
		return { n: s.length, moyenne: +(s.reduce((x, y) => x + y, 0) / s.length).toFixed(3), mediane: q(0.5), p95: q(0.95), p99: q(0.99), maxi: +s[s.length - 1].toFixed(3) };
	},
	rapport() {
		return {
			javascript_ms: this.resume(this.temps), mise_en_page_ms: this.resume(this.page), lectures: this.resume(this.lectures),
			intervalle_ms: this.resume(this.intervalles), elements: this.ecran.querySelectorAll("*").length, couches: Array.from(this.ecran.querySelectorAll("*")).filter(e => e.style && e.style.willChange === "transform").length
		};
	},
	/* cout par image, mesure sur n images d'affilee : l'horloge du navigateur est trop grossiere pour une seule image.
	   Quatre passages sur les memes instants du vol : rodage, script seul, script et mise en page, comptage */
	mesurer(t0, n) {
		this.fige = true;
		const etats = [], dt = 1 / 60, garde = this.t;
		for (let i = 0; i < n; i++) { this.t = t0 + i * dt; this.poser(); etats.push(FAUX.etat); }
		const passer = apres => {
			const a = chrono();
			for (let i = 0; i < n; i++) { FAUX.etat = etats[i]; horlogeVol += dt * 1000; this.ecran.doUpdate(); if (apres) { apres(); } }
			return +((chrono() - a) / n).toFixed(4);
		};
		passer();
		const script = passer(), complet = passer(() => { void this.ecran.offsetHeight; });
		const o = new MutationObserver(() => { }), lus = [], ecrits = [];
		o.observe(this.ecran, { subtree: true, attributes: true, characterData: true, childList: true });
		FAUX.lectures = 0;
		passer(() => { ecrits.push(o.takeRecords().length); lus.push(FAUX.lectures); FAUX.lectures = 0; });
		o.disconnect();
		this.aller(garde);
		return { images: n, script_ms: script, script_et_mise_en_page_ms: complet, lectures: this.resume(lus), modifications: this.resume(ecrits), elements: this.ecran.querySelectorAll("*").length };
	},
	/* textes qui depassent de leur case ou de l'ecran */
	debordements() {
		const r = document.createRange(), sortie = [], cadre = this.ecran.getBoundingClientRect(), k = cadre.width / this.ecran.querySelector("#Ecran").offsetWidth;
		this.ecran.querySelectorAll(".txt").forEach(e => {
			if (!e.textContent || getComputedStyle(e).visibility === "hidden" || e.closest(".fenetre")) { return; }
			r.selectNodeContents(e);
			const t = r.getBoundingClientRect(), b = e.getBoundingClientRect();
			if (t.width === 0) { return; }
			const gx = Math.max(b.left - t.left, t.right - b.right) / k;
			if (gx > 0.6 && !/^\d+$/.test(e.textContent) || t.left < cadre.left - 1 && b.top < cadre.bottom || t.right > cadre.right + 1) { sortie.push(e.textContent + " : +" + gx.toFixed(1) + " px"); }
		});
		return sortie;
	}
};

function charger(balise, attributs) {
	return new Promise((oui, non) => { const e = document.createElement(balise); Object.assign(e, attributs); e.onload = oui; e.onerror = () => non(new Error("absent : " + (attributs.src || attributs.href))); document.head.appendChild(e); });
}

/* lit la page livree comme le fait le jeu : gabarit, feuille de style, puis script */
async function demarrer() {
	const texte = LOCAL ? window.PAGE_LIVREE : await (await fetch(DOSSIER + "TBM960_Ecran.html")).text();
	const t = document.createElement("div");
	t.innerHTML = texte;
	t.querySelectorAll('script[type="text/html"][id]').forEach(s => document.body.appendChild(s));
	for (const l of t.querySelectorAll('link[rel="stylesheet"]')) { await charger("link", { rel: "stylesheet", href: DOSSIER + l.getAttribute("href") }); }
	for (const s of t.querySelectorAll("script[import-script]")) { await charger("script", { src: (LOCAL ? "../sortie/html_ui" : "") + s.getAttribute("import-script") }); }

	const c = CAS[BANC.cas];
	BANC.aller(PARAM.has("t") ? Number(PARAM.get("t")) : PARAM.has("moment") ? MOMENTS[PARAM.get("moment")] : c ? c.t : 0);
	if (PARAM.get("qnh") !== "0" && BANC.t > 14) { BANC.calage(1018, false); }
	const page = PARAM.get("page") || "pfd", options = PARAM.get("alim") ? "&alim=" + PARAM.get("alim") : "";
	const e = document.createElement(FAUX.instrument);
	e.setAttribute("url", "coui://html_ui/Pages/VCockpit/Instruments/Rays/TBM960/Ecran/TBM960_Ecran.html?Index=" + (page === "mfd" ? 2 : 1) + "&page=" + page + options);
	if (PARAM.get("police")) { const f = document.createElement("style"); f.textContent = "#Ecran { font-family: " + PARAM.get("police") + " !important; }"; document.head.appendChild(f); }
	document.getElementById("cadre").appendChild(e);
	BANC.ecran = e;
	/* elan : quelques secondes jouees d'avance, pour que tendances et delais d'alarme soient etablis */
	const elan = Number(PARAM.get("elan") || (c ? 36 : BANC.pause ? 6 : 0)), arret = BANC.pause;
	if (elan > 0) {
		if (c) { BANC.pause = true; } else { BANC.pause = false; BANC.aller(Math.max(0, BANC.t - elan)); }
		BANC.avancer(Math.round(elan * 60));
		BANC.pause = arret;
		BANC.vider();
	}
	if (PARAM.get("outils") !== "0") { outils(page); } else { document.documentElement.style.overflow = "hidden"; }
	const boucle = maintenant => {
		if (BANC.dernier !== null) { const dt = (maintenant - BANC.dernier) / 1000; BANC.garder(BANC.intervalles, dt * 1000); if (!BANC.fige) { BANC.image(Math.min(dt, 0.1)); } }
		BANC.dernier = maintenant;
		if (BANC.apres) { BANC.apres(); }
		requestAnimationFrame(boucle);
	};
	requestAnimationFrame(boucle);
	document.documentElement.setAttribute("pret", "1");
}

/* petite barre pour jouer avec la page a la main */
function outils(page) {
	const b = document.getElementById("outils");
	b.style.display = "block";
	const aller = q => { location.search = "?" + new URLSearchParams(q).toString(); };
	const bouton = (nom, action) => { const e = document.createElement("button"); e.textContent = nom; e.onclick = action; b.appendChild(e); return e; };
	bouton("Pilotage", () => aller({ page: "pfd", t: BANC.t.toFixed(0) }));
	bouton("Moteur et listes", () => aller({ page: "mfd", t: BANC.t.toFixed(0) }));
	const p = bouton("Pause", () => { BANC.pause = !BANC.pause; p.textContent = BANC.pause ? "Reprendre" : "Pause"; });
	[1, 5, 20].forEach(v => bouton("x " + v, () => { BANC.vitesse = v; }));
	const choix = (nom, liste, action) => { const s = document.createElement("select"); s.add(new Option(nom, "")); Object.keys(liste).forEach(k => s.add(new Option(k, k))); s.onchange = () => action(s.value); b.appendChild(s); };
	choix("Moment du vol", MOMENTS, k => { if (k) { BANC.cas = ""; BANC.aller(MOMENTS[k]); } });
	choix("Alarme", CAS, k => { BANC.cas = k; BANC.aller(k ? CAS[k].t : BANC.t); });
	const h = document.createElement("span");
	b.appendChild(h);
	BANC.apres = () => { h.textContent = " t = " + BANC.t.toFixed(0) + " s"; };
}

demarrer().catch(e => { console.error("banc d'essai : " + e.message); document.getElementById("cadre").textContent = "Essai impossible : " + e.message; });
