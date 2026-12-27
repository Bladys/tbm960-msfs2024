"use strict";
const $=id=>document.getElementById(id);
const show=(id,on)=>$(id).hidden=!on;
const press=(el,on)=>el.setAttribute('aria-pressed',String(!!on));
const fmt=x=>Math.floor(x/60)+':'+String(Math.floor(x%60)).padStart(2,'0');
const dec=x=>(''+x).replace('.',',');
const db=v=>Math.pow(10,v/20);
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b));
const volume=()=>+$('vol').value/100;
const button=(name,fn,cls='')=>{
 const b=document.createElement('button');b.textContent=name;b.onclick=fn;b.className=cls;return b;
};
const library=[
 ['full','start','ex_start','ext'],
 ['up','down','rv1','rv2','power','rise','fall','side','tax'],
 ['in_lo','in_md','in_hi','in_rv','alt_beta','out_lo','out_md','out_hi','alt_face','alt_trois']
];
const numbers=['Mixages','Manœuvres','Boucles'];
let clips,curves,mode='listen',section=0,base='full',key='full',a30=false;
let audio=null,playing=false,position=0,looping=false,runId=0;
let ctx,started=0,bus=null,engine=[],perspective='in',reverse=false;
const cache={},loaded={},disabled=[false,false];
const mixer=()=>[0,1].map((j)=>disabled[j]?0:db(+$('s'+(j+1)).value));
function alertUser(t=''){$('warning').textContent=t;show('warning',!!t)}
function gainAt(points,x){
 if(x<=points[0][0])return points[0][1];
 for(let i=1;i<points.length;i++){
  const [a,b]=points[i-1],[c,d]=points[i];
  if(x<=c)return b+(d-b)*(x-a)/(c-a);
 }
 return points.at(-1)[1];
}
function chargePCM(k,s){
 const arr=Uint8Array.fromBase64?Uint8Array.fromBase64(s):Uint8Array.from(atob(s),x=>x.charCodeAt(0));
 const p=new Int16Array(arr.buffer),b=ctx.createBuffer(2,p.length/2,48000);
 for(let c=0;c<2;c++){
  const out=b.getChannelData(c);
  for(let i=0;i<out.length;i++)out[i]=p[2*i+c]/32768;
 }
 cache[k]=b;
}
function prepare(part){
 if(!ctx)ctx=new AudioContext({sampleRate:48000});
 if(!loaded[part]){
  loaded[part]=new Promise((resolve,reject)=>{
   const s=document.createElement('script');
   s.onload=resolve;
   s.onerror=()=>{delete loaded[part];reject(new Error('Données locales absentes. Extrais le dossier complet de l’archive.'))};
   s.src='Lecteur/'+part+'.js';document.body.appendChild(s);
  });
 }
 return loaded[part];
}
function time(){
 if(mode==='listen')return audio&&audio.readyState?audio.currentTime:position;
 if(mode==='rpm')return 0;
 if(!playing||!bus)return position;
 const n=clips.start.secondes,t=Math.max(0,ctx.currentTime-started);
 return looping?t%n:Math.min(t,n);
}
function power(k){
 const r=+$('rpm').value;
 const p=k==='rv'?(reverse?-.1623:0):r;
 return gainAt(curves.volume[k],p)/100;
}
function setLevels(first=false){
 if(!bus)return;
 function smooth(param,v,lag=.046){
  if(first)param.value=v;else param.setTargetAtTime(v,ctx.currentTime,lag);
 }
 smooth(bus.gain,volume(),.016);
 if(mode==='mix'){
  engine.forEach(({gain},i)=>smooth(gain.gain,mixer()[i],.02));return;
 }
 for(const {node,gain,bank,stage} of engine){
  const g=bank===perspective?Math.sqrt(power(stage)):0;
  smooth(node.playbackRate,gainAt(curves.vitesse[stage],+$('rpm').value),.095);
  smooth(gain.gain,g,.08);
 }
}
function stop(retain=true){
 if(retain)position=time();else position=0;
 playing=false;runId++;
 if(audio)audio.pause();
 if(bus){
  const old=bus,nodes=engine.slice(),t=ctx.currentTime;
  old.gain.cancelScheduledValues(t);old.gain.setTargetAtTime(0,t,.006);
  for(const {node} of nodes){node.onended=null;node.stop(t+.04)}
  setTimeout(()=>old.disconnect(),95);
  bus=null;engine=[];
 }
 playIcon();
}
function playIcon(){
 $('play').querySelector('use').setAttribute('href',playing?'#pause':'#tri');
 $('play').setAttribute('aria-label',playing?'Pause':'Lire');
}
async function play(){
 const tag=++runId;
 alertUser();
 playing=true;playIcon();
 try{
  if(mode==='listen'){
   if(audio.ended||position>=clips[key].secondes-.005){position=0;audio.currentTime=0}
   const el=audio;await el.play();if(el!==audio)el.pause();
   return;
  }
  const task=prepare(mode==='rpm'?'Regimes':'Pistes');
  await Promise.all([ctx.resume(),task]);
  if(tag!==runId)return;
  if(mode==='mix'&&position>=55)position=0;
  bus=ctx.createGain();bus.connect(ctx.destination);
  const when=ctx.currentTime+.025;
  started=when-position;
  function add(k,bank='',stage=''){
    const node=ctx.createBufferSource(), gain=ctx.createGain();
    node.buffer=cache[k];node.loop=mode==='rpm'||looping;
    node.connect(gain);gain.connect(bus);
    engine.push({node,gain,bank,stage});
    if(k==='solo')node.onended=()=>{if(tag===runId&&!looping){stop(false);position=55;draw()}};
  }
  if(mode==='mix'){
   add('solo');add('body');
  }else{
   for(const bank of ['in','a30','out']){
    const pre=bank==='out'?'out_':'in_',suf=bank==='a30'?'_a30':'';
    for(const stage of ['lo','md','hi'])add(pre+stage+suf,bank,stage);
    if(bank!=='out')add('rv_air'+suf,bank,'rv');
   }
  }
  setLevels(true);
  for(const {node} of engine)node.start(when,mode==='rpm'?0:position);
 }catch(e){if(tag===runId){stop();alertUser('Lecture impossible. '+e.message)}}
}
function move(t){
 if(mode==='rpm')return;
 const v=clamp(t,0,clips[key].secondes);
 if(mode==='listen'){
  position=v;
  if(audio.readyState)audio.currentTime=v;
 }else{
  const was=playing;stop(false);position=v;if(was)play();
 }
 draw();
}
function selectVersion(k){
 if(key===k)return;
 const t=time();
 if(clips[base].vue==='Cockpit'&&k!==base+'_ref')a30=k.endsWith('_a30');
 choose(base,k,t);
}
function choose(k,version=null,t=0){
 const was=playing;
 stop(false);base=k;key=version||(a30&&clips[k+'_a30']?k+'_a30':k);
 position=t;const info=clips[key];
 looping=info.boucle;press($('repeat'),looping);
 const a=audio=new Audio();
 a.preload='auto';a.loop=looping;a.volume=volume();
 a.onloadedmetadata=()=>{if(audio===a){if(position)a.currentTime=position;draw()}};
 a.onended=()=>{if(audio===a&&!looping){position=info.secondes;playing=false;playIcon();draw()}};
 a.onerror=()=>{if(a===audio){stop();alertUser('Fichier introuvable. Extrais le dossier complet avant de lancer le lecteur.')}};
 a.src=info.fichier;
 render();if(was)play();
}
function setMode(m){
 if(mode===m)return;
 stop(false);audio=null;mode=m;looping=false;press($('repeat'),false);alertUser();
 if(mode==='listen')choose(base);
 else{
  key='start';
  if(mode==='rpm'){updateRPM()}
  render();
 }
}
function render(){
 const info=clips[key],reading=mode==='listen',rpm=mode==='rpm';
 show('timeline',!rpm);show('reset',!rpm);show('repeat',!rpm);show('download',reading);
 show('throttle',rpm);show('library',reading);show('mixTools',mode==='mix');show('rpmTools',rpm);
 for(const b of $('modes').children)press(b,b.dataset.mode===mode);
 const view=$('view');view.replaceChildren();
 function addTab(name,fn,selected){
   const b=button(name,fn);press(b,selected);view.append(b);
 }
 if(reading){
   $('kicker').textContent=(key.endsWith('_ref')?'TBM 930':'TBM 960')+'  /  '+info.vue;
   $('title').textContent=info.titre;
   $('download').href=info.fichier;
   const opts=[base,base+'_a30',base+'_ref'].filter(k=>clips[k]);
   if(opts.length>1)for(const k of opts){
     addTab(k.endsWith('_ref')?'930 source':k.endsWith('_a30')?'Bose A30':clips[k].vue==='Extérieur'?'960 adapté':'Cockpit',()=>selectVersion(k),k===key);
   }
   let msg={
    full:'Le démarrage du 960 rejoint le ralenti adapté du 930. La séquence passe ensuite en puissance, revient au ralenti, puis en inversion de poussée.',
    start:'La cabine entre progressivement sous le démarrage à partir de 11 s. Le ralenti prend seul le relais à 46,6 s. Dans Mixage, règle les deux pistes et exporte ton WAV.',
    ex_start:'Reconstitution à partir du démarrage intérieur et du ralenti de face. Les trois vidéos commencent moteur en marche.',
    ext:'La montée de face passe au profil en puissance, puis au ralenti de trois quarts. Les changements de caméra ont été retirés.',
    rv1:'Premier passage en inversion depuis le cockpit. Le souffle augmente, puis se dissipe au retour au ralenti.',
    rv2:'Deuxième passage en inversion de poussée. La fin de la prise conserve le régime bas.',
    alt_beta:'Fin du deuxième passage en inversion. Variante à bas régime pour le montage.',
    alt_trois:'Une autre couleur de ralenti extérieur, enregistrée de trois quarts.',
    alt_face:'Alternative de face à la boucle de puissance prise de profil.'
   }[base]|| (info.boucle?'La répétition est activée pour cette boucle. L’onglet Régime moteur permet de la mélanger avec les autres régimes.':'Extrait adapté à partir de la piste stéréo originale. La progression du régime est conservée.');
   if(key.endsWith('_ref'))msg='TBM 930 d’origine, avec niveau global ajusté et fondus aux extrémités. Passe à la version adaptée pour comparer au même instant.';
   if(key.endsWith('_a30'))msg+=' Le profil A30 simule une forte réduction du bruit, à niveau plus faible.';
   if(info.regime_tr_min)msg+=' Cible de mixage de '+info.regime_tr_min.toLocaleString('fr-FR')+' tr/min.';
   $('memo').textContent=msg;
   const meta=document.createElement('div');meta.className='unit';meta.style.marginTop='13px';
   meta.textContent=dec(info.lufs)+' LUFS-I   ·   '+dec(info.peak)+' dBTP'+(info.source?'   ·   '+info.source.slice(11,19).replaceAll('-',':')+'   /   '+dec(info.debut_s)+' à '+dec(info.fin_s)+' s':'');
   $('memo').appendChild(meta);
   list();
 }else if(rpm){
   $('title').textContent='Régime moteur';$('kicker').textContent='TBM 960  /  Essai des boucles';
   for(const [bank,name] of [['in','Cockpit'],['a30','Bose A30'],['out','Extérieur']]){
    addTab(name,()=>{perspective=bank;if(bank==='out')reverse=false;render();updateRPM()},bank===perspective);
   }
   $('memo').textContent='Les jauges indiquent le volume demandé à chaque couche par les courbes du projet. Cet aperçu ne reproduit pas l’acoustique du simulateur.';
 }else{
   $('kicker').textContent='TBM 960  /  Deux pistes synchronisées';$('title').textContent='Démarrage et ralenti';
   $('memo').textContent='Pour entendre le mélange, sélectionne Raccord à 34 s. Le moteur adapté entre en douceur dès 11 s et joue seul après 46,6 s. Les réglages à 0 dB reprennent le mix de référence en cockpit.';
   showLevels();
 }
 view.parentElement.hidden=!view.children.length;
 if(!rpm){
  $('cues').replaceChildren();$('total').textContent=fmt(Math.round(info.secondes));
  let cues=info.reperes||[];
  if(base==='full'&&mode==='listen')cues=cues.filter((_,i)=>[0,2,3,4,6,8].includes(i));
  for(const [t,n] of cues){
   const b=button('',()=>move(t),'cue');
   b.dataset.time=t;b.innerHTML='<small>'+fmt(t)+'</small>'+n.replace('Montée en puissance','Montée').replace('Retour au ralenti','Réduction').replace('Inversion courte','Inversion');
   $('cues').append(b);
  }
  draw();
 }
}
function list(){
 for(const b of $('sections').children)press(b,+b.dataset.section===section);
 const root=$('list'),old=root.scrollTop;root.replaceChildren();
 library[section].forEach((k,i)=>{
  const m=clips[k];
  const b=button('',()=>{if(k!==base)choose(k)},'railbtn');
  const label=m.vue+(clips[k+'_a30']?' · A30':'')+(clips[k+'_ref']?' · 930':'');
  b.innerHTML='<span class="index">'+String(i+1).padStart(2,'0')+'</span><span><strong>'+m.titre+'</strong><small>'+label+'</small></span><span class="length">'+(m.boucle?dec(m.secondes.toFixed(1))+' s':fmt(Math.round(m.secondes)))+'</span>';
  b.dataset.clip=k;press(b,k===base);root.appendChild(b);
 });
 root.scrollTop=old;
 $('tip').textContent=[
 'Le profil Bose A30 reprend la simulation de réduction de bruit du premier démarrage.',
 'Sur les pistes marquées 930, compare les deux avions au même instant.',
 'Les variantes de face et de trois quarts complètent les boucles du simulateur.'
 ][section];
}
function draw(){
 if(mode==='rpm'||!clips)return;
 const m=clips[key],t=clamp(time(),0,m.secondes),p=t/m.secondes;
 $('elapsed').textContent=fmt(p>=.99999?Math.round(t):t);$('seek').value=p;$('seek').setAttribute('aria-valuetext',fmt(t));
 const cues=m.reperes||[];
 $('part').textContent=cues.filter(v=>v[0]<=t+.015).at(-1)?.[1]||(looping?'En boucle':m.vue);
 const items=[...$('cues').children];
 items.forEach((b,j)=>press(b,+b.dataset.time<=t+.015&&(!items[j+1]||t+.015<+items[j+1].dataset.time)));
 const canvas=$('wave'),dpr=window.devicePixelRatio||1,w=canvas.clientWidth,h=canvas.clientHeight;
 if(!w||!h)return;
 if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){
  canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);
 }
 const c=canvas.getContext('2d');c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,w,h);
 const line=(x,y,x2,y2,col)=>{c.strokeStyle=col;c.beginPath();c.moveTo(x,y);c.lineTo(x2,y2);c.stroke()};
 for(let j=1;j<12;j++)line(w*j/12,0,w*j/12,h,'#172536');
 for(let j=1;j<4;j++)line(0,h*j/4,w,h*j/4,'#1b2c3b');
 const mixing=mode==='mix';
 const layers=mixing?['solo','body']:[key],vol=mixer();
 layers.forEach((k,j)=>{
  const a=clips[k].graph,N=Math.floor(w/2.65),H=h/layers.length;
  const amp=mixing?Math.sqrt(vol[j]):1;
  for(let i=0;i<N;i++){
   const ix=Math.floor(i*a.length/N),x=w*i/N;
   const v=Math.min(.44,Math.max(.007,amp*.435*a[ix]/100))*H;
   c.fillStyle=j===1?(x<p*w?'#fff0c7':'#ce995a'):x<p*w?'#aaffe9':'#58a899';
   c.fillRect(x,H*(j+.5)-v,1.65,2*v);
  }
 });
 for(const [s] of cues){
  if(!s)continue;
  const x=s/m.secondes*w;
  line(x,0,x,h,'#ccdeed35');c.fillStyle='#ffcb83';c.fillRect(x-1,0,2,8);
 }
 c.fillStyle='#7ce6ce0e';c.fillRect(0,0,w*p,h);const x=clamp(p*w,1,w-1);
 c.fillStyle='#f0ffff';c.fillRect(x-1,0,2,h);
}
function showLevels(){
 for(let j=0;j<2;j++){
  const v=+$('s'+(j+1)).value;
  $('d'+(j+1)).textContent=disabled[j]?'Muet':(v>0?'+':'')+dec(v)+' dB';
  const b=document.querySelector('[data-mute="'+j+'"]');
  press(b,disabled[j]);b.textContent=disabled[j]?'Réactiver':'Couper';
 }
 $('export').disabled=disabled.every(Boolean);
 setLevels();draw();
}
function updateRPM(){
 const rpm=$('rpm');rpm.max=reverse?'1900':'1925';
 const v=+rpm.value;
 $('rpmVal').innerHTML=v.toLocaleString('fr-FR')+' <small>tr/min</small>';
 $('hz').textContent=dec((v/12).toFixed(1))+' Hz';
 $('maxrpm').textContent=reverse?'1 900 tr/min':'1 925 tr/min';
 $('rev').disabled=perspective==='out';
 press($('rev'),reverse);
 const names=['Ralenti','Intermédiaire','Puissance','Inversion'];
 $('bars').replaceChildren();
 ['lo','md','hi','rv'].forEach((k,i)=>{
  const v=Math.round(power(k)*100),bar=document.createElement('div');
  bar.className='bar';bar.innerHTML='<span>'+names[i]+'</span><div class="track"><div class="fill" style="width:'+v+'%"></div></div><output>'+v+' %</output>';
  $('bars').appendChild(bar);
 });
 setLevels();
}
async function saveMix(){
 if(disabled.every(Boolean))return;
 $('export').disabled=true;$('exportStatus').textContent='Préparation du mix…';
 try{
  await prepare('Pistes');
  const gains=mixer(),a=cache.solo,b=cache.body,N=a.length;
  const data=new ArrayBuffer(44+4*N),v=new DataView(data),pcm=new Int16Array(data,44);
  function put(n,str){for(let j=0;j<str.length;j++)v.setUint8(n+j,str.charCodeAt(j))}
  const u=(n,x)=>v.setUint32(n,x,true),s=(n,x)=>v.setUint16(n,x,true);
  put(0,'RIFF');u(4,36+4*N);put(8,'WAVEfmt ');u(16,16);s(20,1);s(22,2);
  u(24,48000);u(28,192000);s(32,4);s(34,16);put(36,'data');u(40,4*N);
  for(let c=0;c<2;c++){
   const x=a.getChannelData(c),y=b.getChannelData(c);
   for(let i=0;i<N;i++)pcm[2*i+c]=clamp(Math.round(32768*(gains[0]*x[i]+gains[1]*y[i])),-32768,32767);
  }
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([data],{type:'audio/wav'}));
  link.download='TBM960_Demarrage_mix_personnalise.wav';document.body.append(link);link.click();link.remove();
  setTimeout(()=>URL.revokeObjectURL(link.href),30000);
  $('exportStatus').textContent='Mix exporté · 55 s · 48 kHz · Stéréo';
 }catch(e){$('exportStatus').textContent=e.message}
 finally{$('export').disabled=disabled.every(Boolean)}
}
function init(data,settings){
 clips=data;curves=settings;
 for(const b of $('modes').children)b.onclick=()=>setMode(b.dataset.mode);
 for(const b of $('sections').children)b.onclick=()=>{section=+b.dataset.section;list();$('list').scrollTop=0};
 $('play').onclick=()=>playing?stop():play();
 $('reset').onclick=()=>move(0);
 $('repeat').onclick=()=>{
  looping=!looping;press($('repeat'),looping);
  if(mode==='listen')audio.loop=looping;
  else if(playing)move(time());
  draw();
 };
 $('seek').oninput=e=>move(+e.target.value*clips[key].secondes);
 $('vol').oninput=()=>{if(audio)audio.volume=volume();setLevels()};
 $('s1').oninput=$('s2').oninput=showLevels;
 for(const b of document.querySelectorAll('[data-mute]')){
  b.onclick=()=>{const j=+b.dataset.mute;disabled[j]=!disabled[j];showLevels()};
 }
 $('factory').onclick=()=>{$('s1').value=$('s2').value=0;disabled.fill(false);showLevels()};
 $('export').onclick=saveMix;
 for(const b of document.querySelectorAll('[data-rpm]'))b.onclick=()=>{
  $('rpm').value=b.dataset.rpm;updateRPM();
 };
 $('rev').onclick=()=>{reverse=!reverse;updateRPM()};
 $('rpm').oninput=updateRPM;
 window.addEventListener('resize',draw);
 window.addEventListener('keydown',e=>{if(e.code==='Space'&&document.activeElement===document.body){e.preventDefault();$('play').click()}});
 choose('full');
 let last=0;
 function frame(now){if(playing&&mode!=='rpm'&&now-last>34){draw();last=now}requestAnimationFrame(frame)}
 requestAnimationFrame(frame);
}
