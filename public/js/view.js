// Everything you see: loading, materials, toys, particles, camera and post effects.
import * as THREE from 'three';
import { GLTFLoader } from '../lib/GLTFLoader.js';
import { RGBELoader } from '../lib/RGBELoader.js';
import { MeshoptDecoder } from '../lib/meshopt_decoder.module.js';
import { ZONES, wrap } from './sim.js';
const V3 = (x, y, z) => new THREE.Vector3(x, z, -y); // bench plane -> three
const clamp = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const A = 'assets/';
const TILED = { oak: .42, walnut: .30, birch: .55, cloth: .85, pages: .9, plaster: .95, mat: .62, curb: .30, road_tin: .30, road_slat: .55, road_blue: .7, road_felt: .97, road_book: .72 };
const PLAIN = { print: .42, gloss: .16, plain: .7, soft: 1, metal: .24, ivory: .18 };
export const Q = { dpr: 1, w: innerWidth, h: innerHeight }; // w,h: the stage, set by the layout code
let renderer, scene, cam, env, light, dyn, T, post, U = { t: { value: 0 }, L: { value: new THREE.Vector3(0, 1, 0) }, dip: { value: new Float32Array(39) } };
const proto = {}, cars = [], statics = []; let cogMesh, gears = [], pend, parts, dust, snow, steam, shadowTex, flames = [];

const bytes = b => { const s = atob(b), u = new Uint8Array(s.length); for (let i = 0; i < u.length; i++) u[i] = s.charCodeAt(i); return u.buffer; };
export async function load(canvas, track, progress) {
  T = track; renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false }); renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.info.autoReset = false;
  scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(60, 1, .25, 900);
  let done = 0; const jobs = []; const job = p => { jobs.push(p.then(r => { done++; progress(done / jobs.length); return r; })); return jobs[jobs.length - 1]; };
  const tl = new THREE.TextureLoader(), aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const tex = (n, srgb = true) => job(tl.loadAsync(A + n + '.webp')).then(t => { t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = aniso; return t; });
  const json = n => job(fetch(A + n).then(r => r.json())), gl = new GLTFLoader(); gl.setMeshoptDecoder(MeshoptDecoder);
  const maps = {}, nrm = {}, lms = {}, P = [];
  for (const n in TILED) { P.push(tex(n).then(t => maps[n] = t)); P.push(tex(n + '_n', false).then(t => nrm[n] = t)); }
  P.push(tex('print').then(t => { t.repeat.y = 2048 / 1624; maps.print = t; }), tex('sky').then(t => maps.sky = t)); for (const n of ['hare', 'beetle', 'whale', 'rooster']) P.push(tex('car_' + n).then(t => maps['litho_' + n] = t));
  for (const n of ['road', 'desk', 'props', 'room']) P.push(tex('lm_' + n).then(t => { t.channel = 1; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = 2; lms[n] = t; }));
  let world, toys, hdr; P.push(json('world.json').then(d => gl.parseAsync(bytes(d.b64), '')).then(g => world = g.scene), json('toys.json').then(d => gl.parseAsync(bytes(d.b64), '')).then(g => toys = g.scene), json('env.json').then(d => { const h = new RGBELoader().parse(bytes(d.b64)); hdr = new THREE.DataTexture(h.data, h.width, h.height, THREE.RGBAFormat, h.type); hdr.minFilter = hdr.magFilter = THREE.LinearFilter; hdr.flipY = true; hdr.needsUpdate = true; }), json('light.json').then(l => light = l), json('dyn.json').then(d => dyn = d), job(tl.loadAsync(A + 'shadow.png')).then(t => shadowTex = t));
  await Promise.all(P);
  hdr.mapping = THREE.EquirectangularReflectionMapping; const pm = new THREE.PMREMGenerator(renderer); env = pm.fromEquirectangular(hdr).texture; pm.dispose();
  buildWorld(world, maps, nrm, lms); buildToys(toys, maps); buildFx(); post = makePost(); resize(); renderer.compile(scene, cam);
}
// ---------------------------------------------------------------- materials
function staticMat(name, lm, scale, maps, nrm) {
  const m = new THREE.MeshStandardMaterial({ map: maps[name] || null, normalMap: nrm[name] || null, vertexColors: true, roughness: TILED[name] ?? PLAIN[name] ?? .6, metalness: name === 'metal' ? 1 : 0, lightMap: lm, lightMapIntensity: scale * Math.PI, envMap: env, envMapIntensity: 1 });
  if (name === 'road_tin' || name === 'curb') m.normalScale.set(.6, .6);
  m.onBeforeCompile = s => {
    s.uniforms.uL = U.L; s.uniforms.uDip = U.dip; s.uniforms.uK = { value: new THREE.Vector2(T.keys.x0, T.keys.w) };
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uL;').replace('#include <lights_fragment_maps>', `
      vec3 lmI = texture2D( lightMap, vLightMapUv ).rgb * lightMapIntensity;
      #ifdef USE_NORMALMAP
        lmI *= clamp(1.0 + 1.1*(dot(normal, uL) - dot(nonPerturbedNormal, uL)), .35, 1.7);
      #endif
      irradiance += lmI; float occ = dot(lmI, vec3(.0676));
      radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness ) * mix(min(occ, 1.6), .55 + .45*min(occ,1.4), metalnessFactor);`);
    if (name === 'ivory') s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uDip[39]; uniform vec2 uK;').replace('#include <project_vertex>', `#include <project_vertex>
      { int k = int(clamp(floor(((modelMatrix*vec4(transformed,1.)).x - uK.x)/uK.y), 0., 38.)); mvPosition.xyz -= (viewMatrix*vec4(0.,uDip[k]*.34,0.,0.)).xyz; gl_Position = projectionMatrix*mvPosition; }`);
  };
  m.customProgramCacheKey = () => 'st' + (name === 'ivory'); return m;
}
function buildWorld(g, maps, nrm, lms) {
  const cache = {}; g.updateMatrixWorld(true); const list = []; g.traverse(o => o.isMesh && list.push(o));
  for (const o of list) {
    const mn = o.material.name.replace(/\.\d+$/, ''); let p = o, grp = ''; while (p) { if (/^W_/.test(p.name)) { grp = p.name.replace(/^W_([a-z]+).*/, '$1'); break; } p = p.parent; }
    if (mn === 'glass') { o.material = new THREE.MeshStandardMaterial({ color: '#fff3dd', roughness: .04, metalness: 0, transparent: true, opacity: .13, envMap: env, envMapIntensity: 1.3, depthWrite: false, side: THREE.DoubleSide }); o.renderOrder = 5; }
    else if (mn === 'glow') { o.material = new THREE.MeshBasicMaterial({ vertexColors: true }); o.material.color.setScalar(13); }
    else if (mn === 'sky') { o.material = new THREE.MeshBasicMaterial({ map: maps.sky }); o.material.color.setScalar(2.6); }
    else { const k = grp === 'decal' ? 'desk' : grp, key = mn + k; o.material = cache[key] ||= staticMat(mn, lms[k], light[k], maps, nrm); }
    o.matrixAutoUpdate = false; o.frustumCulled = false; scene.add(o); o.matrix.copy(o.matrixWorld); statics.push(o);
  }
}
const eUp = () => light.envUp[0] * .3 + light.envUp[1] * .6 + light.envUp[2] * .1;
function toyMat(src, maps, u) {
  const n = src.name.replace(/\.\d+$/, ''), litho = n.startsWith('litho'), P = { map: litho ? maps[n] : null, vertexColors: true, roughness: litho ? .36 : PLAIN[n] ?? .5, metalness: n === 'metal' ? 1 : 0, envMap: env };
  const m = litho ? new THREE.MeshPhysicalMaterial({ ...P, clearcoat: 1, clearcoatRoughness: .07 }) : new THREE.MeshStandardMaterial(P); if (litho) m.side = THREE.DoubleSide;
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uLd, uLc, uFill; uniform float uRim;').replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
      { vec3 rW = inverseTransformDirection( reflect( -geometryViewDir, geometryNormal ), viewMatrix ); float dn = mix( mix(.10,.42,metalnessFactor), 1.0, smoothstep(-.30, .22, rW.y) ); radiance *= dn;
        #ifdef USE_CLEARCOAT
          clearcoatRadiance *= dn;
        #endif
      }
      float nY = inverseTransformDirection( geometryNormal, viewMatrix ).y; iblIrradiance = (iblIrradiance*.55 + uFill) * mix(.50, 1.0, smoothstep(-.8, .3, nY));
      { IncidentLight dl; dl.color = uLc; dl.direction = uLd; dl.visible = true; RE_Direct( dl, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight ); }
      totalEmissiveRadiance += uRim * pow(1.0 - saturate(dot(geometryNormal, geometryViewDir)), 3.0) * vec3(1.0,.55,.2);`); };
  m.customProgramCacheKey = () => 'toy' + litho; m.userData.u = u; return m;
}
function buildToys(g, maps) {
  g.updateMatrixWorld(true);
  for (const n of ['hare', 'beetle', 'whale', 'rooster']) proto[n] = { node: g.getObjectByName(n), maps };
  const u0 = lightU(); for (let i = 0; i < dyn.gears.length; i++) { const o = g.getObjectByName('gear' + i); o.traverse(m => m.isMesh && (m.material = toyMat(m.material, maps, u0))); const G = new THREE.Group(); G.position.copy(V3(T.clock.x, T.clock.y, 0)); G.rotation.y = T.clock.a; const [x, y, z] = dyn.gears[i]; o.position.set(x, z, -y); G.add(o); scene.add(G); gears.push(o); }
  pend = g.getObjectByName('pend'); pend.traverse(m => m.isMesh && (m.material = toyMat(m.material, maps, u0))); const PG = new THREE.Group(); PG.position.copy(V3(T.clock.x, T.clock.y, T.clock.z)); PG.rotation.y = T.clock.a; pend.position.set(0, 0, 0); PG.add(pend); scene.add(PG); setLight(u0, T.clock.i, V3(T.clock.x, T.clock.y, 8), 1.2);
  const c = g.getObjectByName('cog'), geo = (c.isMesh ? c : c.children[0]); geo.updateMatrixWorld(true); const u1 = lightU(); u1.uFill.value.setRGB(5, 3.4, 1.5); u1.uLc.value.setRGB(9, 7, 4); u1.uRim.value = 1.2; const gg = geo.geometry.clone(); const mt = toyMat(geo.material, maps, u1); mt.envMapIntensity = 1.6;
  cogMesh = new THREE.InstancedMesh(gg, mt, 60); cogMesh.userData.base = new THREE.Matrix4().compose(new THREE.Vector3(), new THREE.Quaternion(), geo.getWorldScale(new THREE.Vector3())); cogMesh.userData.base = geo.matrixWorld.clone().setPosition(0, 0, 0); const wp = new THREE.Vector3().setFromMatrixPosition(geo.matrixWorld).sub(c.getWorldPosition(new THREE.Vector3())); cogMesh.userData.base.setPosition(wp); cogMesh.frustumCulled = false; scene.add(cogMesh);
}
const lightU = () => ({ uLd: { value: new THREE.Vector3(0, 1, 0) }, uLc: { value: new THREE.Color(1, 1, 1) }, uFill: { value: new THREE.Color(0, 0, 0) }, uRim: { value: 0 }, wd: new THREE.Vector3(0, 1, 0) });
const LAMP = V3(-84, 34, 54), LANT = V3(82, 12, 9), KEYL = V3(120, -130, 110), tmp = new THREE.Vector3(), tmp2 = new THREE.Vector3();
function setLight(u, i, pos, k = 1) { // sample the baked light under the toy so it sits in the scene
  const L = light.light[i], lum = L[0] * .3 + L[1] * .6 + L[2] * .1, a = Math.max(.35, lum);
  // blend the direction of whichever lamp dominates here
  const w1 = 9e3 / pos.distanceToSquared(LAMP), w2 = 700 / pos.distanceToSquared(LANT), w3 = .55; u.wd.set(0, .25, 0).addScaledVector(tmp.copy(LAMP).sub(pos).normalize(), w1).addScaledVector(tmp.copy(LANT).sub(pos).normalize(), w2).addScaledVector(tmp.copy(KEYL).sub(pos).normalize(), w3).normalize();
  const c = u.uLc.value; c.setRGB(L[0], L[1], L[2]).multiplyScalar(2.3 * k); u.uFill.value.setRGB(L[0] * .55 + .3, L[1] * .55 + .36, L[2] * .55 + .55).multiplyScalar(1.15); u.env = clamp(lum / eUp() * .75, .30, 1.5);
}
export function addToy(id, ghost = false) {
  const src = proto[id].node.clone(true), root = new THREE.Group(), body = new THREE.Group(), u = lightU(), c = { id, root, body, u, w: [], mats: [], spin: 0, ka: 0, open: 0, squash: 0, roll: 0, seed: cars.length * 1.7, ghost }; root.rotation.order = body.rotation.order = 'YZX'; src.position.set(0, 0, 0); src.rotation.set(0, 0, 0);
  const mc = {}, gm = ghost && new THREE.MeshBasicMaterial({ color: new THREE.Color(.5, 1.0, 1.5), transparent: true, opacity: .16, depthWrite: false, blending: THREE.AdditiveBlending });
  for (const o of [...src.children]) { const p = o.name.split('_')[1]; o.traverse(m => { if (m.isMesh) { m.material = ghost ? gm : (mc[m.material.name] ||= toyMat(m.material, proto[id].maps, u)); m.frustumCulled = false; } }); o.userData.q = o.quaternion.clone(); (p[0] === 'w' && p[1] >= 'A' && p[1] <= 'Z' ? root : body).add(o); if (/^w[FR][LR]$/.test(p)) c.w.push(o); if (p !== 'body') c[p] = o; }
  c.mats = Object.values(mc); root.add(body); scene.add(root);
  if (!ghost) { const g = new THREE.PlaneGeometry(6, 4.4); g.rotateX(-Math.PI / 2); const k = ['hare', 'beetle', 'whale', 'rooster'].indexOf(id), uv = g.attributes.uv; for (let i = 0; i < 4; i++) uv.setY(i, 1 - (k + 1 - uv.getY(i)) / 4); const sm = () => new THREE.MeshBasicMaterial({ color: 0x05040a, alphaMap: shadowTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }); c.sh = new THREE.Mesh(g, sm()); c.sh2 = new THREE.Mesh(g, sm()); c.sh.rotation.order = c.sh2.rotation.order = 'YZX'; c.sh.renderOrder = 1; c.sh2.renderOrder = 1; scene.add(c.sh, c.sh2); }
  cars.push(c); return c;
}
export function clearToys() { for (const c of cars) { scene.remove(c.root); if (c.sh) scene.remove(c.sh, c.sh2); c.mats.forEach(m => m.dispose()); } cars.length = 0; }
const qz = new THREE.Quaternion(), qx = new THREE.Quaternion(), qy = new THREE.Quaternion(), X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
function pose(o, rz, rx = 0, ry = 0) { if (!o) return; o.quaternion.copy(qy.setFromAxisAngle(Y, ry)).multiply(qz.setFromAxisAngle(Z, rz)).multiply(qx.setFromAxisAngle(X, rx)).multiply(o.userData.q); }
/** s: sim car (or a stand-in with the same fields) */
export function updateToy(c, s, dt, t) {
  const r = c.root, spd = s.v / 30; r.position.copy(V3(s.x, s.y, s.z)); c.spin = s.spin > 0 ? c.spin + dt * 13 : damp(c.spin, Math.round(c.spin / 6.283) * 6.283, 9, dt);
  r.rotation.set(0, s.h + s.yaw + c.spin, Math.atan(s.slope || 0)); 
  if (s.flip) { const k = clamp(s.flipT / .62, 0, 1); c.body.rotation.x = k * Math.PI * 2; c.body.position.y = Math.sin(k * Math.PI) * .7; } else {
    c.roll = damp(c.roll, clamp(-(s.om || 0) * spd * .10, -.2, .2) + (s.winding ? -(s.lean || 0) * .07 : 0), 9, dt); const j = s.winding ? s.ten * .035 : 0;
    c.body.rotation.x = c.roll + Math.sin(t * 47 + c.seed) * (.006 * spd + j * .5); c.body.position.y = Math.abs(Math.sin(t * 17 + c.seed)) * .035 * spd + (Math.random() - .5) * j; c.body.rotation.z = (s.boost > 0 ? .07 : 0) + (s.slip > 0 ? Math.sin(t * 40) * .06 : 0) - (s.brake ? .05 : 0); }
  c.wasAir ??= false; if (c.wasAir && !s.air) c.squash = 1; c.wasAir = s.air; c.squash = damp(c.squash, 0, 9, dt); c.body.scale.set(1 + c.squash * .08, 1 - c.squash * .16, 1 + c.squash * .08);
  for (const w of c.w) { const front = w.name.includes('_wF'); w.userData.r = (w.userData.r || 0) - s.v * dt / (front ? .34 : .38); w.quaternion.copy(qy.setFromAxisAngle(Y, front ? (s.steerS || 0) * .42 - s.yaw * .5 : 0)).multiply(qz.setFromAxisAngle(Z, w.userData.r)).multiply(w.userData.q); }
  // the key: winds with tension, whirls on release
  c.ka += dt * (s.winding ? -(3 + s.ten * 16) : s.boost > 0 ? 24 : s.slip > 0 ? 40 : 1.4 + spd * 2.2); c.key.quaternion.copy(c.key.userData.q).multiply(qx.setFromAxisAngle(X, c.ka));
  const op = s.boost > 0 ? 1 : s.show || 0; c.open = damp(c.open, op, op > c.open ? 12 : 5, dt); const o = c.open, wv = Math.sin(t * 21 + c.seed) * spd;
  if (c.id === 'hare') { pose(c.flapL, .30 * spd + .42 * o + wv * .03, 0, .05 * wv); pose(c.flapR, .30 * spd + .42 * o - wv * .03, 0, -.05 * wv); }
  if (c.id === 'beetle') { pose(c.flapL, -.72 * o, -.25 * o, -.42 * o); pose(c.flapR, -.72 * o, .25 * o, .42 * o); const f = Math.sin(t * 95) * .5 * o; pose(c.wingL, -.30 * o, f, -1.0 * o); pose(c.wingR, -.30 * o, -f, 1.0 * o); c.wingL.visible = c.wingR.visible = o > .04; }
  if (c.id === 'whale') { pose(c.tail, Math.sin(t * (5 + spd * 5)) * (.10 + .24 * o)); pose(c.flapL, 0, Math.sin(t * 9) * .12 * spd - .5 * o); pose(c.flapR, 0, -Math.sin(t * 9) * .12 * spd + .5 * o); }
  if (c.id === 'rooster') { pose(c.flapL, .05 * wv + .14 * spd - .2 * o, .55 * o + .03 * wv); pose(c.flapR, .05 * wv + .14 * spd - .2 * o, -.55 * o - .03 * wv); }
  if (c.ghost) return;
  const i = s.loc ? s.loc.i : 0; if (s.lightAt) { setLight(c.u, i, r.position); } else setLight(c.u, i, r.position); for (const m of c.mats) m.envMapIntensity = damp(m.envMapIntensity, c.u.env, 8, dt); c.u.uLd.value.copy(c.u.wd).transformDirection(cam.matrixWorldInverse); c.u.uRim.value = damp(c.u.uRim.value, s.winding ? Math.max(0, s.ten - ZONES[1]) * 5 : s.boost > 0 ? 1.4 : 0, 10, dt);
  r.visible = !(s.safe > 0 && s.spin <= 0 && Math.sin(t * 34) < -.55); c.sh.visible = c.sh2.visible = r.visible;
  const gz = s.loc && s.loc.z !== undefined ? s.loc.z : s.z, hgt = Math.max(0, s.z - gz), fade = clamp(1 - hgt / 7, 0, 1); c.sh.position.copy(V3(s.x, s.y, gz + .035)); c.sh.rotation.copy(r.rotation); if (hgt > .1) c.sh.rotation.z = 0; c.sh.material.opacity = .95 * fade; c.sh.scale.setScalar(1 + hgt * .08);
  const d = c.u.wd, hl = Math.hypot(d.x, d.z) || 1, k = Math.min(1.1, hl / Math.max(.3, d.y)) * .75; c.sh2.position.set(r.position.x - d.x / hl * (k + hgt * .7), gz + .03, r.position.z - d.z / hl * (k + hgt * .7)); c.sh2.rotation.copy(c.sh.rotation); c.sh2.scale.setScalar(1.10); c.sh2.material.opacity = .42 * clamp(1 - hgt / 12, 0, 1);
}
export function updateWorld(race, dt, t, camPos) {
  U.t.value = t; const clock = race ? race.clock : t; gears.forEach((g, i) => { const [, , , r, , s] = dyn.gears[i]; const tick = Math.floor(clock * 4) + Math.min(1, (clock * 4 % 1) * 5); g.rotation.x = s * tick * .55 / r; }); pend.rotation.x = -(Math.sin(clock * 2.15) * .62);
  const d = U.dip.value, hit = []; for (let i = 0; i < 39; i++) d[i] = Math.max(0, d[i] - dt * 4.5);
  if (race) for (const c of race.cars) { if (c.loc.surf === 'keys' && !c.air) { const k = Math.floor((c.x - T.keys.x0) / T.keys.w); if (k >= 0 && k < 39) { if (d[k] < .35 && c.lastKey !== k) hit.push([k, c]); c.lastKey = k; d[k] = 1; } } else c.lastKey = -1; }
  if (race && race.cogs) { const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(); cogMesh.count = race.cogs.length; race.cogs.forEach((g, i) => { const s = g.off > 0 ? (g.off < .35 ? 1 - g.off / .35 : 0) : 1; e.set(0, t * 2.4 + i, Math.sin(t * 2 + i) * .15); m.compose(V3(g.x, g.y, g.z + 1.0 + Math.sin(t * 3 + i) * .12), q.setFromEuler(e), tmp.setScalar(Math.max(.0001, s * 1.02))); cogMesh.setMatrixAt(i, m.multiply(cogMesh.userData.base)); }); cogMesh.instanceMatrix.needsUpdate = true; cogMesh.visible = true; } else cogMesh.visible = false;
  tickParts(dt); snow.material.uniforms.t.value = dust.material.uniforms.t.value = t; dust.material.uniforms.c.value.copy(camPos || cam.position);
  if (Math.random() < dt * 5) puff(V3(86 + (Math.random() - .5) * 4, -30 + (Math.random() - .5) * 4, 7.2), { v: [(Math.random() - .5) * .4, 1.6, (Math.random() - .5) * .4], life: 3.2, s0: 1.2, s1: 4.4, col: [.5, .45, .42], a: .07, add: 0 });
  return hit;
}
// ---------------------------------------------------------------- particles
const NP = 420, pool = []; let pi = 0;
function startLine() { // painted checks under the gantry
  const c = document.createElement('canvas'); c.width = 512; c.height = 128; const g = c.getContext('2d'); for (let y = 0; y < 4; y++) for (let x = 0; x < 16; x++) { g.fillStyle = (x + y) % 2 ? '#1b1b2b' : '#f7e6c2'; g.fillRect(x * 32, y * 32, 32, 32); }
  g.globalAlpha = .10; g.fillStyle = '#6b5a40'; for (let i = 0; i < 260; i++) g.fillRect(Math.random() * 512, Math.random() * 128, 1 + Math.random() * 12, 1.5);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const i = 5, L = light.light[i], geo = new THREE.PlaneGeometry(2 * T.w[i] - .1, 2.9); geo.rotateX(-Math.PI / 2); const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: t, color: new THREE.Color(L[0] * .92, L[1] * .92, L[2] * .92), polygonOffset: true, polygonOffsetFactor: -2 })); m.position.copy(V3(T.x[i], T.y[i], T.z[i] + .185)); m.rotation.y = T.h[i] + Math.PI / 2; scene.add(m);
}
function buildFx() {
  startLine();
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = NP; const a = new THREE.InstancedBufferAttribute(new Float32Array(NP * 4), 4), b = new THREE.InstancedBufferAttribute(new Float32Array(NP * 4), 4), c = new THREE.InstancedBufferAttribute(new Float32Array(NP * 4), 4); for (const q of [a, b, c]) q.setUsage(THREE.DynamicDrawUsage); g.setAttribute('p', a); g.setAttribute('c', b); g.setAttribute('d', c);
  parts = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: `attribute vec4 p,c,d; varying vec2 u; varying vec4 vc; varying float k; void main(){ u=position.xy; vc=c; k=d.w; vec4 m=viewMatrix*vec4(p.xyz,1.); vec3 dv=(viewMatrix*vec4(d.xyz,0.)).xyz; float l=length(dv.xy); vec2 ax=l>.001?dv.xy/l:vec2(1.,0.); vec2 q=ax*position.x*(p.w+l)+vec2(-ax.y,ax.x)*position.y*p.w; m.xy+=q; gl_Position=projectionMatrix*m; }`,
    fragmentShader: `varying vec2 u; varying vec4 vc; varying float k; void main(){ float r=length(u), a; if(k>1.5){ float an=atan(u.y,u.x); float s=.42+.5*pow(abs(cos(an*2.5)),3.); a=smoothstep(s,s-.12,r);} else a = k>.5 ? smoothstep(1.,.55,r) : exp(-r*r*3.2)*smoothstep(1.,.6,r); a*=vc.a; gl_FragColor=vec4(vc.rgb*a, k>.5?a:a*step(0.,-1.+2.*step(vc.r,1.2))); }` })); parts.frustumCulled = false; parts.renderOrder = 10; scene.add(parts); for (let i = 0; i < NP; i++) pool.push({ life: 0 });
  const pts = (n, f, size, col, vs) => { const g = new THREE.BufferGeometry(), a = new Float32Array(n * 3); for (let i = 0; i < n; i++) f(a, i * 3); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); const m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, c: { value: new THREE.Vector3() }, s: { value: size }, col: { value: new THREE.Color(...col) } }, vertexShader: 'uniform float t,s; uniform vec3 c; varying float a;' + vs, fragmentShader: 'uniform vec3 col; varying float a; void main(){ float r=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(col*a*smoothstep(1.,.2,r),1.); }' })); m.frustumCulled = false; scene.add(m); return m; };
  dust = pts(260, (a, i) => { a[i] = Math.random() * 60; a[i + 1] = Math.random() * 26; a[i + 2] = Math.random() * 60; }, 34, [1.0, .72, .42], `void main(){ vec3 q=position+vec3(sin(t*.3+position.y),t*.25+sin(t*.5+position.x)*.6,cos(t*.27+position.x)); q=mod(q-c+vec3(30.,13.,30.),vec3(60.,26.,60.))+c-vec3(30.,13.,30.); vec4 m=viewMatrix*vec4(q,1.); a=.75*smoothstep(2.,6.,-m.z)*smoothstep(30.,14.,-m.z)*(.5+.5*sin(t+position.x*9.))*smoothstep(130.,40.,distance(q.xz,vec2(-50.,-15.))); gl_PointSize=s/-m.z; gl_Position=projectionMatrix*m; }`);
  snow = pts(420, (a, i) => { a[i] = -10 + Math.random() * 122; a[i + 1] = Math.random() * 120; a[i + 2] = -117 - Math.random() * 22; }, 700, [2.2, 2.5, 3.2], `void main(){ vec3 q=position; q.y=mod(q.y-t*(5.+mod(position.x,3.)*2.),120.); q.x+=sin(t*.7+position.y)*2.; vec4 m=viewMatrix*vec4(q,1.); a=.9; gl_PointSize=clamp(s/-m.z,1.5,9.); gl_Position=projectionMatrix*m; }`);
}
export function puff(pos, o) { const p = pool[pi = (pi + 1) % NP]; Object.assign(p, { x: pos.x, y: pos.y, z: pos.z, vx: 0, vy: 0, vz: 0, g: 0, drag: 1, life: 1, s0: .2, s1: .2, col: [1, 1, 1], a: 1, k: 0, st: 0, floor: -99 }, o); if (o.v) [p.vx, p.vy, p.vz] = o.v; p.max = p.life; return p; }
function tickParts(dt) { const [a, b, d] = ['p', 'c', 'd'].map(n => parts.geometry.attributes[n]); for (let i = 0; i < NP; i++) { const p = pool[i], j = i * 4; if (p.life > 0) { p.life -= dt; p.vy -= p.g * dt; const f = Math.exp(-p.drag * dt); p.vx *= f; p.vy *= f; p.vz *= f; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.y < p.floor) { p.y = p.floor; p.vy = Math.abs(p.vy) * .45; } const k = clamp(1 - p.life / p.max, 0, 1); a.array[j] = p.x; a.array[j + 1] = p.y; a.array[j + 2] = p.z; a.array[j + 3] = lerp(p.s0, p.s1, k); b.array[j] = p.col[0]; b.array[j + 1] = p.col[1]; b.array[j + 2] = p.col[2]; b.array[j + 3] = p.a * (1 - k * k); d.array[j] = p.vx * p.st; d.array[j + 1] = p.vy * p.st; d.array[j + 2] = p.vz * p.st; d.array[j + 3] = p.k; } else a.array[j + 3] = 0; } a.needsUpdate = b.needsUpdate = d.needsUpdate = true; }
const rnd = a => (Math.random() - .5) * 2 * a;
export function sparks(s, n, col, sp = 5) { for (const sd of [-1, 1]) { const h = s.h + s.yaw, bx = s.x - Math.cos(h) * .95 - Math.sin(h) * .72 * sd, by = s.y - Math.sin(h) * .95 + Math.cos(h) * .72 * sd; for (let i = 0; i < n; i++) puff(V3(bx, by, s.z + .12), { v: [Math.cos(s.h) * s.v * .45 - Math.cos(h) * sp + rnd(2.5), 2 + Math.random() * 5, -(Math.sin(s.h) * s.v * .45 - Math.sin(h) * sp) + rnd(2.5)], g: 22, life: .22 + Math.random() * .3, s0: .055, s1: .01, col, a: 1, st: .035, floor: s.z }); } }
export function burst(s, L) { const c = [[9, 6, 2], [12, 6, 1.6], [16, 5, 1.2]][L - 1] || [9, 6, 2]; for (let i = 0; i < 10 + L * 8; i++) puff(V3(s.x - Math.cos(s.h) * 1.3, s.y - Math.sin(s.h) * 1.3, s.z + .8), { v: [Math.cos(s.h) * s.v * .6 + rnd(7), rnd(4) + 3, -Math.sin(s.h) * s.v * .6 + rnd(7)], g: 12, life: .3 + Math.random() * .4, s0: .09, s1: .01, col: c, st: .05 }); for (let i = 0; i < 6; i++) puff(V3(s.x - Math.cos(s.h) * 1.4, s.y - Math.sin(s.h) * 1.4, s.z + .5), { v: [Math.cos(s.h) * s.v * .4 + rnd(3), 1 + Math.random() * 2, -Math.sin(s.h) * s.v * .4 + rnd(3)], life: .6, s0: .4, s1: 1.7, col: [1.1, .95, .8], a: .16, k: 1 }); }
export function trail(s, col) { const h = s.h; for (const sd of [-.55, .55]) puff(V3(s.x - Math.cos(h) * 1.35 - Math.sin(h) * sd, s.y - Math.sin(h) * 1.35 + Math.cos(h) * sd, s.z + .42), { v: [Math.cos(h) * s.v * .35, .2, -Math.sin(h) * s.v * .35], life: .26, s0: .20, s1: .02, col, a: .9, st: .05 }); }
export function dustPuff(s, col = [.9, .8, .65], n = 1, a = .10) { for (let i = 0; i < n; i++) puff(V3(s.x - Math.cos(s.h) + rnd(.6), s.y - Math.sin(s.h) + rnd(.6), s.z + .15), { v: [Math.cos(s.h) * s.v * .3 + rnd(1.5), .8 + Math.random(), -Math.sin(s.h) * s.v * .3 + rnd(1.5)], life: .5, s0: .25, s1: 1.2, col, a, k: 1 }); }
export function stars(x, y, z, n = 8, col = [6, 4, 1.2]) { for (let i = 0; i < n; i++) puff(V3(x, y, z + .8), { v: [rnd(6), 2 + Math.random() * 5, rnd(6)], g: 9, life: .55 + Math.random() * .3, s0: .26, s1: .05, col, k: 2 }); }
export function screws(s) { for (let i = 0; i < 16; i++) puff(V3(s.x, s.y, s.z + 1), { v: [Math.cos(s.h) * s.v * .5 + rnd(7), 4 + Math.random() * 8, -Math.sin(s.h) * s.v * .5 + rnd(7)], g: 30, life: 1.1, s0: .10, s1: .08, col: i % 2 ? [1.6, 1.15, .4] : [1.1, 1.15, 1.2], k: 1, drag: .4, st: .008, floor: s.z + .06 }); }
export function confetti(x, y, z) { const P = [[1.1, .16, .1], [.05, .5, .5], [1.1, .7, .1], [1.1, 1, .8]]; for (let i = 0; i < 90; i++) puff(V3(x + rnd(7), y + rnd(7), z + 9 + Math.random() * 6), { v: [rnd(4), 3 + Math.random() * 4, rnd(4)], g: 7, drag: 1.3, life: 2.6 + Math.random(), s0: .16, s1: .14, col: P[i % 4], k: 1, st: .02 }); }
export function spout(s) { for (let i = 0; i < 12; i++) puff(V3(s.x + Math.cos(s.h) * .1, s.y + Math.sin(s.h) * .1, s.z + 2.0), { v: [Math.cos(s.h) * s.v * .8 + rnd(1.6), 5 + Math.random() * 5, -Math.sin(s.h) * s.v * .8 + rnd(1.6)], g: 16, life: .6, s0: .12, s1: .3, col: [.8, 1.0, 1.1], a: .5, k: 1 }); }
// ---------------------------------------------------------------- camera
export const C = { mode: 'orbit', pos: V3(0, -40, 20), look: new THREE.Vector3(), h: 0, fov: 60, shake: 0, t: 0, back: 0 };
export function camera(dt, t, s, race) {
  const asp = cam.aspect, port = asp < 1, wide = asp > 1.85; let fov = 56, p = tmp, l = tmp2; C.t += dt;
  if (C.mode === 'orbit') { // slow drift over the bench for the title
    const a = t * .045; p.copy(V3(-10 + Math.cos(a - 1.6) * 88, -14 + Math.sin(a - 1.6) * 62, 30 + Math.sin(t * .11) * 7)); l.copy(V3(-4 + Math.cos(a) * 10, 6, port ? 2 : 6)); C.pos.copy(p); C.look.copy(l); fov = port ? 74 : 52; }
  else if (C.mode === 'pedestal') { const q = V3(s.x, s.y, s.z), a = 2.45 + Math.sin(t * .25) * .10, d = port ? 7.2 : 6.6; p.set(q.x + Math.cos(a) * d, q.y + 2.5, q.z + Math.sin(a) * d); l.copy(q); l.y += port ? .95 : .55; { const of = clamp((asp - 1) * 2.3, 0, 1.75); const rx = Math.sin(a), rz = -Math.cos(a); l.x -= rx * of; l.z -= rz * of; } if (C.t < .05) { C.pos.copy(p); C.look.copy(l); } C.pos.lerp(p, 1 - Math.exp(-dt * 5)); C.look.lerp(l, 1 - Math.exp(-dt * 5)); fov = port ? 52 : wide ? 36 : 40; }
  else if (C.mode === 'chase') {
    const intro = race.time < -.0 ? clamp(-race.time / 4.2, 0, 1) : 0, sp = s.v / 30; C.h += wrap(s.h - C.h) * (1 - Math.exp(-dt * (s.winding ? 5.2 : 7.5))); let h = C.h, d = (port ? 6.4 : 5.7) + sp * .7 + (s.boost > 0 ? .9 : 0), up = port ? 3.5 : 2.75;
    C.back = damp(C.back, d, 5, dt); d = C.back; if (intro > 0) { const e = intro * intro * (3 - 2 * intro); h += e * 2.7; d += e * 2.5; up = lerp(up, 1.5, Math.sin(e * Math.PI * .5)); }
    C.zs = C.zs === undefined || Math.abs(C.zs - s.z) > 20 ? s.z : damp(C.zs, s.z, s.air ? 8 : 12, dt); C.zs = clamp(C.zs, s.z - 1.2, s.z + .7); p.copy(V3(s.x - Math.cos(h) * d, s.y - Math.sin(h) * d, C.zs + up)); l.copy(V3(s.x + Math.cos(h) * 4.6 * (1 - intro), s.y + Math.sin(h) * 4.6 * (1 - intro), C.zs + (port ? .9 : 1.15))); C.pos.copy(p); C.look.copy(l);
    fov = (wide ? 52 : 60) + sp * 5 + (s.boost > 0 ? 10 : 0); if (port) fov = 80 + sp * 3 + (s.boost > 0 ? 7 : 0); }
  else if (C.mode === 'finish') { const h = s.h + 2.6 + C.t * .22; p.copy(V3(s.x + Math.cos(h) * 6.5, s.y + Math.sin(h) * 6.5, s.z + 2.2)); l.copy(V3(s.x, s.y, s.z + (port ? -.9 : .8))); if (wide) { const k = 2.6; l.x += Math.sin(h) * k; l.z += Math.cos(h) * k; } C.pos.lerp(p, 1 - Math.exp(-dt * 6)); C.look.lerp(l, 1 - Math.exp(-dt * 9)); fov = port ? 66 : 50; }
  C.fov = damp(C.fov, fov, 5, dt); C.shake = damp(C.shake, 0, 7, dt); cam.position.copy(C.pos); cam.position.x += rnd(C.shake); cam.position.y += rnd(C.shake); cam.lookAt(C.look); if (C.mode === 'chase' && s) cam.rotateZ(clamp(s.om || 0, -2, 2) * -.012); cam.fov = C.fov; cam.near = C.mode === 'orbit' ? 3 : .25; // a deeper near plane keeps thin papers and road apart from far away
  cam.updateProjectionMatrix(); cam.updateMatrixWorld(); U.L.value.set(-.45, .75, .25).normalize().transformDirection(cam.matrixWorldInverse);
}
export function snapCam(s) { C.h = s.h; C.back = 6; C.zs = s.z; C.t = 0; }
export const project = (x, y, z) => { const v = V3(x, y, z).project(cam); return [v.x * .5 + .5, -v.y * .5 + .5, v.z]; };
// ---------------------------------------------------------------- post: bloom, miniature depth of field, AgX grade
function makePost() {
  const H = THREE.HalfFloatType, rt = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { type: H, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o }); const main = rt({ depthBuffer: true, samples: 4 }); main.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
  const a = rt(), b = rt(), c = rt(), d = rt(), e = rt(), f = rt(), fs = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), sc = new THREE.Scene(); quad.frustumCulled = false; sc.add(quad);
  const vs = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }', mk = (fsrc, u) => new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: 'varying vec2 v;\n' + fsrc, uniforms: u, depthTest: false, depthWrite: false });
  const down = mk(`uniform sampler2D t; uniform vec2 px; uniform float th; void main(){ vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec2 o=vec2(i<2?-1.:1., (i==0||i==2)?-1.:1.); c+=min(texture2D(t,v+o*px).rgb,vec3(40.)); } c*=.25; if(th>0.){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(th,th*2.2,l);} gl_FragColor=vec4(c,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, th: { value: 0 } });
  const blur = mk(`uniform sampler2D t; uniform vec2 px; void main(){ vec3 c=texture2D(t,v).rgb*.227; c+=(texture2D(t,v+px*1.385).rgb+texture2D(t,v-px*1.385).rgb)*.316; c+=(texture2D(t,v+px*3.23).rgb+texture2D(t,v-px*3.23).rgb)*.0703; gl_FragColor=vec4(c,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() } });
  const comp = mk(`uniform sampler2D t,soft,b1,b2,dep; uniform float near,far,foc,time,boost,fade,asp; uniform vec2 px;
    #include <common>
    #include <tonemapping_pars_fragment>
    void main(){ vec2 q=v-.5; vec3 s; float r2=dot(q,q); 
      if(boost>.01){ s=vec3(0.); for(int i=0;i<5;i++){ vec2 o=v-q*float(i)*.017*boost*smoothstep(.02,.35,r2); s+=texture2D(t,o).rgb; } s*=.2; } else s=texture2D(t,v).rgb;
      float z=texture2D(dep,v).x; float d=near*far/(far-z*(far-near)); float co=smoothstep(foc*4.,foc*20.,d)*.85 + smoothstep(foc*.42,foc*.12,d)*.8; 
      s=mix(s,texture2D(soft,v).rgb,clamp(co,0.,1.)); s+=texture2D(b1,v).rgb*.10+texture2D(b2,v).rgb*.16;
      s*=1.-.62*smoothstep(.10,.62,r2); s=AgXToneMapping(s);
      s=pow(max(s,0.),vec3(1.16))*1.12; float l=dot(s,vec3(.2126,.7152,.0722)); s=max(mix(vec3(l),s,1.24),0.); s=mix(12.92*s,1.055*pow(s,vec3(.41667))-.055,step(.0031308,s));
      s+=(fract(sin(dot(gl_FragCoord.xy+fract(time)*91.,vec2(12.9898,78.233)))*43758.5453)-.5)*.022; gl_FragColor=vec4(s*fade,1.); }`, { t: { value: main.texture }, soft: { value: b.texture }, b1: { value: d.texture }, b2: { value: f.texture }, dep: { value: main.depthTexture }, near: { value: 1 }, far: { value: 1 }, foc: { value: 7 }, time: { value: 0 }, boost: { value: 0 }, fade: { value: 0 }, asp: { value: 1 }, px: { value: new THREE.Vector2() }, toneMappingExposure: { value: .42 } });
  const pass = (m, to) => { quad.material = m; renderer.setRenderTarget(to); renderer.render(sc, fs); };
  return { main, comp, size(w, h) { main.setSize(w, h); const S = (r, k) => r.setSize(Math.max(2, w / k | 0), Math.max(2, h / k | 0)); S(a, 3); S(b, 3); S(c, 6); S(d, 6); S(e, 16); S(f, 16); },
    render() {
      renderer.setRenderTarget(main); renderer.render(scene, cam); const D = (src, dst, tmpT, th) => { down.uniforms.t.value = src.texture; down.uniforms.px.value.set(.7 / dst.width, .7 / dst.height).multiplyScalar(.7); down.uniforms.th.value = th; pass(down, dst); blur.uniforms.t.value = dst.texture; blur.uniforms.px.value.set(1 / dst.width, 0); pass(blur, tmpT); blur.uniforms.t.value = tmpT.texture; blur.uniforms.px.value.set(0, 1 / dst.height); pass(blur, dst); };
      D(main, b, a, 0); D(b, d, c, 5); D(d, f, e, 0); comp.uniforms.near.value = cam.near; comp.uniforms.far.value = cam.far; pass(comp, null);
    } };
}
export const grade = (k, v) => post.comp.uniforms[k].value = v;
let W = 0, Hh = 0;
export function resize() { const w = Q.w, h = Q.h; W = w; Hh = h; const pr = Math.min(devicePixelRatio || 1, 2) * Q.dpr; renderer.setPixelRatio(pr); renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); post.size(Math.round(w * pr), Math.round(h * pr)); }
export function render(t) { if (Q.w !== W || Q.h !== Hh) resize(); post.comp.uniforms.time.value = t; renderer.info.reset(); post.render(); return renderer.info.render; }
