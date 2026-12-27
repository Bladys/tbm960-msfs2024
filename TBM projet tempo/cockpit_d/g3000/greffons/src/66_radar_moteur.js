/* 66_radar_moteur.js : notre moteur de radar meteo, cote ecrans. Le module TBM960_Radar.wasm (radar/src/radar.cpp) demande la pluie au jeu avec l'inclinaison, la
   stabilisation, le secteur et le relevement choisis, et rend une image par volet. Ici : cette image est posee dans le cadre du radar de la base, sous ses arcs, et les
   renseignements du manuel (figure 7.15.1, p872 : STAB ON ; TILT, BEARING, SECTOR SCAN, GAIN) remplacent l'encadre fixe de la base.
   Si le module manque, ne repond plus ou n'obtient pas de carte, le radar de la base reste visible, comme avant.
   Variables L: communes au jeu (un module ne voit pas les L:1: de l'avion), une serie par volet : 1 ecran gauche, 2 et 3 ecran central, 4 ecran droit. */
G.WXR = { SECTEURS: [0, 60, 40, 20], TILT: 15, CAP: 45, PAS_TILT: 0.25, PAS_CAP: 1, ECHELLES: [10, 20, 40, 60, 80, 120, 160, 240, 320] };      /* secteurs et butees : radars Garmin de cette famille [E] */
G.wxr = (n, k) => G.lire("L:TBM960_WXR_" + n + "_" + k, "number");
G.ecrireWxr = (n, k, v) => G.ecrire("L:TBM960_WXR_" + n + "_" + k, "number", v);
G.WXR.voletDe = common => { const I = common.DisplayPaneIndex, o = {}; o[I.LeftPfd] = 1; o[I.LeftMfd] = 2; o[I.RightMfd] = 3; o[I.RightPfd] = 4; return o; };
G.WXR.coupe = () => (typeof garmin !== "undefined" && garmin && garmin.WeatherRadarScanMode) || { Horizontal: "Horizontal", Vertical: "Vertical" };
G.WXR.texteTilt = v => (v < -0.001 ? "DN " : "UP ") + Math.abs(v).toFixed(2) + "\u00b0";
G.WXR.texteCap = v => (v > 0.5 ? "R " : "L ") + Math.abs(Math.round(v)) + "\u00b0";
G.WXR.texteSecteur = v => (v > 1 ? Math.round(v) + "\u00b0" : "FULL");
G.styleRadar = function () {
	if (document.getElementById("tbm960-style-radar")) { return; } const s = document.createElement("style"); s.id = "tbm960-style-radar";
	s.textContent = "wasm-instrument{pointer-events:none}.tbm960-wxr .weather-radar-indicator-info{display:none!important}.tbm960-wxr .weather-radar-bing-container>img.tbm960-wxr-base{opacity:0}"
		+ ".tbm960-wxr-image{position:absolute;display:none}"
		+ ".tbm960-wxr-info{position:absolute;right:2px;bottom:20px;width:214px;height:136px;box-sizing:border-box;padding:9px 8px;background:#000;border:2px solid #fff;border-radius:16px;font-size:18px;line-height:28px;color:#fff;display:none}"
		+ ".tbm960-wxr-info div{display:flex;justify-content:space-between;white-space:pre}.tbm960-wxr-info b{font-weight:400;color:#00ffff}"
		+ ".tbm960-wxr-stab{position:absolute;right:2px;top:1px;width:110px;box-sizing:border-box;text-align:center;background:#000;border:2px solid #fff;border-radius:16px;font-size:18px;line-height:24px;color:#00ffff;display:none}"
		+ ".tbm960-wxr-joy{position:absolute;right:10px;bottom:160px;width:118px;height:76px;display:none}.tbm960-wxr .tbm960-wxr-joy,.tbm960-wxr .tbm960-wxr-info,.tbm960-wxr .tbm960-wxr-stab{display:block}";
	document.head.appendChild(s);
};
/* un volet : n numero du module, rang de l'instrument dans la page (ordre de panel.cfg), cote gauche ou droite du groupe de volets */
G.VoletRadar = class {
	constructor(common, bus, n, pane, rang, cote) {
		G.modesRadar(common); const R = common.WeatherRadarUserSettings.getDisplayPaneManager(bus, pane), s = k => { const q = R.getSetting(k); if (!q) { throw new Error("reglage absent : " + k); } return q; };
		this.n = n; this.rang = rang; this.cote = cote; this.S = { ech: s("wxrRangeIndex"), coupe: s("wxrScanMode"), calibre: s("wxrCalibratedGain"), gain: s("wxrGain") };
		this.V = G.WXR.coupe().Vertical; this.e = {}; this.vie = null; this.muet = 9; this.des = null; this.fige = 9; this.ok = false; this.cadre = null; this.image = null;
		[["MARCHE", 0], ["TILT", 0], ["CAP", 0], ["SECTEUR", 0], ["STAB", 1]].forEach(q => this.ecrit(q[0], q[1]));
	}
	ecrit(k, v) { if (this.e[k] !== v) { this.e[k] = v; G.ecrireWxr(k, this.n, v); } }
	/* le cadre de l'image du radar de la base ; il change quand la base refait le volet */
	cherche() {
		if (this.cadre && this.cadre.isConnected !== false && document.contains(this.cadre)) { return; } this.cadre = null; this.info = null;
		const p = document.querySelector(".display-pane-container .display-pane-" + this.cote) || document.querySelector(".display-pane-" + this.cote), c = p && p.querySelector(".weather-radar-bing-container"); if (!c) { return; }
		this.cadre = c; this.hote = c.parentNode; const im = c.querySelector("img:not(.tbm960-wxr-image)"); if (im) { im.classList.add("tbm960-wxr-base"); }
		this.stab = G.div(this.hote, "tbm960-wxr-stab"); const i = this.info = G.div(this.hote, "tbm960-wxr-info"), ligne = t => { const l = G.div(i), a = document.createElement("span"), b = document.createElement("b"); a.textContent = t; l.appendChild(a); l.appendChild(b); return b; };
		this.T = { tilt: ligne("TILT"), cap: ligne("BEARING"), secteur: ligne("SECTOR SCAN"), gain: ligne("GAIN") }; this.t = {};
		/* rappel du manuel : le joystick des ecrans tactiles regle BRG et TILT */
		G.div(this.hote, "tbm960-wxr-joy").innerHTML = '<svg viewBox="0 0 118 76" width="118" height="76"><g fill="none" stroke="#00ffff" stroke-width="2"><circle cx="76" cy="28" r="13"/><path d="M71 9L76 3L81 9ZM71 47L76 53L81 47ZM57 23L51 28L57 33ZM95 23L101 28L95 33Z"/></g><text x="0" y="34" fill="#fff" font-size="17">BRG</text><text x="76" y="73" fill="#fff" font-size="17" text-anchor="middle">TILT</text></svg>'; this.ligne = this.hote.querySelector(".weather-radar-reference-line"); if (this.image) { c.appendChild(this.image); }
	}
	/* l'image que le jeu a faite pour notre instrument : on la sort de son cadre, hors de l'ecran, pour la mettre dans celui du radar */
	prend() {
		if (this.image) { return; } const L = document.querySelectorAll("wasm-instrument wasm-sim-canvas"), c = L[this.rang]; if (!c) { return; }
		const im = c.m_imgElement || c.querySelector("img"); if (!im || !im.getAttribute("src")) { return; } this.image = im; im.classList.add("tbm960-wxr-image"); if (this.cadre) { this.cadre.appendChild(im); }
	}
	mets(k, s) { if (this.t[k] !== s) { this.t[k] = s; this.T[k].textContent = s; } }
	maj(dt) {
		this.cherche(); this.prend(); const c = this.cadre, coupe = this.S.coupe.value === this.V, vie = G.wxr("VIE", this.n), des = G.wxr("DESSIN", this.n);
		if (vie !== this.vie) { this.vie = vie; this.muet = 0; } else { this.muet += dt; }
		if (des !== this.des) { this.des = des; this.fige = 0; } else { this.fige += dt; }                                                            /* le module dessine-t-il vraiment ? sinon l'image de la base reste */
		/* la base cache ce cadre des que le radar n'emet pas : eteint, en veille, en panne, au sol, volet ferme */
		const emet = !!c && c.style.display !== "none" && c.offsetParent !== null; this.ecrit("MARCHE", emet ? (coupe ? 2 : 1) : 0);
		if (emet) { this.ecrit("PORTEE", (G.WXR.ECHELLES[this.S.ech.value] || 60) * 1852); this.ecrit("GAIN", this.S.calibre.value ? 0 : G.borner(this.S.gain.value, -64, 64)); }
		const ok = !!c && !!this.image && this.muet < 1 && G.wxr("BASE", this.n) < 0.5 && (!emet || (G.wxr("ETAT", this.n) > 1.5 && this.fige < 1));
		if (!c) { return; } if (ok !== this.ok || c !== this.cM) { this.ok = ok; this.cM = c; this.hote.classList.toggle("tbm960-wxr", ok); if (this.image) { this.image.style.display = ok ? "block" : "none"; } if (!ok && this.ligne) { this.ligne.removeAttribute("transform"); this.a = null; } }
		if (!ok) { return; }
		if (this.forme !== coupe || this.im !== this.image) { this.forme = coupe; this.im = this.image; const q = this.image.style, p = coupe ? ["50%", "25%", "50%", "50%"] : ["14.6447%", "0%", "70.7107%", "50%"]; q.left = p[0]; q.top = p[1]; q.width = p[2]; q.height = p[3]; }
		const tilt = G.wxr("TILT", this.n), cap = G.wxr("CAP", this.n), stab = G.wxr("STAB", this.n) > 0.5 ? "STAB ON" : "STAB OFF"; if (this.t.stab !== stab) { this.t.stab = stab; this.stab.textContent = stab; }
		this.mets("tilt", G.WXR.texteTilt(tilt)); this.mets("cap", G.WXR.texteCap(cap)); this.mets("secteur", G.WXR.texteSecteur(G.wxr("SECTEUR", this.n))); this.mets("gain", this.S.calibre.value ? "CALIBRATED" : (this.S.gain.value > 0 ? "+" : "") + Math.round(this.S.gain.value) + " dB");
		/* ligne de relevement (a plat) ou d'inclinaison (en coupe, vers le haut : angle negatif) : la base la dessine au milieu, on la tourne */
		const a = coupe ? -tilt : cap; if (this.ligne && a !== this.a) { this.a = a; this.ligne.setAttribute("transform", "rotate(" + a + ")"); }
	}
};
/* ecran pilote : un volet ; ecran central : deux */
G.moteurRadar = function (common, bus, ecran) {
	G.styleRadar(); const I = common.DisplayPaneIndex, V = ecran === "mfd" ? [new G.VoletRadar(common, bus, 2, I.LeftMfd, 0, "left"), new G.VoletRadar(common, bus, 3, I.RightMfd, 1, "right")] : [new G.VoletRadar(common, bus, ecran === 1 ? 1 : 4, ecran === 1 ? I.LeftPfd : I.RightPfd, 0, "right")], c = new G.Cadence(0.1);
	G.boucle(bus, "moteur du radar", dt => { if (c.maj(dt)) { V.forEach(v => v.maj(0.1)); } }); return V;
};
