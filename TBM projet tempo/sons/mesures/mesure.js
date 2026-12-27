// Mesure le son d'un film pendant sa lecture : niveaux par 1/12 d'octave et raies, 4 fois par seconde. N'enregistre pas l'audio.
(() => {
  const v = document.querySelector("video.html5-main-video") || document.querySelector("video");
  if (window.__m && window.__m.v === v) return "deja en place";
  const ac = new AudioContext({ latencyHint: "playback", sampleRate: 48000 });
  const src = ac.createMediaElementSource(v);
  const N = 16384, fe = ac.sampleRate, saut = Math.round(fe / 4);
  const sp = ac.createScriptProcessor(4096, 2, 1);
  const muet = ac.createGain(); muet.gain.value = 0;
  src.connect(sp); sp.connect(muet); muet.connect(ac.destination);
  const anneau = new Float32Array(N); let pos = 0, depuis = 0;
  const fen = new Float32Array(N); let somme = 0;
  for (let i = 0; i < N; i++) { fen[i] = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / N); somme += fen[i]; }
  const re = new Float64Array(N), im = new Float64Array(N);
  const cosT = new Float64Array(N / 2), sinT = new Float64Array(N / 2);
  for (let i = 0; i < N / 2; i++) { cosT[i] = Math.cos(-2 * Math.PI * i / N); sinT[i] = Math.sin(-2 * Math.PI * i / N); }
  const rev = new Uint32Array(N); { const b = Math.log2(N); for (let i = 0; i < N; i++) { let r = 0; for (let j = 0; j < b; j++) r |= ((i >> j) & 1) << (b - 1 - j); rev[i] = r; } }
  function fft() {
    for (let i = 0; i < N; i++) { const x = anneau[(pos + i) % N] * fen[i]; re[rev[i]] = x; im[rev[i]] = 0; }
    for (let t = 2; t <= N; t <<= 1) { const d = t >> 1, p = N / t;
      for (let i = 0; i < N; i += t) for (let j = 0, k = 0; j < d; j++, k += p) {
        const a = i + j, c = a + d, xr = re[c] * cosT[k] - im[c] * sinT[k], xi = re[c] * sinT[k] + im[c] * cosT[k];
        re[c] = re[a] - xr; im[c] = im[a] - xi; re[a] += xr; im[a] += xi; } }
  }
  const nb = 118, f0 = 22; // 1/12 octave, 22 Hz a 19 kHz
  const bords = []; for (let i = 0; i <= nb; i++) bords.push(f0 * Math.pow(2, i / 12) * N / fe);
  const M = { v, ac, trames: [], actif: false, fe, etiquette: "" };
  sp.onaudioprocess = e => {
    if (!M.actif || v.paused || v.seeking || document.querySelector(".ad-showing")) return;
    const g = e.inputBuffer.getChannelData(0), d = e.inputBuffer.numberOfChannels > 1 ? e.inputBuffer.getChannelData(1) : g;
    for (let i = 0; i < g.length; i++) { anneau[pos] = 0.5 * (g[i] + d[i]); pos = (pos + 1) % N; }
    depuis += g.length; if (depuis < saut) return; depuis -= saut;
    fft();
    const P = new Float64Array(N / 2); for (let i = 1; i < N / 2; i++) P[i] = 4 * (re[i] * re[i] + im[i] * im[i]) / (somme * somme) / 2;
    const bandes = []; for (let i = 0; i < nb; i++) { let a = bords[i], b = Math.min(bords[i + 1], N / 2 - 1), s = 0; for (let k = Math.floor(a); k <= Math.floor(b); k++) { const h = Math.min(b, k + 1) - Math.max(a, k); if (h > 0) s += P[k] * h; } bandes.push(Math.round(10 * Math.log10(s / 1.5 + 1e-14) * 10) / 10); }
    const pics = []; for (let i = 6; i < N / 2 - 12; i++) { if (P[i] > P[i - 1] && P[i] >= P[i + 1]) { let s = 0; for (let k = 5; k <= 12; k++) s += P[Math.max(1, i - k)] + P[i + k]; const fond = s / 16; if (P[i] > 6 * fond && P[i] > 1e-11) { const a = Math.log(P[i - 1] + 1e-20), b = Math.log(P[i]), c = Math.log(P[i + 1] + 1e-20), dl = 0.5 * (a - c) / (a - 2 * b + c); pics.push([Math.round((i + dl) * fe / N * 10) / 10, Math.round(10 * Math.log10(P[i]) * 10) / 10, Math.round(10 * Math.log10(P[i] / fond) * 10) / 10]); } } }
    pics.sort((a, b) => b[1] - a[1]);
    M.trames.push({ t: Math.round(v.currentTime * 100) / 100, b: bandes, r: pics.slice(0, 60) });
  };
  M.envoie = async nom => { const r = await fetch("http://127.0.0.1:8961/" + nom, { method: "POST", headers: { "content-type": "text/plain" }, body: JSON.stringify({ film: location.search, titre: document.title, fe, f0, trames: M.trames }) }); const n = M.trames.length; return r.status + " " + n + " trames"; };
  M.lance = (nom, segs) => { M.trames.length = 0; M.segs = segs; M.i = 0; M.fini = false; M.recu = "";
    const go = () => { if (document.querySelector(".ad-showing")) { setTimeout(go, 1000); return; } v.playbackRate = 1; v.currentTime = segs[0][0]; M.actif = true; v.play(); }; go();
    const f = () => { if (M.fini || !M.actif) return; if (v.currentTime > M.segs[M.i][1] || v.ended) { M.i++; if (M.i >= M.segs.length) { M.fini = true; M.actif = false; v.pause(); M.envoie(nom).then(r => M.recu = r); } else v.currentTime = M.segs[M.i][0]; } };
    v.addEventListener("timeupdate", f); v.addEventListener("ended", f); };
  window.__m = M; return "en place, " + fe + " Hz, " + ac.state + ", pub " + !!document.querySelector(".ad-showing") + ", " + v.currentTime + " / " + v.duration + ", " + document.title;
})()
