/* 60_composite.js : affichage de secours d'un ecran pilote (bouton DISPLAY BACKUP : p334, p267).
   Releve sur la photo d'un vrai TBM 960 a la mise sous tension : l'ecran pilote reste en plein, notre bande moteur se pose a sa gauche, large de 280,
   haute de 747 (jusqu'aux touches), donc serree en hauteur de 747/800 ; les renseignements du bas partent a 281, l'encart de carte passe a droite.
   Controle : 21 points de la photo retombent sur ce dessin a 0,5 pixel de photo pres (1 pixel de photo = 2 pixels d'ecran). */
G.Composite = class {
	constructor(hote) {
		this.h = G.div(hote, "tbm960-secours", { position: "absolute", left: "0px", top: "0px", width: "280px", height: "747px", overflow: "hidden", background: "#000", zIndex: "20", display: "none" });
		const i = G.div(this.h, "", { position: "absolute", left: "0px", top: "0px", width: "280px", height: "800px", transformOrigin: "0px 0px", transform: "scale(1, 0.93375)" });
		this.b = new G.Bande(i, { e: 800 / 747 }); this.v = false;
	}
	voir(oui) { if (oui !== this.v) { this.v = oui; this.h.style.display = oui ? "block" : "none"; document.documentElement.classList.toggle("tbm960-composite", oui); } return this; }
	/* messages de plus que la place : 0, 1 (il en reste dessous), 2 (dessus) ou 3 */
	reste(m) { const n = m.cas.length - this.b.casMax, d = m.casDepuis; return (n > d ? 1 : 0) + (d > 0 ? 2 : 0); }
	maj(m, dt) { if (this.v) { this.b.maj(m, dt); } }
};
/* deplacements dans la page du jeu, seulement en secours ; l'encart est reduit pour ne pas couvrir le variometre */
G.styleComposite = function () {
	if (document.getElementById("tbm960-style-secours")) { return; }
	const s = document.createElement("style"); s.id = "tbm960-style-secours";
	s.textContent = ".tbm960-composite .pfd-instrument-container .bottom-info .bottom-info-cell-a{left:282px}"
		+ ".tbm960-composite .pfd-instrument-container .inset-map-container{left:auto;right:0px;transform:scale(0.78);transform-origin:100% 100%}";
	document.head.appendChild(s);
};
