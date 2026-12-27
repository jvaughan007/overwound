// Overwound race simulation. No rendering in here, so it can run headless in tests.
// Plane coordinates: x right, y away from the desk's front edge, z up. Units are centimetres.
export const G = 55, ROAD_Z = 0.16, CAR_R = 1.12, LAPS = 3;
export const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

export const RACERS = [
  { id: 'hare', name: 'Juniper', kind: 'The hare', num: 3, speed: 29.6, turn: 1.86, wind: 1.16, mass: .85, boost: 1.0, slack: 0,
    line: 'Winds faster than anyone. Slips faster too.', stats: [3, 4, 5, 2] },
  { id: 'beetle', name: 'Baron Verdi', kind: 'The beetle', num: 8, speed: 30.7, turn: 1.68, wind: .94, mass: 1.25, boost: 1.0, slack: 0,
    line: 'Highest top speed on the bench. Turns like furniture.', stats: [5, 2, 3, 4] },
  { id: 'whale', name: 'Captain Brine', kind: 'The whale', num: 1, speed: 29.9, turn: 1.74, wind: .97, mass: 1.45, boost: 1.22, slack: 0,
    line: 'Heavy, with a long release. Good at making room.', stats: [4, 3, 3, 5] },
  { id: 'rooster', name: 'Reveille', kind: 'The rooster', num: 5, speed: 29.7, turn: 1.96, wind: 1.02, mass: 1.0, boost: 1.0, slack: .05,
    line: 'Sharpest in the corners, with a forgiving spring.', stats: [3, 5, 4, 3] },
];
// tension thresholds: below ZONES[0] nothing happens on release; above 1 the spring slips
export const ZONES = [.28, .56, .82];
const RATE = .60, SLIDE = 1.45; // how fast the spring winds, how much tighter a sliding toy turns
const BOOST_T = [0, .55, 1.05, 1.75], BOOST_V = [0, .26, .33, .42];

export class Track {
  constructor(d) {
    Object.assign(this, d); this.N = d.x.length;
    this.h = d.tx.map((t, i) => Math.atan2(d.ty[i], t));
    this.k = d.x.map((_, i) => { let s = 0; for (let j = -2; j <= 2; j++) { const a = (i + j - 1 + this.N) % this.N, b = (i + j + 1 + this.N) % this.N; s += wrap(this.h[b] - this.h[a]) / 2; } return s / 5; });
    this.raceLine();
  }
  raceLine() { // relax a rubber band between the curbs
    const N = this.N, L = new Float64Array(N);
    for (let it = 0; it < 900; it++) for (let i = 0; i < N; i++) {
      const a = (i - 5 + N) % N, b = (i + 5) % N;
      const ax = this.x[a] - this.ty[a] * L[a], ay = this.y[a] + this.tx[a] * L[a], bx = this.x[b] - this.ty[b] * L[b], by = this.y[b] + this.tx[b] * L[b];
      const t = ((ax + bx) / 2 - this.x[i]) * -this.ty[i] + ((ay + by) / 2 - this.y[i]) * this.tx[i], m = this.w[i] - 1.7;
      L[i] = clamp(L[i] + .5 * (t - L[i]), -m, m);
    }
    this.line = L;
  }
  // locate (x,y) near sample i0; writes s (float index), lat, and returns this.loc
  locate(x, y, i0, o) {
    const N = this.N; let best = 1e9, bi = i0;
    for (let d = -10; d <= 14; d++) { const i = (i0 + d + N) % N, q = (x - this.x[i]) ** 2 + (y - this.y[i]) ** 2; if (q < best) { best = q; bi = i; } }
    const dx = x - this.x[bi], dy = y - this.y[bi]; let f = clamp(dx * this.tx[bi] + dy * this.ty[bi], -.6, .6);
    o.i = bi; o.s = (bi + f + N) % N; const j = Math.floor(o.s) % N, n = (j + 1) % N, t = o.s - Math.floor(o.s);
    const cx = this.x[j] + (this.x[n] - this.x[j]) * t, cy = this.y[j] + (this.y[n] - this.y[j]) * t;
    let tx = this.tx[j] + (this.tx[n] - this.tx[j]) * t, ty = this.ty[j] + (this.ty[n] - this.ty[j]) * t; const l = Math.hypot(tx, ty); tx /= l; ty /= l;
    o.tx = tx; o.ty = ty; o.lat = (x - cx) * -ty + (y - cy) * tx; o.w = this.w[j]; o.cx = cx; o.cy = cy;
    const zj = this.z[j], zn = this.z[n]; o.z = (Math.abs(zn - zj) > 3 ? zj : zj + (zn - zj) * t) + ROAD_Z; o.surf = this.surf[j];
    return o;
  }
  at(s, lat, o = {}) { const N = this.N; s = ((s % N) + N) % N; const j = Math.floor(s), n = (j + 1) % N, t = s - j;
    o.x = this.x[j] + (this.x[n] - this.x[j]) * t - this.ty[j] * lat; o.y = this.y[j] + (this.y[n] - this.y[j]) * t + this.tx[j] * lat; o.z = this.z[j] + ROAD_Z; o.h = this.h[j]; return o; }
}

export class Car {
  constructor(def, i) { Object.assign(this, { def, i, x: 0, y: 0, z: 0, h: 0, v: 0, vz: 0, air: false, airT: 0, prog: 0, lap: 0, ten: 0, winding: false, wdir: 0, wasWind: false, slip: 0, boost: 0, boostV: 0, boostL: 0, cogs: 0, spin: 0, safe: 0, draft: 0, yaw: 0, steerS: 0, flip: 0, flipT: 0, om: 0, side: 0, finish: 0, laps: [], lapT: 0, slope: 0, wall: 0, steer: 0, wind: false, brake: false, gas: true, lean: 0, ai: null, grace: 0 }); this.loc = { i: 0 }; }
}

export class Race {
  constructor(track, defs, opt = {}) {
    this.t = track; this.opt = Object.assign({ level: 1, laps: LAPS, solo: false }, opt); this.time = -4.2; this.clock = 0; this.ev = [];
    this.rng = mulberry(opt.seed || 7);
    this.cars = defs.map((d, i) => new Car(d, i));
    this.cars.forEach((c, k) => { // player (index 0) starts at the back of the grid
      const slot = this.opt.solo ? 0 : this.cars.length - 1 - k, p = track.at(-6 - slot * 5.2, slot % 2 ? -2.7 : 2.7);
      c.x = p.x; c.y = p.y; c.h = p.h; c.loc.i = Math.round((track.N - 6 - slot * 5.2)) % track.N; track.locate(c.x, c.y, c.loc.i, c.loc); c.z = c.loc.z; c.prog = c.loc.s - track.N;
      if (k > 0) c.ai = { target: .7, off: 0, mood: this.rng(), next: 0, hold: 0 };
    });
    this.cogs = [];
    const add = (s, lats) => lats.forEach(l => { const p = track.at(s, l); this.cogs.push({ x: p.x, y: p.y, z: p.z, off: 0 }); });
    const M = track.N; // rows of cogs, placed on tempting but not always ideal lines
    [[70, [-3, 0, 3]], [130, [3.4]], [136, [3.6]], [142, [3.4]], [205, [-2]], [212, [-2.4]], [262, [0]], [270, [-1.5]], [278, [1.5]], [300, [-3, 0, 3]], [352, [0]], [358, [0]], [438, [-3.2]], [445, [-3.6]], [452, [-3.2]], [520, [2.6]], [527, [2.8]], [585, [-2, 2]], [655, [3]], [662, [3.4]], [669, [3]], [735, [-3, 0, 3]], [860, [3.2]], [867, [3.6]], [874, [3.2]]].forEach(([s, l]) => add(s % M, l));
    this.order = this.cars.slice(); this.over = false;
  }
  emit(type, car, data) { this.ev.push({ type, car, data }); }
  pend() { return Math.sin(this.clock * 2.15) * .62; }
  step(dt) {
    this.time += dt; this.clock += dt; const go = this.time >= 0;
    for (const c of this.cars) { if (c.ai) this.think(c, dt); if (go) this.drive(c, dt); else { c.v = 0; c.ten = c.wind || c.gas && !c.ai ? Math.min(.8, c.ten + dt * .28) : Math.max(0, c.ten - dt); c.winding = c.wind; c.wasWind = c.wind; } }
    if (go && !this.started) { this.started = true; this.emit('go'); for (const c of this.cars) { if (c.ai) c.ten = this.rng() * .7; const L = level(c.ten); if (L) this.fire(c, L); c.ten = 0; c.winding = false; c.grace = .2; } }
    if (go) { this.contacts(dt); this.pickups(dt); this.pendulum(); }
    const key = c => c.finish ? 1e7 - c.finish : c.prog; this.order.sort((a, b) => key(b) - key(a)); this.order.forEach((c, i) => c.pos = i + 1);
  }
  fire(c, L) { c.boost = BOOST_T[L] * c.def.boost; c.boostV = BOOST_V[L]; c.boostL = L; this.emit('boost', c, L); }
  hurt(c, t, lose) { if (c.safe > 0 || c.spin > 0) return false; c.spin = t; c.safe = t + 1.8; c.ten = 0; c.winding = false; c.boost = 0; const n = Math.min(lose, c.cogs); c.cogs -= n; this.emit('spin', c, n); return true; }
  drive(c, dt) {
    const T = this.t, d = c.def, sc = c.scale || 1;
    c.lapT += dt; for (const k of ['slip', 'spin', 'safe', 'wall', 'grace']) if (c[k] > 0) c[k] -= dt;
    let steer = c.steer; if (c.finish) { steer = this.follow(c, 9, 0); c.wind = false; }
    c.steerS += (steer - c.steerS) * Math.min(1, dt * 15);
    // -------- winding
    const press = c.wind && !c.wasWind; c.wasWind = c.wind;
    if (press && c.air && c.airT > .06 && !c.flip) { c.flip = 1; c.flipT = 0; this.emit('flip', c); }
    // A press always takes hold at once. Going straight it primes the spring; a corner winds it the rest of the way.
    if (c.wind && !c.winding && !c.air && c.slip <= 0 && c.spin <= 0 && c.grace <= 0) { c.winding = true; c.wdir = 0; c.ten = 0; c.lean = 0; this.emit('windstart', c); }
    if (c.winding) {
      // steering stays free. The spring feeds on a sustained lean, so weaving on a straight gains nothing.
      c.lean += (c.steerS * Math.min(1, c.v / 12) - c.lean) * Math.min(1, dt * 5); const pull = Math.abs(c.lean); c.wdir = pull > .16 ? Math.sign(c.lean) : 0;
      if (!c.wind) { const L = level(c.ten); c.winding = false; if (L) this.fire(c, L); else this.emit('fizz', c); c.ten = 0; }
      else if (!c.air) {
        const prime = ZONES[0] - .02; if (pull > .16) c.ten += RATE * d.wind * Math.min(1, .25 + pull * 1.05) * dt; else if (c.ten < prime) c.ten = Math.min(prime, c.ten + .62 * dt); else if (c.ten > prime + .005) c.ten += .07 * dt; // held on a straight it only creeps
        if (c.ten > 1 + d.slack) { c.winding = false; c.ten = 0; c.slip = 1.15; c.boost = 0; const n = Math.min(2, c.cogs); c.cogs -= n; this.emit('slip', c, n); }
      }
    }
    // -------- speed
    let top = d.speed * (1 + c.cogs * .007) * sc; if (c.boost > 0) { c.boost -= dt; top *= 1 + c.boostV; } if (c.draft > .6) top *= 1.06;
    if (c.slip > 0) top *= .62; if (c.spin > 0) top *= .30; if (c.finish) top *= .72; if (c.winding) top *= .972; const push = c.gas || c.winding || c.boost > 0 || c.finish; if (!push || c.brake) top = 0;
    const up = c.boost > 0 ? 62 : 17 * (1.25 - c.v / (d.speed * 1.4)); c.v += clamp(top - c.v, -((c.brake || c.spin > 0 || c.slip > 0) ? 44 : push ? 15 : 11) * dt, up * dt); c.v = Math.max(0, c.v);
    // -------- turning
    let om; const vf = clamp(c.v / 16, 0, 1);
    if (c.spin > 0) om = 0; else if (c.winding) om = c.steerS * d.turn * SLIDE; else om = c.steerS * d.turn * (c.boost > 0 ? .9 : 1);
    if (c.air) om *= .35; om *= vf; c.om = om; c.h += om * dt;
    const L = c.loc, al = wrap(Math.atan2(L.ty, L.tx) - c.h);
    c.h += al * dt * (Math.abs(steer) < .12 ? 1.9 : .35) * vf; if (Math.abs(al) > 1.4) c.h += al - Math.sign(al) * 1.4; // never faces backwards
    // gentle self-centring, kind to thumbs
    const yT = c.winding ? c.lean * .50 : c.steerS * .10; c.yaw += (yT - c.yaw) * Math.min(1, dt * (c.winding ? 8 : 6));
    // -------- move
    c.side *= Math.exp(-dt * 5); const px = c.x, py = c.y;
    c.x += (Math.cos(c.h) * c.v - Math.sin(c.h) * c.side) * dt; c.y += (Math.sin(c.h) * c.v + Math.cos(c.h) * c.side) * dt;
    const s0 = L.s; T.locate(c.x, c.y, L.i, L); let ds = L.s - s0; if (ds > T.N / 2) ds -= T.N; if (ds < -T.N / 2) ds += T.N; c.prog += ds;
    const lim = L.w - .95;
    if (Math.abs(L.lat) > lim) {
      const sg = Math.sign(L.lat), over = Math.abs(L.lat) - lim; c.x += L.ty * sg * over; c.y -= L.tx * sg * over; L.lat = sg * lim;
      const rel = wrap(c.h - Math.atan2(L.ty, L.tx)) * sg; if (rel > 0) { const hit = Math.sin(Math.min(rel, 1.5)); if (c.wall <= 0 && hit > .12) { this.emit('wall', c, hit); c.wall = .25; } c.v *= 1 - Math.min(.55, hit * hit * 1.1) * (hit > .12 ? 1 : 0) - .25 * dt; c.h -= sg * rel * Math.min(1, dt * 16); }
      if (hitBig(rel) && c.winding && c.wall > .24) c.ten *= .6;
    }
    // -------- height
    const g = L.z, zf = c.z + c.vz * dt - .5 * G * dt * dt, old = c.z;
    if (g >= zf - .002 || (!c.air && old - g < .10 && c.vz < 2)) {
      if (c.air) { const hard = -c.vz; if (c.airT > .28) { this.emit('land', c, hard); if (c.flip && c.flipT > .42) this.fire(c, 1); } c.flip = 0; }
      c.z = g; c.slope += ((g - old) / Math.max(.05, c.v * dt) - c.slope) * Math.min(1, dt * 12); c.vz = clamp((g - old) / dt, -20, 15); if (c.air) c.vz = Math.min(c.vz, 0); c.air = false; c.airT = 0;
    } else { if (!c.air && old - g > 3) this.emit('jump', c); c.air = true; c.airT += dt; c.z = zf; c.vz -= G * dt; c.slope += (clamp(c.vz / 40, -.35, .25) - c.slope) * dt * 4; }
    if (c.flip) c.flipT += dt;
    // -------- laps
    const lap = Math.floor(c.prog / T.N); if (lap > c.lap) { c.lap = lap; c.laps.push(c.lapT); this.emit('lap', c, c.lapT); c.lapT = 0; if (lap >= this.opt.laps && !c.finish) { c.finish = this.time; this.emit('finish', c); } }
  }
  follow(c, look, off) {
    const T = this.t, s = c.loc.s + look, j = Math.floor(s) % T.N, m = T.w[j] - 1.5, p = T.at(s, clamp(T.line[j] + off, -m, m));
    return clamp(wrap(Math.atan2(p.y - c.y, p.x - c.x) - c.h) * 3.2, -1, 1);
  }
  think(c, dt) {
    const T = this.t, a = c.ai, lv = this.opt.level, me = this.cars[0], N = T.N; c.brake = false;
    if (this.time < 0) return; if (c.finish) return;
    // gentle elastic so races stay close but skill decides them
    const gap = me.prog - c.prog, base = [.885, .945, 1.0][lv], pull = clamp(gap / 260, -.055, .05) * [1.1, 1, .7][lv]; c.scale = base + pull + (a.mood - .5) * .012;
    a.next -= dt; if (a.next <= 0) { a.next = 1.2 + this.rng() * 2; a.off = (this.rng() - .5) * 3.4; a.target = [.46, .66, .80][lv] + this.rng() * [.2, .22, .19][lv]; if (this.rng() < [.05, .035, .012][lv]) a.target = 1.3; }
    let off = a.off;
    for (const o of this.cars) if (o !== c) { let ds = o.prog - c.prog; if (ds > 0 && ds < 9 && Math.abs(o.loc.lat - c.loc.lat) < 2.2 && c.v > o.v - 2) off += (o.loc.lat > c.loc.lat ? -1 : 1) * 3 * (1 - ds / 9) ; }
    // look for corners
    const j = Math.floor(c.loc.s + 6) % N; let kk = 0; for (let q = 0; q < 14; q++) kk += T.k[(j + q) % N]; kk /= 14; const need = kk * c.v;
    const look = 8 + c.v * .12; let st = this.follow(c, look, off * (Math.abs(kk) > .035 ? .3 : 1));
    if (!c.winding) { c.wind = false; if (Math.abs(need) > 1.02 && !c.air && c.slip <= 0 && Math.sign(st) === Math.sign(kk) && Math.abs(st) > .3 && a.hold <= 0) c.wind = true; }
    else { const p = this.follow(c, look, 0); st = clamp(p * .92, -1, 1); c.wind = !(c.ten > a.target || (a.target < 1 && Math.abs(need) < .45 && c.ten > .3) || p * c.wdir < -.35); if (!c.wind) a.hold = .25; }
    if (a.hold > 0) a.hold -= dt; c.steer = st;
  }
  contacts(dt) {
    const C = this.cars;
    for (const c of C) c.dr = false;
    for (let i = 0; i < C.length; i++) for (let j = 0; j < C.length; j++) { if (i === j) continue; const a = C[i], b = C[j]; const dx = b.x - a.x, dy = b.y - a.y, q = Math.hypot(dx, dy);
      if (q > 2.4 && q < 11 && Math.abs(a.z - b.z) < 2 && (dx * Math.cos(a.h) + dy * Math.sin(a.h)) / q > .955 && a.v > 18) a.dr = true;
      if (i < j && q < CAR_R * 2 && Math.abs(a.z - b.z) < 1.7) {
        const nx = dx / (q || 1), ny = dy / (q || 1), pen = CAR_R * 2 - q, ma = a.def.mass, mb = b.def.mass, s = ma + mb; a.x -= nx * pen * mb / s; a.y -= ny * pen * mb / s; b.x += nx * pen * ma / s; b.y += ny * pen * ma / s;
        const vax = Math.cos(a.h) * a.v, vay = Math.sin(a.h) * a.v, vbx = Math.cos(b.h) * b.v, vby = Math.sin(b.h) * b.v, vn = (vax - vbx) * nx + (vay - vby) * ny;
        const la = -Math.sin(a.h) * nx + Math.cos(a.h) * ny, lb = -Math.sin(b.h) * nx + Math.cos(b.h) * ny, imp = 3.4 + Math.max(0, vn) * .5; a.side -= la * imp * 2 * mb / s; b.side += lb * imp * 2 * ma / s;
        if (vn > 0) { const f = Math.cos(a.h) * nx + Math.sin(a.h) * ny; if (f > .5) { a.v -= vn * .5 * mb / s; b.v += vn * .5 * ma / s; } else if (f < -.5) { b.v -= vn * .5 * ma / s; a.v += vn * .5 * mb / s; } }
        if (!(a.bumpT > this.time)) { a.bumpT = this.time + .3; this.emit('bump', a, b); }
        if (a.boost > 0 && a.boostL >= 2 && !(b.boost > 0) && vn > 3) { if (this.hurt(b, .95, 2)) this.emit('ram', a, b); } else if (b.boost > 0 && b.boostL >= 2 && !(a.boost > 0) && vn > 3) { if (this.hurt(a, .95, 2)) this.emit('ram', b, a); }
      } }
    for (const c of C) c.draft = c.dr ? Math.min(1.4, c.draft + dt) : Math.max(0, c.draft - dt * 2);
  }
  pickups(dt) { for (const g of this.cogs) { if (g.off > 0) { g.off -= dt; continue; } for (const c of this.cars) if ((c.x - g.x) ** 2 + (c.y - g.y) ** 2 < 2.9 && Math.abs(c.z - g.z) < 1.8 && !c.finish) { g.off = 7; if (c.cogs < 10) c.cogs++; this.emit('cog', c, g); break; } } }
  pendulum() { const T = this.t.clock, a = this.pend(), Ln = T.L, ly = Math.sin(a) * Ln, z = T.z - Math.cos(a) * Ln;
    const ca = Math.cos(T.a), sa = Math.sin(T.a), bx = T.x - sa * ly, by = T.y + ca * ly;
    for (const c of this.cars) if (z - 2.1 < c.z + 1.5 && Math.hypot(c.x - bx, c.y - by) < 2.9 && Math.abs((c.x - T.x) * ca + (c.y - T.y) * sa) < 1.6) { const dir = Math.sign(Math.cos(this.clock * 2.15)); if (this.hurt(c, .8, 2)) { c.side += 9 * dir; this.emit('pend', c); } } }
}
const hitBig = r => r > .75;
export const level = t => t >= ZONES[2] ? 3 : t >= ZONES[1] ? 2 : t >= ZONES[0] ? 1 : 0;
function mulberry(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
