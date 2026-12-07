// "Last Light" — wordless. A tiny robot whose lamp is dying gives its last spark to a drowning firefly.
// The firefly flies off into the storm... and comes back with a thousand others, who relight the robot and the whole city.
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

export const DURATION = 36;

// ---------- deterministic helpers ----------
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const sm = k => k * k * (3 - 2 * k);
const smt = (t, a, b) => sm(cl((t - a) / (b - a)));          // 0→1 between a and b, smooth
const ease = k => k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const noise1 = x => { const i = Math.floor(x), f = x - i; const u = f * f * (3 - 2 * f); return lerp(hash(i), hash(i + 1), u) * 2 - 1; };

export async function setup(THREE, { renderer, W, H }) {
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const scene = new THREE.Scene();
  const FOG = new THREE.Color(0x0b1430);
  scene.fog = new THREE.FogExp2(FOG, 0.055);
  const camera = new THREE.PerspectiveCamera(38, W / H, 0.05, 200);

  // ---------- sky: gradient + drifting clouds + moon, one shader ----------
  const skyU = { uT: { value: 0 }, uGlow: { value: 0 }, uClear: { value: 0 }, uMoon: { value: 0 } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(90, 48, 24), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, uniforms: skyU,
    vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `
      uniform float uT, uGlow, uClear, uMoon; varying vec3 vP;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
        return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
      float fbm(vec2 p){ float s=0., a=.5; for(int i=0;i<5;i++){ s+=a*n(p); p*=2.03; a*=.5; } return s; }
      void main(){
        float y = vP.y;
        vec3 col = mix(vec3(.035,.06,.14), vec3(.01,.015,.05), smoothstep(-.05,.6,y));
        vec2 uv = vP.xz/(y+.35)*1.6 + vec2(uT*.03, uT*.012);
        float c = fbm(uv*1.3);
        float cover = mix(.82, .42, uClear);
        float cl = smoothstep(cover-.25, cover+.2, c) * smoothstep(-.02,.25,y);
        // moon (behind clouds until it clears)
        vec3 md = normalize(vec3(.32,.55,-.77));
        float m = dot(normalize(vP), md);
        float disc = smoothstep(.9994,.9997,m);
        float halo = pow(max(m,0.), 180.)*.9 + pow(max(m,0.),18.)*.18;
        vec3 moon = vec3(1.,.95,.82)*(disc*2.2 + halo) * uMoon;
        col += moon*(1.-cl*.85);
        vec3 cloudCol = mix(vec3(.06,.08,.16), vec3(.16,.17,.26), c);
        cloudCol += vec3(1.,.78,.32)*uGlow*(smoothstep(.25,.85,c)*2.6 + .25);        // fireflies lighting the clouds from inside
        col = mix(col, cloudCol, cl*.95);
        gl_FragColor = vec4(col,1.);
      }`
  }));
  scene.add(sky);

  // ---------- lights ----------
  const hemi = new THREE.HemisphereLight(0x5a6fb0, 0x140c1c, 0.55); scene.add(hemi);
  const moonL = new THREE.DirectionalLight(0x9fb4ff, 0.7); moonL.position.set(4, 7, -6); moonL.castShadow = true;
  moonL.shadow.mapSize.set(1024, 1024); Object.assign(moonL.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 25 }); moonL.shadow.bias = -0.0008;
  scene.add(moonL);
  const fill = new THREE.DirectionalLight(0xffb27a, 0.0); fill.position.set(-2, 3, 4); scene.add(fill);

  // ---------- city (each building lights up on its own beat) ----------
  const winTex = (seed) => { const c = document.createElement('canvas'); c.width = 64; c.height = 128; const x = c.getContext('2d');
    x.fillStyle = '#000'; x.fillRect(0, 0, 64, 128);
    for (let r = 0; r < 14; r++) for (let k = 0; k < 6; k++) { const v = hash(seed * 91 + r * 7 + k * 13); if (v < 0.72) continue;
      x.fillStyle = v > 0.9 ? '#ffd9a0' : v > 0.75 ? '#ffb35c' : '#ffe7c2'; x.fillRect(4 + k * 10, 4 + r * 9, 6, 5); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; return t; };
  const texes = [0, 1, 2, 3, 4, 5].map(winTex);
  const buildings = [];
  const city = new THREE.Group(); scene.add(city);
  for (let i = 0; i < 70; i++) {
    const ang = -1.15 + (i / 70) * 2.3 + (hash(i) - 0.5) * 0.05;
    const dist = 9 + hash(i + 3) * 17;
    const w = 1.0 + hash(i + 9) * 1.8, d = 1.0 + hash(i + 11) * 1.2, h = 3 + hash(i + 5) * 8 + (dist > 17 ? 4 : 0);
    const mat = new THREE.MeshStandardMaterial({ color: 0x141a2e, roughness: 0.85, emissive: 0xffffff, emissiveMap: texes[i % 6], emissiveIntensity: 0 });
    mat.emissiveMap = texes[i % 6].clone(); mat.emissiveMap.needsUpdate = true; mat.emissiveMap.repeat.set(Math.max(1, Math.round(w)), Math.max(1, Math.round(h / 3)));
    mat.emissiveMap.wrapS = mat.emissiveMap.wrapT = THREE.RepeatWrapping;
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
    m.position.set(Math.sin(ang) * dist, h / 2 - 3.2, -Math.cos(ang) * dist - 2);
    m.rotation.y = -ang + (hash(i + 2) - 0.5) * 0.3;
    city.add(m);
    buildings.push({ m, dist, ang, base: hash(i + 21) < 0.12 ? 0.6 : 0.0 });   // a few windows already lit at the start
  }

  // ---------- rooftop set ----------
  const roofMat = new THREE.MeshPhysicalMaterial({ color: 0x23293b, roughness: 0.32, metalness: 0.05, clearcoat: 0.6, clearcoatRoughness: 0.25 });
  const roof = new THREE.Mesh(new THREE.BoxGeometry(6, 0.4, 5), roofMat); roof.position.set(0, -0.2, -0.6); roof.receiveShadow = true; scene.add(roof);
  // tiles: subtle grid lines baked into a texture for scale
  { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#7a7f8f'; x.fillRect(0, 0, 256, 256);
    x.strokeStyle = '#4b4f5c'; x.lineWidth = 3; for (let i = 0; i <= 256; i += 64) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 256); x.stroke(); x.beginPath(); x.moveTo(0, i); x.lineTo(256, i); x.stroke(); }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(12, 10); t.colorSpace = THREE.SRGBColorSpace; roofMat.map = t; }
  const ledgeMat = new THREE.MeshStandardMaterial({ color: 0x343a52, roughness: 0.6 });
  const ledge = new THREE.Mesh(new THREE.BoxGeometry(6, 0.22, 0.3), ledgeMat); ledge.position.set(0, 0.11, 1.75); ledge.castShadow = ledge.receiveShadow = true; scene.add(ledge);
  const chim = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.1, 0.5), new THREE.MeshStandardMaterial({ color: 0x4a3333, roughness: 0.8 })); chim.position.set(-1.9, 0.55, -1.2); chim.castShadow = true; scene.add(chim);
  const tank = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 1.0, 32), new THREE.MeshStandardMaterial({ color: 0x3c4660, roughness: 0.5, metalness: 0.3 })); tank.position.set(1.9, 0.9, -1.6); tank.castShadow = true; scene.add(tank);
  [[-0.4, -0.4], [0.4, -0.4], [-0.4, 0.4], [0.4, 0.4]].forEach(([dx, dz]) => { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.4), ledgeMat); l.position.set(1.9 + dx, 0.2, -1.6 + dz); scene.add(l); });
  // fairy-light string over the roof (dark at first; lights up at the end)
  const bulbs = []; const bulbMatBase = new THREE.MeshStandardMaterial({ color: 0x332a1a, emissive: 0xffc070, emissiveIntensity: 0 });
  for (let i = 0; i < 18; i++) { const k = i / 17; const b = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 8), bulbMatBase.clone());
    b.position.set(lerp(-1.9, 1.9, k), 1.55 - Math.sin(k * Math.PI) * 0.45 + 0.6 * (1 - k), lerp(-1.1, -1.6, k)); scene.add(b); bulbs.push(b); }
  // puddle: a mirror-ish disc
  const puddle = new THREE.Mesh(new THREE.CircleGeometry(0.55, 48), new THREE.MeshPhysicalMaterial({ color: 0x0d1530, roughness: 0.04, metalness: 0.2, clearcoat: 1, transparent: true, opacity: 0.92 }));
  puddle.rotation.x = -Math.PI / 2; puddle.scale.set(1.3, 1, 1); puddle.position.set(0.55, 0.003, 0.55); puddle.receiveShadow = true; scene.add(puddle);

  // ---------- Pip, the robot ----------
  const shell = new THREE.MeshPhysicalMaterial({ color: 0xf1ebe0, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.15, sheen: 0.3 });
  const dark = new THREE.MeshPhysicalMaterial({ color: 0x10131d, roughness: 0.12, clearcoat: 1 });
  const joint = new THREE.MeshStandardMaterial({ color: 0x8c8f9c, roughness: 0.4, metalness: 0.7 });
  const eyeMat = new THREE.MeshBasicMaterial({ color: 0x8ff3ff });
  const lampMat = new THREE.MeshStandardMaterial({ color: 0x2a1a08, emissive: 0xffb347, emissiveIntensity: 3 });
  const pip = new THREE.Group(); scene.add(pip);
  const hips = new THREE.Group(); hips.position.y = 0.26; pip.add(hips);
  const bodyPts = []; for (let i = 0; i <= 24; i++) { const a = i / 24; const y = a * 0.42; const r = 0.155 * Math.sin(Math.PI * (0.08 + a * 0.84)) + 0.02 * (1 - a); bodyPts.push(new THREE.Vector2(Math.max(0.001, r), y)); }
  const body = new THREE.Mesh(new THREE.LatheGeometry(bodyPts, 48), shell); body.castShadow = true; hips.add(body);
  const belly = new THREE.Mesh(new THREE.CircleGeometry(0.075, 40), dark); belly.position.set(0, 0.2, 0.149); hips.add(belly);
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.048, 32, 16), lampMat); lamp.position.set(0, 0.2, 0.13); hips.add(lamp);
  const lampLight = new THREE.PointLight(0xffb347, 0.3, 1.4, 2); lampLight.position.set(0, 0.2, 0.32); hips.add(lampLight);
  const neck = new THREE.Group(); neck.position.y = 0.43; hips.add(neck);
  const head = new THREE.Group(); neck.add(head);
  const skull = new THREE.Mesh(new THREE.SphereGeometry(0.16, 48, 32), shell); skull.scale.set(1.18, 0.9, 1.0); skull.position.y = 0.12; skull.castShadow = true; head.add(skull);
  const visor = new THREE.Mesh(new THREE.SphereGeometry(0.162, 48, 32, -0.95, 1.9, 0.95, 1.05), dark); visor.scale.set(1.18, 0.9, 1.0); visor.position.y = 0.12; visor.rotation.y = 0; head.add(visor);
  // visor sphere segment faces +x by default; rotate so it faces the camera (+z)
  visor.rotation.y = Math.PI / 2;
  const eyes = [-1, 1].map(s => { const e = new THREE.Mesh(new THREE.CapsuleGeometry(0.024, 0.036, 8, 16), eyeMat); e.position.set(s * 0.066, 0.128, 0.166); head.add(e); return e; });
  const eyeLight = new THREE.PointLight(0x8ff3ff, 0.05, 0.4, 2); eyeLight.position.set(0, 0.12, 0.3); head.add(eyeLight);
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.12), joint); ant.position.set(0.05, 0.3, 0); ant.rotation.z = -0.25; head.add(ant);
  const antBulbMat = new THREE.MeshStandardMaterial({ color: 0x331a10, emissive: 0xff7a59, emissiveIntensity: 1.5 });
  const antBulb = new THREE.Mesh(new THREE.SphereGeometry(0.022, 16, 12), antBulbMat); antBulb.position.set(0.066, 0.36, 0); head.add(antBulb);
  [-1, 1].forEach(s => { const ear = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.03, 24), joint); ear.rotation.z = Math.PI / 2; ear.position.set(s * 0.19, 0.12, 0); head.add(ear); });
  const mkLimb = (len, r) => { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 8, 16), shell); m.position.y = -len / 2 - r * 0.5; m.castShadow = true; g.add(m);
    const tip = new THREE.Mesh(new THREE.SphereGeometry(r * 1.45, 20, 14), joint); tip.position.y = -len - r * 0.9; g.add(tip); g.tip = tip; return g; };
  const arms = [-1, 1].map(s => { const a = mkLimb(0.13, 0.03); a.position.set(s * 0.16, 0.33, 0); hips.add(a); return a; });
  const legs = [-1, 1].map(s => { const l = mkLimb(0.1, 0.036); l.position.set(s * 0.07, 0.04, 0); pip.add(l); l.position.y = 0.24; return l; });
  pip.traverse(o => { if (o.isMesh) o.castShadow = true; });

  // ---------- the firefly (hero) ----------
  const glowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
    g.addColorStop(0, 'rgba(255,255,220,1)'); g.addColorStop(0.18, 'rgba(255,220,120,0.85)'); g.addColorStop(0.45, 'rgba(255,170,60,0.25)'); g.addColorStop(1, 'rgba(255,140,40,0)');
    x.fillStyle = g; x.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const fly = new THREE.Group(); fly.scale.setScalar(2.2); scene.add(fly);
  const flyBody = new THREE.Mesh(new THREE.CapsuleGeometry(0.012, 0.03, 6, 12), new THREE.MeshStandardMaterial({ color: 0x2b2216, roughness: 0.5 })); flyBody.rotation.z = Math.PI / 2; fly.add(flyBody);
  const flyTailMat = new THREE.MeshStandardMaterial({ color: 0x553300, emissive: 0xffd36b, emissiveIntensity: 2 });
  const flyTail = new THREE.Mesh(new THREE.SphereGeometry(0.014, 16, 12), flyTailMat); flyTail.position.x = -0.028; fly.add(flyTail);
  const wingMat = new THREE.MeshBasicMaterial({ color: 0xcfe6ff, transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false });
  const wings = [-1, 1].map(s => { const w = new THREE.Mesh(new THREE.CircleGeometry(0.03, 16), wingMat); w.scale.set(1, 0.45, 1); w.position.set(0.004, 0.012, s * 0.012); fly.add(w); return w; });
  const flyGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xffd27a, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); flyGlow.scale.setScalar(0.12); fly.add(flyGlow);
  const flyLight = new THREE.PointLight(0xffc860, 0.1, 0.8, 2); fly.add(flyLight);

  // ---------- particles: rain, splashes, sparks, the swarm ----------
  const N_RAIN = 5000;
  const rainGeo = new THREE.BufferGeometry(); const rainPos = new Float32Array(N_RAIN * 6); rainGeo.setAttribute('position', new THREE.BufferAttribute(rainPos, 3));
  const rainMat = new THREE.LineBasicMaterial({ color: 0x9fb6e6, transparent: true, opacity: 0.45, depthWrite: false, fog: true });
  const rain = new THREE.LineSegments(rainGeo, rainMat); rain.frustumCulled = false; scene.add(rain);
  const rainSeed = Array.from({ length: N_RAIN }, (_, i) => [hash(i * 3.1) * 10 - 5, hash(i * 7.7) * 8, hash(i * 1.3) * 9 - 6.5, 7 + hash(i * 5.5) * 3]);

  const pointsMat = (size) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { map: { value: glowTex }, uScale: { value: H * 0.5 } },
    vertexShader: `attribute float aSize; attribute float aAlpha; varying float vA; uniform float uScale;
      void main(){ vA = aAlpha; vec4 mv = modelViewMatrix*vec4(position,1.); gl_PointSize = aSize*uScale/(-mv.z); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform sampler2D map; varying float vA; void main(){ vec4 c = texture2D(map, gl_PointCoord); gl_FragColor = vec4(c.rgb*vec3(1.,.86,.55)*1.6, c.a*vA); }` });
  const mkPoints = n => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    g.setAttribute('aSize', new THREE.BufferAttribute(new Float32Array(n), 1)); g.setAttribute('aAlpha', new THREE.BufferAttribute(new Float32Array(n), 1));
    const p = new THREE.Points(g, pointsMat()); p.frustumCulled = false; scene.add(p); return p; };
  const N_SWARM = 900, swarm = mkPoints(N_SWARM);
  const N_SPARK = 160, sparks = mkPoints(N_SPARK);
  const N_SPLASH = 90, splash = mkPoints(N_SPLASH);
  splash.material.fragmentShader = `uniform sampler2D map; varying float vA; void main(){ vec4 c = texture2D(map, gl_PointCoord); gl_FragColor = vec4(vec3(.75,.85,1.)*c.a, c.a*vA*.6); }`;

  // ---------- post: bloom + vignette/grain ----------
  const composer = new EffectComposer(renderer);
  composer.setSize(W, H);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.7, 0.5, 0.82); composer.addPass(bloom);
  const grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, uT: { value: 0 }, uFade: { value: 1 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uT, uFade; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
      void main(){ vec4 c = texture2D(tDiffuse, vUv);
        vec2 d = vUv-.5; d.x *= .5625; float v = smoothstep(.75,.18,length(d));
        c.rgb *= mix(.55,1.,v);
        c.rgb += (h(vUv*vec2(1080.,1920.)+fract(uT*7.))-.5)*.035;
        c.rgb *= uFade;
        gl_FragColor = c; }` });
  composer.addPass(grade);
  composer.addPass(new OutputPass());

  // ======================================================================
  // TIMELINE  (all in seconds)
  // 0-3 hook: lamp flicker close-up | 3-9 walk in storm | 9-14 finds firefly in puddle | 14-20 gives its spark, goes dark,
  // firefly flies off | 20-23 silence | 23-30 the swarm pours down, relights Pip, rain stops, city lights up | 30-36 together
  // ======================================================================
  const T = { walk: 2.6, stop: 8.6, kneel: 10.0, scoop: 11.6, hold: 13.2, give: 14.6, out: 17.2, lift: 17.8, gone: 20.2, glow: 22.4, pour: 23.6, hit: 26.4, wake: 27.4, city: 28.0, sit: 30.6 };

  const pipX = t => lerp(-1.45, 0.05, ease(smt(t, T.walk, T.stop)));
  const lampLevel = t => {   // the battery: flickers, fades, out at T.out, roars back at T.wake
    const base = t < T.give ? lerp(0.55, 0.3, smt(t, 0, T.give)) : t < T.out ? lerp(0.3, 0, smt(t, T.give, T.out)) : 0;
    const fl = t < T.out ? (noise1(t * 9) > 0.55 ? 0.15 : 1) * (0.85 + 0.15 * noise1(t * 23)) : 1;
    const back = smt(t, T.hit + 0.2, T.wake + 0.4);
    return Math.max(base * fl, back * (0.72 + 0.05 * Math.sin(t * 3)));
  };
  const rainAmt = t => 1 - smt(t, T.wake, T.city + 1.5);
  const swarmIn = t => smt(t, T.pour, T.hit);

  // firefly path
  const flyPos = (t, out) => {
    if (t < T.scoop) { // struggling in the puddle
      const k = t * 7; out.set(0.52 + 0.03 * Math.sin(k), 0.012 + 0.006 * Math.abs(Math.sin(k * 1.3)), 0.5 + 0.02 * Math.cos(k * 0.8)); return;
    }
    if (t < T.lift) { // cupped in Pip's hands, in front of the chest lamp
      const k0 = ease(smt(t, T.scoop - 0.6, T.scoop + 0.4)); const hp = V(lerp(0.52, pipX(t), k0), lerp(0.03, 0.5 + 0.03 * smt(t, T.scoop, T.hold), k0), lerp(0.5, 0.6, k0)); out.copy(hp); out.y += 0.01 * Math.sin(t * 3); return;
    }
    if (t < T.pour) { // rises, circles once, flies up into the clouds
      const k = (t - T.lift) / (T.gone - T.lift); const a = k * 5.2;
      out.set(pipX(t) + Math.sin(a) * 0.25 * (1 - k) + k * 0.6, 0.6 + ease(cl(k)) * 5.5, 0.27 + Math.cos(a) * 0.25 * (1 - k) - k * 2.0); return;
    }
    // comes back down with the swarm and settles on Pip's knee/hand
    const k = smt(t, T.hit - 0.6, T.sit + 1.2);
    const from = V(0.9, 4.5, -2.0), to = V(0.24, 0.43, 0.42);
    out.lerpVectors(from, to, ease(k)); out.y += Math.sin(t * 2.2) * 0.03 * (1 - k) + 0.008 * Math.sin(t * 5);
  };
  const tmp = new THREE.Vector3(), tmp2 = new THREE.Vector3();

  // ---------- camera: long smooth moves, framed on Pip (A) or on the firefly (F) ----------
  // [t, pos, look, fov]; each vector is [anchor, dx, dy, dz] with anchor 'A' (Pip chest), 'F' (firefly) or 'W' (world)
  const SH = [
    [0.0, ['A', 0.45, 0.25, 1.6], ['A', 0, 0.17, 0], 28],
    [2.4, ['A', 0.8, 0.35, 2.6], ['A', 0, 0.1, 0], 30],
    [5.6, ['A', 1.8, 0.6, 3.8], ['A', 0.3, 0.05, 0], 32],
    [8.4, ['W', 1.6, 1.0, 3.0], ['W', 0.3, 0.3, 0.4], 32],
    [10.2, ['W', 1.2, 0.35, 1.9], ['W', 0.42, 0.14, 0.48], 28],
    [12.6, ['A', 0.7, 0.28, 2.0], ['A', 0, 0.13, 0], 28],
    [15.8, ['A', 0.5, 0.25, 1.75], ['A', 0, 0.13, 0], 26],
    [18.0, ['A', 0.8, 0.0, 2.4], ['F', 0, 0, 0], 40],
    [20.6, ['A', 1.0, 0.35, 2.4], ['A', 0, 0.05, 0], 30],
    [23.2, ['A', 0.6, 0.0, 2.2], ['A', -0.3, 2.6, -2.2], 44],
    [26.0, ['A', 0.8, 0.35, 2.6], ['A', 0, 0.15, 0], 34],
    [28.2, ['A', 1.6, 1.4, 4.4], ['A', -0.1, 0.6, -2.5], 40],
    [31.0, ['A', 0.4, 0.7, 4.2], ['A', 0, 0.5, -1.5], 38],
    [36.0, ['A', 0.2, 1.2, 5.6], ['A', 0, 1.0, -3.5], 40],
  ];
  const anchor = (v, t, out) => { if (v[0] === 'A') out.set(pipX(t), 0.45, 0.25); else if (v[0] === 'F') { flyPos(t, out); } else out.set(0, 0, 0); out.x += v[1]; out.y += v[2]; out.z += v[3]; return out; };
  const cA = new THREE.Vector3(), cB = new THREE.Vector3(), cC = new THREE.Vector3(), cD = new THREE.Vector3();
  const camAt = t => { let i = 0; while (i < SH.length - 2 && t >= SH[i + 1][0]) i++;
    const [t0, p0, l0, f0] = SH[i], [t1, p1, l1, f1] = SH[i + 1]; const k = ease(smt(t, t0, t1));
    camera.position.lerpVectors(anchor(p0, t, cA), anchor(p1, t, cB), k);
    tmp.lerpVectors(anchor(l0, t, cC), anchor(l1, t, cD), k);
    camera.position.x += 0.006 * noise1(t * 0.7); camera.position.y += 0.005 * noise1(t * 0.9 + 4);   // handheld breath
    camera.lookAt(tmp); camera.fov = lerp(f0, f1, k); camera.updateProjectionMatrix(); };

  // ---------- Pip's acting ----------
  const pose = t => {
    const x = pipX(t); pip.position.set(x, 0, 0.25); pip.rotation.y = t < T.stop ? 0.9 - 0.9 * smt(t, T.stop - 1.2, T.stop) : 0;
    const walking = t > T.walk && t < T.stop ? smt(t, T.walk, T.walk + 0.4) * (1 - smt(t, T.stop - 0.4, T.stop)) : 0;
    const ph = (t - T.walk) * 6.5;
    legs[0].rotation.x = Math.sin(ph) * 0.55 * walking; legs[1].rotation.x = -Math.sin(ph) * 0.55 * walking;
    const bob = Math.abs(Math.sin(ph)) * 0.025 * walking;
    const lv = lampLevel(t);
    // tiredness: drooping as the lamp dies
    const tired = 1 - cl(lv / 0.55);
    const kneel = smt(t, T.kneel - 0.5, T.kneel + 0.4) * (1 - smt(t, T.hold, T.hold + 0.8));
    const slump = smt(t, T.out - 0.3, T.out + 0.9) * (1 - smt(t, T.hit, T.wake + 0.3));
    const sit = smt(t, T.sit - 0.8, T.sit + 0.6);
    hips.position.y = 0.26 + bob - kneel * 0.08 - slump * 0.06 - sit * 0.1;
    hips.rotation.x = kneel * 0.45 + slump * 0.32 + tired * 0.08 - smt(t, T.wake, T.wake + 0.5) * 0.12 * (1 - smt(t, T.wake + 0.6, T.city));
    hips.rotation.z = Math.sin(ph) * 0.04 * walking;
    hips.scale.set(1 + bob * 1.2, 1 - bob * 1.8, 1 + bob * 1.2);                       // squash on each step
    const wakePop = Math.exp(-Math.max(0, t - T.wake) * 4) * (t > T.wake ? 1 : 0);
    hips.scale.multiplyScalar(1 + wakePop * 0.08);
    legs.forEach(l => { l.rotation.x -= sit * 1.3; l.position.y = 0.24 - sit * 0.06; });
    // head: looks around in the storm, then down to the puddle, follows the firefly up, slumps, snaps up at the swarm
    let yaw = 0.25 * noise1(t * 0.6), pitch = 0.1 + tired * 0.25;
    if (t > T.stop - 0.4 && t < T.scoop) { pitch = lerp(pitch, 0.75, smt(t, T.stop - 0.4, T.stop + 0.6)); yaw = lerp(yaw, -0.25, smt(t, T.stop - 0.4, T.stop + 0.6)); }
    if (t >= T.scoop && t < T.lift) { pitch = 0.55; yaw = 0; }
    if (t >= T.lift && t < T.out + 1.5) { fly.getWorldPosition(tmp2); const up = cl((tmp2.y - 0.6) / 2.5); pitch = lerp(0.5, -0.55, up) * (1 - slump) + slump * 0.9; yaw = 0.15 * up; }
    if (t >= T.out + 1.5 && t < T.pour + 0.5) { pitch = 0.9; yaw = -0.1; }
    if (t >= T.pour + 0.5) { pitch = lerp(0.9, -0.5, smt(t, T.pour + 0.5, T.pour + 1.4)); pitch = lerp(pitch, 0.05, smt(t, T.wake + 0.3, T.city)); yaw = 0.2 * Math.sin(t * 1.1) * smt(t, T.hit, T.city); }
    if (t >= T.sit) { const fk = smt(t, T.sit, T.sit + 1.5); pitch = lerp(pitch, 0.35, fk); yaw = lerp(yaw, 0.45, fk); }
    head.rotation.set(pitch, yaw, 0.08 * noise1(t * 0.5 + 9) + slump * 0.15);
    // arms: swing → reach → cup → hold to chest → hang → raise in joy → rest
    const swing = Math.sin(ph) * 0.45 * walking;
    let ax = -swing, bx = swing, az = 0.15;
    const reach = smt(t, T.kneel - 0.2, T.scoop) * (1 - smt(t, T.scoop, T.hold));
    const cup = smt(t, T.scoop - 0.3, T.hold) * (1 - smt(t, T.lift - 0.3, T.lift + 0.4));
    ax = lerp(ax, -1.1, reach); bx = lerp(bx, -1.1, reach);
    ax = lerp(ax, -1.2, cup); bx = lerp(bx, -1.2, cup); az = lerp(az, 0.15, cup);
    const joy = smt(t, T.wake, T.wake + 0.5) * (1 - smt(t, T.city + 0.8, T.sit));
    ax = lerp(ax, -2.6 + 0.2 * Math.sin(t * 8), joy); bx = lerp(bx, -2.6 + 0.2 * Math.sin(t * 8 + 1), joy); az = lerp(az, -0.25, joy);
    const rest = smt(t, T.sit - 0.4, T.sit + 0.8); ax = lerp(ax, -0.6, rest); bx = lerp(bx, -0.9, rest); az = lerp(az, 0.3, rest);
    ax += slump * 0.2; bx += slump * 0.2;
    const inward = cup * 0.75 + reach * 0.25; arms[0].rotation.set(ax, 0, -az - tired * 0.1 + inward * 1.5); arms[1].rotation.set(bx, 0, az + tired * 0.1 - inward * 1.5);
    // eyes: blink, dim with the battery, crescent-happy at the end
    const blink = [3.1, 6.2, 9.4, 12.9, 21.6, 27.9, 33.2].some(b => t > b && t < b + 0.14) ? 0.12 : 1;
    const eyeOn = t < T.out ? 0.35 + 0.65 * cl(lv / 0.4) : smt(t, T.hit + 0.4, T.wake + 0.2);
    eyes.forEach(e => { e.scale.set(1, blink * (0.25 + 0.75 * eyeOn) * (t > T.sit + 0.5 ? 0.55 : 1), 1); });
    eyeMat.color.setRGB(0.25 * eyeOn + 0.02, 0.85 * eyeOn + 0.02, 1.0 * eyeOn + 0.03);
    eyeLight.intensity = 0.04 * eyeOn;
    lampMat.emissiveIntensity = 0.02 + lv * 2.4; lampLight.intensity = lv * 0.35;
    antBulbMat.emissiveIntensity = 0.3 + lv * 2.2 * (0.6 + 0.4 * Math.sin(t * 2.5));
  };

  const render = t => {
    skyU.uT.value = t;
    const sw = swarmIn(t);
    skyU.uGlow.value = smt(t, T.glow, T.pour + 0.6) * (1 - smt(t, T.hit, T.city + 1.5) * 0.8);
    skyU.uClear.value = smt(t, T.wake, T.sit);
    skyU.uMoon.value = 0.25 + 0.75 * smt(t, T.city, T.sit + 1);
    pose(t);
    flyPos(t, tmp); fly.position.copy(tmp);
    fly.rotation.y = t * 1.3; wings.forEach((w, i) => { w.rotation.x = (i ? 1 : -1) * (0.4 + 0.6 * Math.abs(Math.sin(t * 60))); });
    const flyBright = t < T.give ? 0.25 + 0.1 * Math.sin(t * 2) : t < T.out + 0.2 ? lerp(0.25, 1.6, smt(t, T.give, T.out)) : 1.3 + 0.2 * Math.sin(t * 4);
    flyTailMat.emissiveIntensity = flyBright * 3; flyGlow.scale.setScalar((0.06 + flyBright * 0.13) / 1.6); flyLight.intensity = flyBright * 0.18;
    flyGlow.material.opacity = cl(0.3 + flyBright);
    // lights + mood
    moonL.intensity = 0.55 + 0.6 * smt(t, T.city, T.sit + 1);
    fill.intensity = 0.45 * smt(t, T.hit, T.city + 1);
    hemi.intensity = 0.5 + 0.35 * smt(t, T.hit, T.sit);
    scene.fog.density = lerp(0.055, 0.03, smt(t, T.wake, T.sit));
    // city: a wave of windows lighting up outward from the roof
    buildings.forEach(b => { const wave = 0.85 * smt(t, T.city + (b.dist - 9) * 0.09 + Math.abs(b.ang) * 0.4, T.city + (b.dist - 9) * 0.09 + Math.abs(b.ang) * 0.4 + 0.5);
      b.m.material.emissiveIntensity = (b.base * (0.7 + 0.3 * Math.sin(t * 0.7 + b.dist)) * (1 - smt(t, 4, 16) * 0.85) + wave * 1.3); });
    bulbs.forEach((bb, i) => { bb.material.emissiveIntensity = 2.5 * smt(t, T.city + 0.6 + i * 0.07, T.city + 0.9 + i * 0.07); });
    // rain
    const ra = rainAmt(t); rainMat.opacity = 0.45 * ra;
    for (let i = 0; i < N_RAIN; i++) { const [x, y0, z, sp] = rainSeed[i]; const y = ((y0 - sp * t) % 8 + 8) % 8 - 0.5; const o = i * 6;
      rainPos[o] = x + 0.12 * (y + 0.5) * 0.08; rainPos[o + 1] = y; rainPos[o + 2] = z; rainPos[o + 3] = x - 0.012; rainPos[o + 4] = y + 0.16; rainPos[o + 5] = z; }
    rainGeo.attributes.position.needsUpdate = true;
    { const P = splash.geometry.attributes; for (let i = 0; i < N_SPLASH; i++) { const per = 0.35 + hash(i) * 0.4; const ph = ((t + hash(i * 3) * 5) % per) / per;
        const cyc = Math.floor((t + hash(i * 3) * 5) / per); const sx = hash(i * 17 + cyc * 3.3) * 5 - 2.5, sz = hash(i * 29 + cyc * 1.7) * 3.5 - 1.6;
        P.position.setXYZ(i, sx, 0.01 + ph * 0.03, sz); P.aSize.setX(i, 0.02 + ph * 0.06); P.aAlpha.setX(i, (1 - ph) * ra * 0.8); }
      P.position.needsUpdate = P.aSize.needsUpdate = P.aAlpha.needsUpdate = true; }
    // sparks: Pip's lamp → firefly (the gift), then swarm → Pip's lamp (the return)
    { const P = sparks.geometry.attributes; const lampW = new THREE.Vector3(); lamp.getWorldPosition(lampW); const flyW = fly.position;
      const giveK = t > T.give && t < T.out + 0.3 ? 1 : 0, backK = t > T.hit - 0.3 && t < T.wake + 0.6 ? 1 : 0;
      for (let i = 0; i < N_SPARK; i++) { let a = 0, s = 0.02;
        if (giveK) { const u = ((t - T.give) * 0.9 + i / N_SPARK) % 1; const from = lampW, to = flyW;
          const mid = tmp2.copy(from).lerp(to, 0.5); mid.y += 0.08;
          const p1 = from.clone().lerp(mid, u), p2 = mid.clone().lerp(to, u); const p = p1.lerp(p2, u);
          p.x += 0.012 * Math.sin(i * 3 + t * 20); p.y += 0.012 * Math.cos(i * 5 + t * 17);
          P.position.setXYZ(i, p.x, p.y, p.z); a = Math.sin(u * Math.PI) * (1 - smt(t, T.out - 0.2, T.out + 0.3)); s = 0.025; }
        else if (backK) { const u = cl((t - (T.hit - 0.3)) * 1.2 + hash(i) * 0.4 - 0.2); const ang = hash(i * 7) * 6.28, rad = (1 - u) * (0.9 + hash(i * 3) * 0.8);
          P.position.setXYZ(i, lampW.x + Math.cos(ang + u * 6) * rad, lampW.y + (1 - u) * (0.6 + hash(i * 11)) , lampW.z + Math.sin(ang + u * 6) * rad);
          a = Math.sin(u * Math.PI) * (1 - smt(t, T.wake + 0.2, T.wake + 0.6)); s = 0.03; }
        else P.position.setXYZ(i, 0, -10, 0);
        P.aAlpha.setX(i, a); P.aSize.setX(i, s); }
      P.position.needsUpdate = P.aAlpha.needsUpdate = P.aSize.needsUpdate = true; }
    // the swarm: a glowing waterfall out of the clouds that spirals around Pip, then drifts over the city
    { const P = swarm.geometry.attributes; const cx = pipX(t), cz = 0.25;
      for (let i = 0; i < N_SWARM; i++) { const r0 = hash(i * 1.7), r1 = hash(i * 2.9), r2 = hash(i * 4.3);
        const start = T.pour + r0 * 1.6; const k = cl((t - start) / 2.6);
        let x, y, z, a = 0;
        if (t < start) { x = 0; y = -20; z = 0; }
        else {
          const fallY = lerp(9 + r1 * 4, 0.35 + r2 * 1.1, ease(k));
          const spin = (t - start) * (1.2 + r1) + r0 * 6.28, rad = lerp(2.5 + r2 * 2, 0.35 + r1 * 0.9, ease(k));
          x = cx + Math.cos(spin) * rad; z = cz + Math.sin(spin) * rad * 0.8 - 0.2; y = fallY;
          // after the city wakes, they drift out over the rooftops
          const d = smt(t, T.city + r0 * 2, T.city + 4 + r0 * 3);
          x = lerp(x, (r1 - 0.5) * 12 + Math.sin(t * 0.3 + i) * 0.4, d); y = lerp(y, 0.6 + r2 * 4 + Math.sin(t * 0.8 + i) * 0.2, d); z = lerp(z, -1.5 - r0 * 8, d);
          a = smt(t, start, start + 0.5) * (0.55 + 0.45 * Math.sin(t * (2 + r1 * 3) + i));
        }
        P.position.setXYZ(i, x, y, z); P.aAlpha.setX(i, a); P.aSize.setX(i, 0.03 + r2 * 0.05); }
      P.position.needsUpdate = P.aAlpha.needsUpdate = P.aSize.needsUpdate = true; }
    bloom.strength = 0.65 + 0.35 * sw * (1 - smt(t, T.city, T.sit)) + 0.35 * Math.exp(-Math.max(0, t - T.wake) * 3) * (t > T.wake ? 1 : 0);
    grade.uniforms.uT.value = t;
    grade.uniforms.uFade.value = smt(t, 0, 0.5) * (1 - smt(t, DURATION - 0.8, DURATION));
    camAt(t);
    composer.render();
  };
  return { duration: DURATION, render };
}
