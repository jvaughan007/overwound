// All sound is synthesised here: a music-box score, clockwork engine noise, spring and tin effects.
let ac, master, musicBus, sfxBus, rev, noiseBuf, vol = { music: .8, sfx: .8 }, mute = false, ducked = false;
const level = k => mute ? 0 : (k === 'music' ? .95 * (ducked ? .45 : 1) : 1.1) * (vol[k] / .8) ** 1.7; // 80 percent is the designed mix
const mtof = m => 440 * 2 ** ((m - 69) / 12);
export function init() {
  if (ac) { if (ac.state !== 'running') ac.resume(); return; }
  ac = new (window.AudioContext || window.webkitAudioContext)(); if (ac.state !== 'running') ac.resume();
  const comp = ac.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4; comp.attack.value = .004; comp.release.value = .18; master = ac.createGain(); master.gain.value = .9; master.connect(comp); comp.connect(ac.destination);
  noiseBuf = ac.createBuffer(1, ac.sampleRate, ac.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  const L = ac.sampleRate * 1.1 | 0, ir = ac.createBuffer(2, L, ac.sampleRate); for (let c = 0; c < 2; c++) { const q = ir.getChannelData(c); let lp = 0; for (let i = 0; i < L; i++) { lp += ((Math.random() * 2 - 1) - lp) * (.55 - .4 * i / L); q[i] = lp * Math.exp(-i / L * 5.5); } }
  rev = ac.createConvolver(); rev.buffer = ir; const rg = ac.createGain(); rg.gain.value = .55; rev.connect(rg); rg.connect(master);
  musicBus = ac.createGain(); musicBus.gain.value = level('music'); musicBus.connect(master); const ms = ac.createGain(); ms.gain.value = .3; musicBus.connect(ms); ms.connect(rev);
  sfxBus = ac.createGain(); sfxBus.gain.value = level('sfx'); sfxBus.connect(master); const ss = ac.createGain(); ss.gain.value = .16; sfxBus.connect(ss); ss.connect(rev);
  engineInit(); schedule();
}
export const ready = () => !!ac;
export const playing = () => !!ac && ac.state === 'running';
const apply = () => { if (ac) { musicBus.gain.setTargetAtTime(level('music'), ac.currentTime, .04); sfxBus.gain.setTargetAtTime(level('sfx'), ac.currentTime, .04); } };
export function setVol(k, v) { vol[k] = v; apply(); }
export function setMute(m) { mute = m; apply(); }
export function duck(d) { ducked = d; apply(); }
export function sleep(z) { if (ac) z ? ac.suspend() : ac.resume(); }
export function meter() { if (!ac) return 0; meter.a ||= (() => { const a = ac.createAnalyser(); a.fftSize = 2048; master.connect(a); return a; })(); const d = new Float32Array(2048); meter.a.getFloatTimeDomainData(d); return Math.sqrt(d.reduce((s, x) => s + x * x, 0) / 2048); }
// ---------- building blocks
function tone(bus, t, f, dur, { type = 'sine', g = .2, a = .003, f2, pan = 0 } = {}) {
  if (f > 16000) return;
  const o = ac.createOscillator(), v = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + dur);
  v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + a); v.gain.exponentialRampToValueAtTime(.0004, t + dur); o.connect(v);
  let out = v; if (pan && ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.value = pan; v.connect(p); out = p; } out.connect(bus); o.start(t); o.stop(t + dur + .02);
}
function noise(bus, t, dur, { f = 3000, q = 1, g = .2, type = 'bandpass', f2, a = .002 } = {}) {
  const s = ac.createBufferSource(); s.buffer = noiseBuf; s.loop = true; const b = ac.createBiquadFilter(); b.type = type; b.frequency.setValueAtTime(f, t); if (f2) b.frequency.exponentialRampToValueAtTime(f2, t + dur); b.Q.value = q;
  const v = ac.createGain(); v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + a); v.gain.exponentialRampToValueAtTime(.0004, t + dur); s.connect(b); b.connect(v); v.connect(bus); s.start(t, Math.random() * .8); s.stop(t + dur + .02);
}
function comb(bus, t, m, g = .16, pan = 0) { const f = mtof(m); tone(bus, t, f, 1.3, { g, pan }); tone(bus, t, f * 2.005, .6, { g: g * .35, pan }); tone(bus, t, f * 6.27, .12, { g: g * .22, pan }); } // music-box tooth
function pluck(bus, t, m, g = .3) { tone(bus, t, mtof(m), .34, { type: 'triangle', g }); tone(bus, t, mtof(m) * 2, .1, { g: g * .3 }); }
function reed(bus, t, m, d, g = .05) { const f = mtof(m), b = ac.createBiquadFilter(), v = ac.createGain(); b.type = 'lowpass'; b.frequency.value = 1500; v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + .02); v.gain.setValueAtTime(g, t + d * .55); v.gain.linearRampToValueAtTime(0, t + d); for (const q of [-5, 6]) { const o = ac.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f; o.detune.value = q; o.connect(b); o.start(t); o.stop(t + d + .02); } b.connect(v); v.connect(bus); }
export function bell(bus, t, f, g = .2, d = 1.6) { for (const [r, a, k] of [[1, 1, 1], [2.76, .5, .6], [5.4, .25, .35], [8.9, .12, .2]]) tone(bus, t, f * r, d * k, { g: g * a }); }
// ---------- score: a tarantella in D minor for music box, plucked bass and toy accordion
const R = null, S = {
  A: { ch: ['Dm', 'Dm', 'Gm', 'Dm', 'Bb', 'Gm', 'A7', 'Dm'], me: [[74, 77, 81, 82, 81, 77], [74, 76, 77, 81, R, 74], [79, 82, 86, 84, 82, 79], [81, R, 77, 74, R, 69], [70, 74, 77, 79, 77, 74], [79, 77, 76, 74, 76, 77], [76, 73, 76, 79, 77, 76], [74, R, 69, 74, R, R]] },
  B: { ch: ['F', 'C', 'Dm', 'A7', 'F', 'C', 'Gm', 'A7'], me: [[81, R, 84, 81, 79, 77], [79, R, 76, 72, 76, 79], [77, 81, 86, R, 84, 82], [81, 79, 76, 73, 76, 81], [84, R, 86, 84, 81, 77], [79, 82, 84, 88, 84, 79], [82, 79, 74, 82, 79, 74], [76, 79, 81, 85, 81, 79]] },
  C: { ch: ['Dm', 'Bb', 'Gm', 'A7', 'Dm', 'Bb', 'Edim', 'A7'], me: [[86, 81, 77, 86, 81, 77], [86, 82, 77, 86, 82, 77], [86, 82, 79, 86, 82, 79], [85, 81, 79, 85, 81, 76], [89, 86, 81, 89, 86, 81], [89, 86, 82, 89, 86, 82], [88, 82, 79, 88, 82, 79], [88, 85, 81, 79, 76, 73]] },
};
const CH = { Dm: [38, [62, 65, 69]], Gm: [43, [62, 67, 70]], Bb: [46, [62, 65, 70]], A7: [45, [61, 64, 67]], F: [41, [60, 65, 69]], C: [36, [60, 64, 67]], Edim: [40, [64, 67, 70]] };
let mus = { mode: 'menu', bar: 0, st: 0, next: 0, bpm: 96 };
const FORM = ['A', 'A', 'B', 'A', 'C', 'B'];
export function music(mode) { if (mus.mode === mode) return; const was = mus.mode; mus.mode = mode; mus.bpm = { menu: 84, race: 138, final: 152, off: 84, end: 100 }[mode]; if (was === 'off' || mode === 'race' || mode === 'menu') { mus.bar = 0; mus.st = 0; mus.next = ac ? ac.currentTime + .08 : 0; } }
function schedule() {
  setInterval(() => {
    if (!ac || ac.state !== 'running') return; if (mus.next < ac.currentTime - .3) mus.next = ac.currentTime + .05;
    while (mus.next < ac.currentTime + .22) { if (mus.mode !== 'off') note(mus.next); mus.next += 60 / mus.bpm / 3; if (++mus.st > 5) { mus.st = 0; mus.bar++; } }
  }, 60);
}
function note(t) {
  const m = mus, race = m.mode === 'race' || m.mode === 'final', sec = race ? FORM[(m.bar >> 3) % FORM.length] : 'AB'[(m.bar >> 3) % 2], P = S[sec], b = m.bar % 8, st = m.st, [bass, tri] = CH[P.ch[b]], n = P.me[b][st], B = musicBus;
  if (n) { if (race || st % 3 === 0 || b % 2) { comb(B, t, n + (sec === 'C' ? 0 : 12), race ? .13 : .16, .25); if (race && sec !== 'A') comb(B, t, n, .07, -.3); } }
  if (!race) { if (st === 0) { comb(B, t, bass + 24, .12, -.2); } if (st === 3) comb(B, t, tri[b % 3], .07, -.2); if (st === 0 && b % 2 === 0) noise(B, t, .03, { f: 5200, g: .05, q: 3 }); return; }
  if (st === 0 || st === 3) pluck(B, t, bass + (st === 3 ? 7 - (P.ch[b] === 'A7' ? 0 : 0) : 0) + (bass < 40 ? 12 : 0), .32);
  if (st === 2 || st === 5 || (m.mode === 'final' && (st === 1 || st === 4))) for (const c of tri) reed(B, t, c, .13, .034);
  noise(B, t, .028, { f: st % 3 === 0 ? 7200 : 9500, g: st % 3 === 0 ? .10 : .055, q: 2 }); // tick
  if (st === 0) { tone(B, t, 120, .12, { g: .32, f2: 52 }); } if (st === 3) { noise(B, t, .09, { f: 1900, g: .16, q: .8 }); tone(B, t, 230, .06, { g: .1, f2: 160 }); }
  if (b === 7 && st > 2) noise(B, t, .06, { f: 2100 + st * 300, g: .13, q: 1 }); if (st === 0 && b === 0) bell(B, t, 1174, .05, 1.6);
}
// ---------- engine
let eng;
function engineInit() {
  const sr = ac.sampleRate, len = sr / 2 | 0, b = ac.createBuffer(1, len, sr), d = b.getChannelData(0); // half a second of escapement ticks
  for (let k = 0; k < 14; k++) { const s = (k / 14 * len) | 0, f = k % 2 ? 2900 : 2300, A = k % 2 ? .5 : .8; for (let i = 0; i < 900 && s + i < len; i++) d[s + i] += A * Math.sin(2 * Math.PI * f * i / sr) * Math.exp(-i / 110) + (Math.random() - .5) * .5 * Math.exp(-i / 40); }
  const s = ac.createBufferSource(); s.buffer = b; s.loop = true; const g = ac.createGain(); g.gain.value = 0; s.connect(g); g.connect(sfxBus); s.start();
  const o = ac.createOscillator(); o.type = 'sawtooth'; o.frequency.value = 60; const f = ac.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 420; f.Q.value = 1.4; const og = ac.createGain(); og.gain.value = 0; o.connect(f); f.connect(og); og.connect(sfxBus); o.start();
  const n = ac.createBufferSource(); n.buffer = noiseBuf; n.loop = true; const nf = ac.createBiquadFilter(); nf.type = 'bandpass'; nf.frequency.value = 500; nf.Q.value = .7; const ng = ac.createGain(); ng.gain.value = 0; n.connect(nf); nf.connect(ng); ng.connect(sfxBus); n.start();
  const w = ac.createOscillator(); w.type = 'triangle'; const wg = ac.createGain(); wg.gain.value = 0; w.connect(wg); wg.connect(sfxBus); w.start(); eng = { s, g, o, f, og, nf, ng, w, wg };
}
const ROLL = { tin: [700, .05], slat: [380, .11], keys: [900, .015], felt: [260, .06], blue: [1500, .045], book: [320, .07] };
let ratchet = 0;
export function engine(c, active, dt) {
  if (!ac) return; const t = ac.currentTime, v = active ? c.v / 30 : 0, A = active ? 1 : 0;
  eng.s.playbackRate.setTargetAtTime(.35 + v * 1.25, t, .05); eng.g.gain.setTargetAtTime(A * (.05 + v * .06), t, .06); eng.o.frequency.setTargetAtTime(48 + v * 82 + (c.boost > 0 ? 36 : 0), t, .06); eng.f.frequency.setTargetAtTime(300 + v * 500, t, .08); eng.og.gain.setTargetAtTime(A * v * .13, t, .08);
  const [rf, rg] = ROLL[c.loc.surf]; eng.nf.frequency.setTargetAtTime(rf, t, .04); eng.ng.gain.setTargetAtTime(A * (c.air ? 0 : rg * v * (c.winding ? 1.9 : 1)), t, .04);
  const w = active && c.winding ? c.ten : 0; if (w > 0) { ratchet -= dt * (12 + w * 26); if (ratchet <= 0) { ratchet = 1; noise(sfxBus, t, .022, { f: 1500 + w * 3600, q: 5, g: .28 }); tone(sfxBus, t, 500 + w * 1500, .03, { type: 'square', g: .035 }); } }
  eng.w.frequency.setTargetAtTime(420 + w * w * 1100, t, .03); eng.wg.gain.setTargetAtTime(w > .82 ? .05 + Math.sin(t * 60) * .03 : w > .56 ? .014 : 0, t, .03);
}
// ---------- effects
const T0 = () => ac.currentTime + .002;
export const sfx = {
  tick(n) { const t = T0(); noise(sfxBus, t, .05, { f: 2600, q: 6, g: .6 }); tone(sfxBus, t, 620, .10, { g: .22, type: 'triangle' }); },
  go() { const t = T0(); bell(sfxBus, t, 880, .24, 2.2); bell(sfxBus, t + .06, 1318, .14, 1.8); },
  boost(L) { const t = T0(); tone(sfxBus, t, 180 * (1 + L * .22), .5, { type: 'sawtooth', g: .11, f2: 900 + L * 420 }); noise(sfxBus, t, .55 + L * .1, { f: 500, f2: 3800, q: .7, g: .2 + L * .05, a: .03 }); for (let i = 0; i < 3 + L; i++) tone(sfxBus, t + i * .035, 520 * 1.26 ** i, .22, { type: 'triangle', g: .11 }); if (L === 3) bell(sfxBus, t, 1760, .12, 1.2); },
  slip() { const t = T0(); for (let i = 0; i < 16; i++) { const k = i * .034 * (1 + i * .02); noise(sfxBus, t + k, .03, { f: 3200 - i * 150, q: 5, g: .4 }); tone(sfxBus, t + k, 900 - i * 45, .05, { type: 'square', g: .06 }); } tone(sfxBus, t, 760, .8, { type: 'sawtooth', g: .12, f2: 70 }); tone(sfxBus, t + .5, 110, .5, { type: 'triangle', g: .25, f2: 60 }); },
  fizz() { noise(sfxBus, T0(), .07, { f: 1200, g: .12 }); },
  cog(n) { const t = T0(), f = mtof(79 + [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17][n]); bell(sfxBus, t, f, .11, .7); bell(sfxBus, t + .05, f * 1.5, .06, .5); },
  clank(g = .5) { const t = T0(), f = 280 + Math.random() * 160; for (const r of [1, 1.83, 2.71, 4.1]) tone(sfxBus, t, f * r, .16 / r + .05, { type: 'triangle', g: .17 * g }); noise(sfxBus, t, .07, { f: 2200, g: .32 * g, q: .9 }); },
  spin() { const t = T0(); for (let i = 0; i < 6; i++) tone(sfxBus, t + i * .09, 660 - i * 60, .1, { type: 'triangle', g: .13, f2: 430 - i * 45 }); this.clank(1); },
  land(h) { const t = T0(); tone(sfxBus, t, 130, .16, { g: .4, f2: 55 }); noise(sfxBus, t, .1, { f: 600, g: .28 }); this.clank(.5); },
  jump() { tone(sfxBus, T0(), 300, .5, { type: 'triangle', g: .1, f2: 760 }); },
  flip() { const t = T0(); noise(sfxBus, t, .3, { f: 700, f2: 2600, g: .2, a: .08 }); },
  pend() { bell(sfxBus, T0(), 196, .4, 2.2); this.clank(1); },
  key(i, g = 1) { const t = T0(), sc = [0, 2, 3, 5, 7, 8, 10], m = 50 + 12 * (i / 7 | 0) + sc[i % 7] - (i > 27 ? 12 : 0), f = mtof(m); tone(sfxBus, t, f, 1.3, { type: 'triangle', g: .19 * g, a: .004 }); tone(sfxBus, t, f * 2.002, .7, { g: .08 * g }); tone(sfxBus, t, f * 3.01, .3, { g: .035 * g }); noise(sfxBus, t, .02, { f: 1800, g: .06 * g }); },
  lap() { const t = T0();[0, 4, 7, 12].forEach((s, i) => comb(sfxBus, t + i * .07, 81 + s, .2)); },
  final() { const t = T0();[74, 74, 81, 86].forEach((m, i) => { comb(sfxBus, t + i * .11, m + 12, .22); bell(sfxBus, t + i * .11, mtof(m), .06, .8); }); },
  win() { const t = T0();[74, 78, 81, 86, 81, 86, 90, 93].forEach((m, i) => { comb(sfxBus, t + i * .12, m, .24); bell(sfxBus, t + i * .12, mtof(m - 12), .05, 1); }); },
  lose() { const t = T0();[81, 77, 74, 69].forEach((m, i) => comb(sfxBus, t + i * .18, m, .2)); },
  hello() { const t = T0(); noise(sfxBus, t, .05, { f: 2600, q: 6, g: .4 }); [74, 77, 81, 86].forEach((m, i) => comb(sfxBus, t + .05 + i * .075, m + 12, .2)); bell(sfxBus, t + .36, 1174, .07, 1.8); },
  ui(up = 1) { const t = T0(); noise(sfxBus, t, .02, { f: 3400, q: 4, g: .22 }); tone(sfxBus, t, up ? 740 : 520, .07, { type: 'triangle', g: .1 }); },
  crow(id) { const t = T0(); if (id === 'rooster')[[520, .1], [700, .1], [980, .34]].forEach(([f, d], i) => tone(sfxBus, t + i * .1, f, d, { type: 'sawtooth', g: .05, f2: i === 2 ? 620 : f * 1.1 })); if (id === 'whale') { noise(sfxBus, t, .5, { f: 2600, g: .16, a: .05, q: .8 }); tone(sfxBus, t, 240, .5, { type: 'triangle', g: .12, f2: 330 }); } if (id === 'beetle') { for (let i = 0; i < 10; i++) noise(sfxBus, t + i * .03, .02, { f: 900, g: .18, q: 3 }); } if (id === 'hare')[[900, .07], [1300, .09]].forEach(([f, d], i) => tone(sfxBus, t + i * .08, f, d, { type: 'square', g: .035, f2: f * 1.35 })); },
};
