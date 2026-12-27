// Game flow, input and HUD.
import { Track, Race, Car, RACERS, ZONES, LAPS, level } from './sim.js';
import * as view from './view.js';
import * as audio from './audio.js';
const $ = id => document.getElementById(id), { sfx } = audio, clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const store = { get(k, d) { try { return JSON.parse(localStorage.getItem('ow.' + k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem('ow.' + k, JSON.stringify(v)); } catch { } } };
const fmt = t => { const m = t / 60 | 0, s = t - m * 60; return m + ':' + (s < 10 ? '0' : '') + s.toFixed(2); };
let T, race = null, toys = [], state = 'load', mode = 'race', pick = store.get('pick', 0), lv = store.get('lv', 0), show = null, ghost = null, rec = null, paused = false, t = 0, seen = store.get('seen', 0), hintT = 0, resT = 0;
const touch = matchMedia('(pointer:coarse)').matches; document.body.classList.toggle('kb', !touch);
const scr = id => { for (const e of document.querySelectorAll('.scr')) e.classList.toggle('on', e.id === id); };
const COL = ['#f0b483', '#38b27c', '#4d8fe0', '#e6523a'];

// ------------------------------------------------ stage: upright, landscape, or turned sideways inside an upright frame
const stage = $('stage'), canFull = !!document.fullscreenEnabled && !/iPhone|iPod/.test(navigator.userAgent); // iPhone only lets video go full screen
 let side = false, SW = 0, SH = 0, SR = null, SL = 0, box = null;
// iPhone can report the old size for a moment after a turn, so watch the real box as well as the window
const size = () => { const r = $('probe').getBoundingClientRect(); box = [Math.round(r.width), Math.round(r.height)]; }; new ResizeObserver(size).observe($('probe'));
for (const e of ['resize', 'orientationchange', 'pageshow']) addEventListener(e, () => { for (const ms of [0, 60, 250, 600]) setTimeout(() => { size(); scrollTo(0, 0); if (state === 'title') fit(); }, ms); }); window.visualViewport?.addEventListener('resize', size);
const standalone = navigator.standalone || matchMedia('(display-mode: standalone)').matches;
function layout() {
  if (!box) size(); let [w, h] = box; if (standalone && touch) { const a = Math.min(screen.width, screen.height), b = Math.max(screen.width, screen.height);[w, h] = w > h ? [b, a] : [a, b]; } // launched from an icon: the whole screen is ours
  if (w > h) side = false; const r = side && touch; const lost = standalone && touch ? Math.max(0, h - Math.min(innerHeight, box[1], visualViewport?.height || h)) : 0;
  if (w === SW && h === SH && r === SR && lost === SL) return false; SL = lost; SW = w; SH = h; SR = r;
  const W = r ? h : w, H = r ? w : h, st = stage.style, c = document.body.classList; st.width = W + 'px'; st.height = H + 'px'; st.transform = r ? `translateX(${w}px) rotate(90deg)` : ''; stage.classList.toggle('side', r);
  st.setProperty('--w', W / 100 + 'px'); st.setProperty('--h', H / 100 + 'px'); st.setProperty('--m', Math.min(W, H) / 100 + 'px'); view.Q.w = W; view.Q.h = H;
  if (standalone && touch) { // From an icon, iPhone lays the page out short by the height of the status bar and draws fixed boxes only that far.
    // So the page becomes an ordinary one, tall enough to reach the real bottom, and the controls stay above the doubtful strip.
    document.documentElement.classList.add('app'); document.documentElement.style.setProperty('--full', h + 'px'); st.setProperty('--sb', h > w ? `max(env(safe-area-inset-bottom, 0px), env(safe-area-inset-top, 0px), ${lost}px)` : `max(env(safe-area-inset-bottom, 0px), ${lost}px)`); }
  c.toggle('pt', H > W); c.toggle('ls', W > H && H < 520); c.toggle('can', canFull || touch && h > w); $('pWide').textContent = canFull ? 'Full screen' : r ? 'Turn upright' : 'Turn sideways'; clearTouch(); fit(); return true;
}
// Phones can enlarge page text. Undo it where possible, then make the title fit whatever width it really has.
let grown = 0; function fit() {
  if (!grown) { const e = document.createElement('span'); e.textContent = 'Overwound toys wind'; e.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;font:400 40px Shrikhand'; document.body.append(e); const g = document.createElement('canvas').getContext('2d'); g.font = '400 40px Shrikhand'; const k = e.offsetWidth / g.measureText(e.textContent).width; e.remove(); grown = k; if (k > 1.02) document.documentElement.style.webkitTextSizeAdjust = 100 / k + '%'; }
  const h = document.querySelector('#title h1'), box = $('title'), was = box.classList.contains('on'); box.classList.add('on'); h.style.fontSize = ''; const c = getComputedStyle(box), room = (box.clientWidth - parseFloat(c.paddingLeft) - parseFloat(c.paddingRight)) * (document.body.classList.contains('ls') ? .58 : .975); if (h.offsetWidth > room) h.style.fontSize = parseFloat(getComputedStyle(h).fontSize) * room / h.offsetWidth + 'px'; if (!was) box.classList.remove('on');
}
const local = e => SR ? { x: e.clientY, y: SW - e.clientX } : { x: e.clientX, y: e.clientY };
function wideTap() { if (canFull) { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().then(() => screen.orientation?.lock?.('landscape').catch(() => { })).catch(() => { }); return; }
  side = !side; layout(); if (side) toast('For when rotation lock is on: hold your phone turned to the left.'); }
let toastT = 0; function toast(s) { let e = $('toast'); if (!e) { e = document.createElement('div'); e.id = 'toast'; e.style.cssText = 'position:absolute;left:50%;top:calc(16px + var(--st));transform:translateX(-50%);width:max-content;max-width:80%;background:var(--must);color:var(--ink);font-weight:700;padding:11px 18px;border-radius:12px;text-align:center;z-index:9'; stage.append(e); } e.textContent = s; e.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => e.hidden = true, 5000); }
// ------------------------------------------------ input
const keys = {}, inp = { steer: 0, wind: false, brake: false }; let sId = null, sX = 0, sVal = 0, autoGas = store.get('autogas', false);
addEventListener('keydown', e => { if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', ' '].includes(e.key) && state === 'race') e.preventDefault(); if (e.repeat) return; keys[e.code] = true; document.body.classList.add('kb');
  if (e.code === 'Escape' || e.code === 'KeyP') togglePause(); if (state === 'garage') { if (e.code === 'ArrowLeft') pickCar(-1); if (e.code === 'ArrowRight') pickCar(1); if (e.code === 'Enter' && document.activeElement.tagName !== 'BUTTON') start(); } else if (state === 'title' && !$('title').classList.contains('gate') && e.code === 'Enter' && document.activeElement.tagName !== 'BUTTON') openGarage('race'); });
addEventListener('keyup', e => keys[e.code] = false); addEventListener('blur', () => { for (const k in keys) keys[k] = false; });
// ---- touch. Left thumb: slider. Right thumb: rolls between gas, dial and brake without lifting.
const PAD = ['gas', 'dial', 'brk'], right = new Map(); let pads = null, slider = null, floatX = 0, floatY = 0;
const centre = e => { const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, r: Math.max(20, r.width / 2) }; };
function measure() { const th = $('thumb'); th.style.transform = ''; floatX = floatY = 0; pads = PAD.map(id => $(id).offsetParent || $(id).getBoundingClientRect().width ? { id, ...centre($(id)) } : null).filter(Boolean); slider = { x: th.offsetLeft + th.offsetWidth / 2, y: th.offsetTop + th.offsetHeight / 2, w: th.offsetWidth }; }
function clearTouch() { sId = null; sVal = 0; right.clear(); if ($('thumb')) $('thumb').style.transform = ''; pads = null; }
const near = (t, was) => { let best = null, bd = 1e9; for (const p of pads) { const d = Math.hypot(t.clientX - p.x, t.clientY - p.y) / p.r * (p.id === was ? .82 : 1); if (d < bd) { bd = d; best = p.id; } } return best; };
function steerAt(q) { const R = 46; let d = q.x - sX; if (d > R) { if (sFloat) sX += d - R; d = R; } if (d < -R) { if (sFloat) sX += d + R; d = -R; } sVal = d / R; if (sFloat) $('thumb').style.transform = `translate(${sX - slider.x}px,${floatY - slider.y}px)`; }
let sFloat = false; const playing = e => state === 'race' && !paused && !(e.target.closest && e.target.closest('button'));
addEventListener('pointerdown', () => audio.init()); addEventListener('touchend', () => audio.init());
addEventListener('touchstart', e => { if (!playing(e)) return; e.preventDefault(); document.body.classList.remove('kb'); if (!pads) measure();
  for (const t of e.changedTouches) { const q = local(t); if (q.x < view.Q.w * .46) { if (sId !== null) continue; sId = t.identifier; sFloat = Math.abs(q.x - slider.x) > slider.w / 2 + 26 || Math.abs(q.y - slider.y) > 74; sX = sFloat ? q.x : slider.x; floatY = q.y; steerAt(q); } else right.set(t.identifier, near(t)); } }, { passive: false });
addEventListener('touchmove', e => { if (state !== 'race') return; if (!paused) e.preventDefault(); if (!pads) return; for (const t of e.changedTouches) { if (t.identifier === sId) steerAt(local(t)); else if (right.has(t.identifier)) right.set(t.identifier, near(t, right.get(t.identifier))); } }, { passive: false });
const lift = e => { const live = new Set([...e.touches].map(t => t.identifier)); if (sId !== null && !live.has(sId)) { sId = null; sVal = 0; $('thumb').style.transform = ''; } for (const id of [...right.keys()]) if (!live.has(id)) right.delete(id); }; addEventListener('touchend', lift); addEventListener('touchcancel', lift);
addEventListener('contextmenu', e => e.preventDefault()); addEventListener('gesturestart', e => e.preventDefault());
let padStart = false; const held = id => { for (const v of right.values()) if (v === id) return true; return false; };
function readInput() {
  const k = (a, b) => keys[a] || keys[b] ? 1 : 0; let s = k('ArrowLeft', 'KeyA') - k('ArrowRight', 'KeyD'), w = k('Space', 'ShiftLeft') || keys.ShiftRight, b = k('ArrowDown', 'KeyS'), g = k('ArrowUp', 'KeyW');
  const p = navigator.getGamepads ? [...navigator.getGamepads()].find(Boolean) : null; if (p) { const x = p.axes[0] || 0; if (Math.abs(x) > .14) s = -x; const B = i => p.buttons[i] && p.buttons[i].pressed; if (B(14)) s = 1; if (B(15)) s = -1; if (B(0) || B(7)) g = true; if (B(2) || B(5)) w = true; if (B(1) || B(6)) b = true; if (B(9) && !padStart) togglePause(); padStart = B(9); }
  if (sId !== null) { const a = Math.abs(sVal); s = a < .08 ? 0 : -Math.sign(sVal) * (a - .08) / .92; }
  inp.steer = s; inp.wind = !!w || held('dial'); inp.brake = !!b || held('brk'); inp.gas = !inp.brake && (autoGas || !!g || inp.wind || held('gas'));
}
// ------------------------------------------------ screens
function title() { state = 'title'; race = null; view.clearToys(); toys = []; view.C.mode = 'orbit'; view.grade('foc', 40); scr('title'); fit(); setTimeout(fit, 400); audio.music('menu'); demo(); }
let demoRace = null; function demo() { demoRace = new Race(T, RACERS, { level: 1, laps: 999, seed: Date.now() % 1000 }); demoRace.time = 0; demoRace.cars[0].ai = { target: .7, off: 1, mood: .5, next: 0, hold: 0 }; toys = demoRace.cars.map(c => view.addToy(c.def.id)); }
function openGarage(m) { mode = m; state = 'garage'; race = demoRace = null; scr('garage'); audio.music('menu'); $('gLv').style.display = m === 'race' ? '' : 'none'; view.C.mode = 'pedestal'; view.C.t = 0; view.grade('foc', 7); pickCar(0); }
function pickCar(d) { pick = (pick + d + 4) % 4; store.set('pick', pick); const R = RACERS[pick]; $('gName').textContent = R.name; $('gKind').textContent = R.kind + ', no. ' + R.num; $('gLine').textContent = R.line; $('gStats').innerHTML = ['Top speed', 'Cornering', 'Winding', 'Weight'].map((n, i) => `<div class="stat"><b>${n}</b><span class="pips">${[1, 2, 3, 4, 5].map(k => `<i class="${k <= R.stats[i] ? 'f' : ''}"></i>`).join('')}</span></div>`).join('');
  view.clearToys(); show = Object.assign(new Car(R, 0), { x: 42, y: -5, z: 8.02, h: -1.75, slope: 0, show: 0 }); show.loc = { i: 655, z: 8.0 }; toys = [view.addToy(R.id)]; show.pop = 1; if (d) { sfx.ui(); if (audio.ready()) sfx.crow(R.id); } for (const b of $('gLv').children) b.classList.toggle('s', +b.dataset.l === lv); }
function start() {
  audio.init(); setGas(); idle = 0; view.clearToys(); const me = RACERS[pick], solo = mode === 'time'; race = new Race(T, solo ? [me] : [me, ...RACERS.filter(r => r !== me)], { level: lv, solo, seed: Date.now() % 9999 }); toys = race.cars.map(c => view.addToy(c.def.id)); state = 'race'; paused = false; demoRace = null; scr('hud'); view.C.mode = 'chase'; view.snapCam(race.cars[0]); view.grade('foc', 7); audio.music('off'); lastCnt = 9; resT = 0; boostHeld = 0; finalLap = false;
  rec = []; const g = solo && store.get('ghost', null); ghost = g && g.d ? { ...g, toy: view.addToy(g.id, true), s: Object.assign(new Car(RACERS.find(r => r.id === g.id), 9), { loc: { i: 0 } }) } : null;
  $('map').innerHTML = `<path d="M${T.x.map((x, i) => i % 6 ? '' : x.toFixed(0) + ' ' + (-T.y[i]).toFixed(0)).filter(Boolean).join('L')}Z" fill="none" stroke="#0a1a1f" stroke-width="13" stroke-linejoin="round"/><path d="M${T.x.map((x, i) => i % 6 ? '' : x.toFixed(0) + ' ' + (-T.y[i]).toFixed(0)).filter(Boolean).join('L')}Z" fill="none" stroke="#f7e6c2" stroke-width="7" stroke-linejoin="round"/>` + race.cars.map((c, i) => `<circle r="${i ? 7 : 9.5}" fill="${COL[RACERS.indexOf(c.def)]}" stroke="${i ? '#1b1b2b' : '#fff'}" stroke-width="3"/>`).reverse().join(''); dots = [...$('map').querySelectorAll('circle')].reverse();
  $('pos').style.display = solo ? 'none' : ''; $('lap').style.top = solo ? 'calc(18px + var(--st))' : ''; hint(document.body.classList.contains('kb') ? 'Hold W or Up for gas. Hold it now for a fast start.' : 'Hold Gas with your right thumb. Hold it now for a fast start.', 4.2);
}
let dots = [], lastCnt = 9, boostHeld = 0, finalLap = false;
function msg(s, c = '#f7e6c2') { const m = $('msg'); m.textContent = s; m.style.color = c; m.classList.remove('p'); void m.offsetWidth; m.classList.add('p'); }
function hint(s, d = 4) { if (s) { $('hint').textContent = s; $('hint').classList.add('on'); hintT = d; } else $('hint').classList.remove('on'); }
function setGas() { document.body.classList.toggle('ag', autoGas); $('pGas').textContent = autoGas ? 'Gas automatic' : 'Gas by hand'; clearTouch(); }
function togglePause() { if (state !== 'race') return; clearTouch(); setGas(); paused = !paused; $('pause').classList.toggle('on', paused); audio.duck(paused); if (paused && race) audio.engine(race.cars[0], false, 0); }
const ord = n => ['', 'st', 'nd', 'rd', 'th'][n];
function results() {
  state = 'res'; const me = race.cars[0], solo = mode === 'time', best = store.get('best', {}), total = me.finish, bl = Math.min(...me.laps), out = [];
  if (solo) { const g = store.get('ghost', null), newBest = !g || total < g.t; $('rT').textContent = newBest ? (g ? 'New best' : 'Time set') : 'Close'; $('rL').innerHTML = me.laps.map((l, i) => `<li class="${l === bl ? 'me' : ''}"><span>${i + 1}</span><span>Lap ${i + 1}</span><span>${fmt(l)}</span></li>`).join('') + `<li><span></span><span>Total</span><span>${fmt(total)}</span></li>`; $('rB').textContent = newBest ? 'Your ghost will race this run next time.' : `Best so far ${fmt(g.t)}. You were ${(total - g.t).toFixed(2)} seconds off.`; if (newBest) store.set('ghost', { id: me.def.id, t: total, d: rec }); if (newBest) sfx.win(); else sfx.lose(); }
  else { const left = race.order.map(c => ({ n: c.def.name, me: c === me, t: c.finish || race.time + Math.max(.3, (LAPS * T.N - c.prog) / 29) })); $('rT').textContent = ['', 'First home', 'Second', 'Third', 'Wound down'][me.pos]; $('rL').innerHTML = left.map((c, i) => `<li class="${c.me ? 'me' : ''}"><span>${i + 1}</span><span>${c.n}</span><span>${fmt(c.t)}</span></li>`).join(''); $('rB').textContent = 'Your best lap: ' + fmt(bl); if (me.pos === 1) sfx.win(); else sfx.lose(); }
  scr('res'); audio.music('end'); store.set('seen', ++seen);
}
// ------------------------------------------------ race events to sound, sparks and words
function events() {
  const me = race.cars[0]; for (const e of race.ev) { const c = e.car, mine = c === me || e.data === me, near = c && Math.hypot(c.x - me.x, c.y - me.y) < 16; switch (e.type) {
    case 'go': hint(''); sfx.go(); audio.music('race'); break;
    case 'boost': view.burst(c, e.data); if (c === me) { sfx.boost(e.data); view.C.shake = .05 * e.data; if (e.data === 3) msg('Perfect tension!', '#ffd05a'); if (e.data >= 2) sfx.crow(c.def.id); } if (c.def.id === 'whale') view.spout(c); break;
    case 'slip': view.screws(c); if (c === me) { sfx.slip(); msg('Overwound!', '#ff6a4a'); view.C.shake = .25; if (seen < 3) hint('The spring slipped. Let go before the needle reaches the end.'); } break;
    case 'fizz': if (c === me) { sfx.fizz(); if (seen < 2) hint(c.wdir ? 'Hold a little longer to store a boost.' : 'Steer into a corner while you wind.', 2.5); } break;
    case 'cog': if (c === me) sfx.cog(c.cogs); if (near) view.stars(e.data.x, e.data.y, e.data.z, 5); break;
    case 'wall': if (near) view.dustPuff(c, [1, .9, .7], 5, .2); if (c === me) { sfx.clank(Math.min(1, .3 + e.data)); view.C.shake = .12 * e.data + .03; buzz(12); } break;
    case 'bump': if (mine) { sfx.clank(.5); view.C.shake = .06; view.sparks(c, 2, [5, 4, 2]); } break;
    case 'spin': view.stars(c.x, c.y, c.z, 10); if (near) sfx.spin(); if (c === me) { view.C.shake = .25; buzz(40); } break;
    case 'ram': if (c === me) msg('Rammed!', '#7fe0c8'); break;
    case 'pend': if (c === me) { sfx.pend(); msg('Bonk!', '#ffd05a'); } break;
    case 'jump': if (c === me) { sfx.jump(); if (seen < 3) hint(document.body.classList.contains('kb') ? 'Tap Space in the air for a flip and a landing boost' : 'Tap Wind in the air for a flip and a landing boost', 1.6); } break;
    case 'flip': if (c === me) sfx.flip(); break;
    case 'land': view.dustPuff(c, [.5, .8, .5], 10, .22); if (c === me) { sfx.land(e.data); view.C.shake = .12; buzz(15); } break;
    case 'lap': if (c === me && !c.finish && c.lap < LAPS) { if (c.lap === LAPS - 1) { msg('Final lap!', '#ff6a4a'); sfx.final(); audio.music('final'); } else { msg('Lap ' + (c.lap + 1)); sfx.lap(); } } break;
    case 'finish': if (c === me) { resT = 2.6; msg(mode === 'time' ? 'Finished!' : ['', 'First home!', 'Second!', 'Third!', 'Fourth'][race.cars.filter(q => q.finish).length], '#ffd05a'); view.confetti(-14, -56, 0); view.C.mode = 'finish'; view.C.t = 0; audio.music('off'); sfx.go(); } break; } }
  race.ev.length = 0;
}
const buzz = ms => { try { navigator.vibrate && navigator.vibrate(ms); } catch { } };
// ------------------------------------------------ the mainspring dial
const dg = $('dial').getContext('2d');
function dial(me) {
  const g = dg, c = 158, w = me.winding || race.time < 0 ? me.ten : 0, hot = w > ZONES[2], jig = hot ? (Math.random() - .5) * 7 : 0; g.clearRect(0, 0, 316, 316); g.save(); g.translate(c + jig, c + (hot ? (Math.random() - .5) * 7 : 0));
  g.fillStyle = '#071418a0'; g.beginPath(); g.arc(0, 0, 150, 0, 7); g.fill(); const a0 = Math.PI * .75, A = Math.PI * 1.5, arc = (r, u, v, col, lw) => { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); g.arc(0, 0, r, a0 + A * u, a0 + A * v); g.stroke(); };
  const on = (z, n) => w >= z ? 1 : .42; arc(134, 0, ZONES[0], '#f7e6c255', 18); g.globalAlpha = on(ZONES[0]); arc(134, ZONES[0] + .008, ZONES[1], '#e8a92e', 18); g.globalAlpha = on(ZONES[1]); arc(134, ZONES[1] + .008, ZONES[2], '#ef7a2c', 18); g.globalAlpha = on(ZONES[2]); arc(134, ZONES[2] + .008, 1, '#ff4326', 24); g.globalAlpha = 1;
  // the spring: loose coils when idle, tight when wound
  const turns = 3.2 + w * 5.5, r0 = 16, r1 = 104 - w * 38; g.strokeStyle = me.slip > 0 ? '#7a6a55' : hot ? '#fff1c9' : w > ZONES[1] ? '#ffb35a' : '#f7e6c2'; g.lineWidth = 7 - w * 2; g.lineCap = 'round'; g.beginPath(); for (let i = 0; i <= 150; i++) { const k = i / 150, a = k * turns * 6.283 + t * (me.boost > 0 ? -14 : .0) - w * 9, r = r0 + (r1 - r0) * Math.pow(k, .9) + (me.slip > 0 ? Math.sin(i * .9 + t * 30) * 9 : 0); g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.stroke();
  if (w > 0) { const a = a0 + A * Math.min(1, w); g.strokeStyle = '#fff'; g.lineWidth = 7; g.beginPath(); g.moveTo(Math.cos(a) * 112, Math.sin(a) * 112); g.lineTo(Math.cos(a) * 150, Math.sin(a) * 150); g.stroke(); }
  g.fillStyle = '#f7e6c2'; g.font = '700 32px Barlow, sans-serif'; g.textAlign = 'center'; g.fillText(w >= ZONES[0] ? 'Let go' : 'Wind', 0, 140); g.restore();
}
function hud(me) {
  const n = race.time < 0 ? Math.ceil(-race.time) : 0; if (n !== lastCnt) { if (n > 0 && n <= 3) { $('cnt').textContent = n; sfx.tick(n); } else if (n === 0 && lastCnt < 9) { $('cnt').textContent = 'Go!'; setTimeout(() => $('cnt').textContent = '', 800); } else $('cnt').textContent = ''; lastCnt = n; }
  $('pos').innerHTML = me.pos + '<sup>' + ord(me.pos) + '</sup>'; $('lap').innerHTML = `Lap ${clamp(me.lap + 1, 1, LAPS)} of ${LAPS} <span id="cogs">&nbsp;&#9881;&#xFE0E; ${me.cogs}</span>`; $('time').textContent = fmt(Math.max(0, me.finish || race.time)); race.cars.forEach((c, i) => { dots[i].setAttribute('cx', c.x.toFixed(1)); dots[i].setAttribute('cy', (-c.y).toFixed(1)); });
  $('thumb').firstChild.style.transform = `translateX(${-inp.steer * 46}px)`; for (const [id, v] of [['gas', inp.gas], ['dial', inp.wind], ['brk', inp.brake]]) $(id).classList.toggle('dn', v); dial(me);
}
let idle = 0;
function coach(me, dt) { if (race.time > 0 && !me.finish && me.v < 3 && !me.gas && !me.spin) { idle += dt; if (idle > 1.1) hint(document.body.classList.contains('kb') ? 'Hold W or Up for gas' : 'Hold Gas to go', .4); } else idle = 0; if (hintT > 0) { hintT -= dt; if (hintT <= 0) hint(''); } if (seen >= 2 || race.time < 0 || hintT > 0) return; const kb = document.body.classList.contains('kb'), i = me.loc.i; if (me.lap === 0 && i > 40 && i < 60 && !me.ten) hint(kb ? 'Left turn ahead: steer and hold Space to wind' : 'Left turn ahead: steer, and roll your thumb from Gas to Wind', 3.2); if (me.winding && me.ten > ZONES[1] && me.ten < ZONES[2] && me.lap === 0) hint('Let go for a boost, or hold for more', 1); }
// ------------------------------------------------ loop
let last = 0, acc = 0, slow = 0, n = 0, sum = 0; const DT = 1 / 120;
function advance(dt) {
  t += dt; let hits = [];
  if (state === 'race' || state === 'res') {
    if (!paused) { const me = race.cars[0]; readInput(); if (!me.finish) { me.steer = inp.steer; me.wind = inp.wind; me.brake = inp.brake; me.gas = inp.gas; } acc += dt; while (acc >= DT) { race.step(DT); acc -= DT; if (rec && !me.finish && race.time >= 0) { const k = race.time * 12 | 0; if (rec.length <= k * 4) rec.push(+me.x.toFixed(2), +me.y.toFixed(2), +me.z.toFixed(2), +(me.h + me.yaw).toFixed(3)); } } events(); if (state === 'race' && resT > 0 && (resT -= dt) <= 0) results();
      race.cars.forEach((c, i) => { fx(c, dt, i === 0); view.updateToy(toys[i], c, dt, t); }); if (ghost) runGhost(dt); hits = view.updateWorld(race, dt, t); if (state === 'race') { hud(me); coach(me, dt); } audio.engine(me, state === 'race' && !me.finish && race.time > 0, dt); view.grade('boost', me.boost > 0 ? Math.min(1, me.boost * 3) * .9 : 0); view.camera(dt, t, me, race); }
    for (const [k, c] of hits) { const d = Math.hypot(c.x - race.cars[0].x, c.y - race.cars[0].y); if (d < 30) sfx.key(k, c === race.cars[0] ? 1 : .3 * (1 - d / 30)); }
  } else if (demoRace) { acc += dt; while (acc >= DT) { demoRace.step(DT); acc -= DT; } for (const e of demoRace.ev) if (e.type === 'boost') view.burst(e.car, e.data); demoRace.ev.length = 0; demoRace.cars.forEach((c, i) => { fx(c, dt); view.updateToy(toys[i], c, dt, t); }); view.updateWorld(demoRace, dt, t); view.grade('boost', 0); view.camera(dt, t); }
  else if (show) { show.h += dt * .35; show.pop = Math.max(0, show.pop - dt * 2.2); show.z = 8.02 + show.pop * show.pop * 2.2; show.show = Math.sin(t * .9) > .55 ? 1 : 0; show.v = 5; view.updateToy(toys[0], show, dt, t); view.updateWorld(null, dt, t); view.grade('boost', 0); view.camera(dt, t, { x: show.x, y: show.y, z: 8.02 }); }
}
function fx(c, dt, me) { c.fxT = (c.fxT || 0) + dt; if (c.fxT < .024) return; c.fxT = 0; if (c.winding && !c.air) { const L = level(c.ten); view.sparks(c, L ? 1 : 0, L === 3 ? [18, 9, 5] : L === 2 ? [13, 5, 1] : [7, 5, 1.6]); if (Math.random() < .5) view.dustPuff(c, c.loc.surf === 'felt' ? [.3, .7, .4] : [.9, .8, .65], 1, .09); } if (c.boost > 0) view.trail(c, c.boostL === 3 ? [14, 5, 2] : [9, 5, 1.6]); }
function runGhost(dt) { const g = ghost, s = g.s, k = Math.max(0, race.time) * 12, i = Math.min(g.d.length / 4 - 2, k | 0), f = Math.min(1, k - i), a = i * 4, b = a + 4, D = g.d, mix = j => D[a + j] + (D[b + j] - D[a + j]) * f; s.x = mix(0); s.y = mix(1); s.z = mix(2); s.h = D[a + 3] + Math.atan2(Math.sin(D[b + 3] - D[a + 3]), Math.cos(D[b + 3] - D[a + 3])) * f; s.v = 28; view.updateToy(g.toy, s, dt, t); g.toy.root.visible = race.time > .4; }
const tune = {}; let fade = 0; function frame(now) {
  requestAnimationFrame(frame); const raw = Math.min(.1, (now - last) / 1000 || .016); last = now; if (window.__hold) return; const turned = layout(), dt = Math.min(.05, raw); advance(dt); fade = Math.min(1, fade + dt * 1.6); view.grade('fade', fade); if (!paused || turned) { if (turned && race) { view.camera(0, t, race.cars[0], race); } view.render(t); }
  // hold frame rate by trading resolution, never the other way round
  if (state !== 'load' && !document.hidden && !paused) { sum += raw; if (++n === 50) { const f = sum / n; n = sum = 0;
    if (tune.was) { if (f > tune.was * .94) { view.Q.dpr = tune.from; view.resize(); tune.stop = true; } tune.was = 0; } // no gain: the device caps its frame rate, so keep the sharp picture
    else if (f > 1 / 47 && !tune.stop && view.Q.dpr > .5) { if (++slow > 1) { tune.was = f; tune.from = view.Q.dpr; view.Q.dpr = Math.max(.5, view.Q.dpr * .8); view.resize(); slow = 0; } } else slow = 0; } }
}
document.addEventListener('visibilitychange', () => { if (document.hidden && state === 'race' && !paused) togglePause(); audio.sleep(document.hidden); });
const on = (id, f) => $(id).addEventListener('click', () => { audio.init(); sfx.ui(); f(); });
on('bRace', () => openGarage('race')); on('bTime', () => openGarage('time')); on('gPrev', () => pickCar(-1)); on('gNext', () => pickCar(1)); on('gBack', title); on('gGo', start); on('rAgain', start); on('rCar', () => openGarage(mode)); on('rHome', title); on('pauseB', togglePause); on('pGo', togglePause); on('pRe', () => { togglePause(); start(); }); on('pQuit', () => { togglePause(); title(); }); on('hOk', () => { scr('title'); });
on('pGas', () => { autoGas = !autoGas; store.set('autogas', autoGas); setGas(); }); on('pWide', wideTap); on('bHelp', () => { $('help').classList.add('on'); }); 
// ---- on its own website: offer the home screen icon, which is the only way to lose Safari's bars on iPhone
const site = window === window.parent && !/claude/.test(location.hostname);
if (site && touch && !standalone) { $('bIcon').hidden = false; on('bIcon', () => $('icon').classList.add('on')); on('iOk', () => scr('title')); }
if (site && 'serviceWorker' in navigator && location.protocol === 'https:') { const had = !!navigator.serviceWorker.controller; navigator.serviceWorker.register('./sw.js').catch(() => { }); navigator.serviceWorker.addEventListener('controllerchange', () => { if (had && state === 'title') location.reload(); }); }
// ------------------------------------------------ sound: two sliders, shown on the title's sound panel and in the pause menu
const vols = { music: store.get('vol.music', store.get('music', true) ? .8 : 0), sfx: store.get('vol.sfx', store.get('sfx', true) ? .8 : 0) }; let muted = store.get('mute', false);
const COG = `<svg viewBox="-20 -20 40 40"><path d="${[...Array(40)].map((_, i) => { const a = i * Math.PI / 20, r = i % 4 < 2 ? 19 : 15; return (i ? 'L' : 'M') + (r * Math.cos(a)).toFixed(1) + ' ' + (r * Math.sin(a)).toFixed(1); }).join('')}Z" fill="#e8a92e" stroke="#1b1b2b" stroke-width="2"/><circle r="7" fill="#f7e6c2" stroke="#1b1b2b" stroke-width="2"/><path d="M-2 -7h4v5h-4z" fill="#1b1b2b"/></svg>`;
function drawMix() { audio.setVol('music', vols.music); audio.setVol('sfx', vols.sfx); audio.setMute(muted);
  for (const e of document.querySelectorAll('.vol')) { const v = vols[e.dataset.k], n = Math.round(v * 100); e.style.setProperty('--v', v); e.setAttribute('aria-valuenow', n); e.parentNode.classList.toggle('off', muted || !n); e.nextElementSibling.textContent = muted ? 'Off' : n; }
  for (const e of document.querySelectorAll('.mute')) e.textContent = muted ? 'Unmute' : 'Mute all'; $('bSnd').classList.toggle('off', muted || !(vols.music + vols.sfx)); }
function setVol(k, v) { vols[k] = Math.round(clamp(v, 0, 1) * 20) / 20; if (muted) { muted = false; store.set('mute', false); } store.set('vol.' + k, vols[k]); drawMix(); }
for (const box of document.querySelectorAll('.mix')) { box.innerHTML = [['music', 'Music'], ['sfx', 'Effects']].map(([k, n]) => `<div class="mrow"><span>${n}</span><div class="vol" data-k="${k}" role="slider" tabindex="0" aria-label="${n} volume" aria-valuemin="0" aria-valuemax="100"><i></i><b>${COG}</b></div><output></output></div>`).join('');
  for (const e of box.querySelectorAll('.vol')) { const k = e.dataset.k; let live = false; const at = q => { const r = e.getBoundingClientRect(), f = SR ? (q.clientY - r.top) / r.height : (q.clientX - r.left) / r.width, v = vols[k]; setVol(k, (f - .06) / .88); if (vols[k] !== v && k === 'sfx') sfx.ui(); };
    e.addEventListener('pointerdown', q => { live = true; try { e.setPointerCapture(q.pointerId); } catch { } at(q); }); e.addEventListener('pointermove', q => live && at(q)); for (const n of ['pointerup', 'pointercancel']) e.addEventListener(n, () => live = false);
    e.addEventListener('keydown', q => { const d = { ArrowLeft: -.05, ArrowDown: -.05, ArrowRight: .05, ArrowUp: .05 }[q.key]; if (d) { q.preventDefault(); q.stopPropagation(); setVol(k, vols[k] + d); } }); } }
const toggleMute = () => { muted = !muted; store.set('mute', muted); drawMix(); }; for (const e of document.querySelectorAll('.mute')) e.addEventListener('click', () => { audio.init(); toggleMute(); sfx.ui(); }); addEventListener('keydown', e => { if (e.code === 'KeyM' && !e.repeat) toggleMute(); }); on('bSnd', () => $('sound').classList.add('on')); on('sOk', () => scr('title'));
// Phones stay silent until the first tap, so the first tap is the front door and the music comes in with it.
function gate() { $('title').classList.add('gate'); audio.music('menu'); $('bTap').focus({ preventScroll: true }); }
$('bTap').addEventListener('click', () => { audio.init(); $('title').classList.remove('gate'); fit(); sfx.hello(); });
$('gLv').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; lv = +b.dataset.l; store.set('lv', lv); sfx.ui(); for (const q of $('gLv').children) q.classList.toggle('s', q === b); });
$('hL').innerHTML = (touch ? ['Hold <b>Gas</b> with your right thumb. Slide your left thumb to steer.', 'In a corner, roll your right thumb from Gas onto <b>Wind</b>. The toy slides and the spring tightens. You keep full steering and gas.', 'Roll back to Gas, or let go, for a boost. The closer to the red end, the bigger it is.', 'Hold too long and the spring slips. You lose speed and two cogs.', 'Tap Wind in the air to flip for a landing boost.', 'Prefer automatic gas? Switch it in the pause menu.'] : ['<kbd>W</kbd> or up is gas. Steer with <kbd>A</kbd> <kbd>D</kbd> or the arrow keys.', 'In a corner, hold <kbd>Space</kbd>. The toy slides, the spring winds, and you keep full steering.', 'Let go for a boost. The closer to the red end, the bigger it is.', 'Hold too long and the spring slips. You lose speed and two cogs.', 'Tap <kbd>Space</kbd> in the air to flip for a landing boost.', 'Cogs raise your top speed. Boost into rivals to spin them.', '<kbd>S</kbd> brakes, <kbd>Esc</kbd> pauses. A gamepad works too.']).map(x => `<li>${x}</li>`).join('');
(async () => {
  try { layout(); T = new Track(await (await fetch('assets/track.json')).json()); const L = ['Oiling the axles', 'Cutting the cogs', 'Printing the tin', 'Lighting the lamp', 'Tuning the piano']; await document.fonts.ready;
    await view.load($('c'), T, p => { $('bar').firstChild.style.width = Math.max(4, p * 100) + '%'; $('ltxt').textContent = L[Math.min(4, p * 5 | 0)]; }); fit(); drawMix(); title(); gate(); requestAnimationFrame(frame);
    window.__ow = { view, start, openGarage, title, advance, results, audio, vols, layout, wideTap, inp, get race() { return race; }, set(k, v) { if (k === 'pick') pick = v; if (k === 'lv') lv = v; if (k === 'mode') mode = v; } }; }
  catch (e) { console.error(e); $('ltxt').textContent = 'This device could not start the 3D view. Try Safari or Chrome on a recent device.'; }
})();
