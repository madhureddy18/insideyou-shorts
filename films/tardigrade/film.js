// "The toughest animal on Earth" — narrated (Gemini voice). A tardigrade in a macro moss world survives ice, heat,
// space, drying out, and 32 years frozen. Picture is cut to the narration's real line timings (audio/timing.json).
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const sm = k => k * k * (3 - 2 * k);
const smt = (t, a, b) => sm(cl((t - a) / (b - a)));
const ease = k => k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const back = k => { const c = 1.70158; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const noise1 = x => { const i = Math.floor(x), f = x - i; const u = f * f * (3 - 2 * f); return lerp(hash(i), hash(i + 1), u) * 2 - 1; };

export async function setup(THREE, { renderer, W, H }) {
  // ---------- timing from the real narration ----------
  let TM = null;
  try { TM = await (await fetch('./tardigrade/audio/timing.json', { cache: 'no-store' })).json(); } catch (e) {}
  if (!TM) { const est = [4.2, 4.6, 2.8, 6.4, 6.2, 3.4, 5.2, 5.0]; let s = 0.6; TM = { lines: est.map((d, i) => { const o = { start: s, dur: d }; s += d + 0.45; return o; }), total: s + 1.6 }; }
  const L = TM.lines.map(l => l.start); const LD = TM.lines.map(l => l.dur);
  const LE = i => L[i] + LD[i];
  const DURATION = TM.total;

  const font = new FontFace('Fredoka', 'url(./node_modules/@fontsource/fredoka/files/fredoka-latin-700-normal.woff2)', { weight: '700' });
  await font.load(); document.fonts.add(font);

  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; renderer.toneMappingExposure = 0.85;
  const bgCol = new THREE.Color(0x0d2a1c); scene.background = bgCol.clone();
  scene.fog = new THREE.FogExp2(0x0d2a1c, 0.07);
  const camera = new THREE.PerspectiveCamera(32, W / H, 0.02, 300);

  const hemi = new THREE.HemisphereLight(0xcfffd8, 0x1a2a10, 0.35); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff1d0, 1.1); sun.position.set(2, 5, 3); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -2, right: 2, top: 2, bottom: -2, near: 0.5, far: 15 }); sun.shadow.bias = -0.0006; scene.add(sun);
  const rim = new THREE.DirectionalLight(0x9fe8ff, 0.7); rim.position.set(-3, 2, -3); scene.add(rim);

  // ---------- the moss world ----------
  const world = new THREE.Group(); scene.add(world);
  const groundGeo = new THREE.PlaneGeometry(14, 14, 120, 120); groundGeo.rotateX(-Math.PI / 2);
  { const p = groundGeo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); const r = Math.hypot(x, z);
      p.setY(i, 0.08 * Math.sin(x * 1.7) * Math.cos(z * 1.3) + 0.05 * noise1(x * 3 + 7) * noise1(z * 3 + 1) - (r < 0.9 ? 0 : 0) ); } groundGeo.computeVertexNormals(); }
  const ground = new THREE.Mesh(groundGeo, new THREE.MeshStandardMaterial({ color: 0x3e6b2a, roughness: 0.85 })); ground.receiveShadow = true; world.add(ground);
  // the leaf our hero walks on: a big flat moss leaf
  const leafShape = new THREE.Shape(); leafShape.moveTo(0, -1.4); leafShape.bezierCurveTo(0.75, -0.9, 0.7, 0.8, 0, 1.6); leafShape.bezierCurveTo(-0.7, 0.8, -0.75, -0.9, 0, -1.4);
  const leafGeo = new THREE.ShapeGeometry(leafShape, 48); leafGeo.rotateX(-Math.PI / 2);
  { const p = leafGeo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, 0.12 * x * x + 0.02 * Math.sin(z * 4)); } leafGeo.computeVertexNormals(); }
  const leafMat = new THREE.MeshPhysicalMaterial({ color: 0x6fbf3a, roughness: 0.4, clearcoat: 0.6, clearcoatRoughness: 0.3, sheen: 0.6, sheenColor: new THREE.Color(0xcfff8a), side: THREE.DoubleSide });
  const leaf = new THREE.Mesh(leafGeo, leafMat); leaf.position.set(0, 0.12, 0); leaf.receiveShadow = true; world.add(leaf);
  // moss forest: instanced blades + sporophyte stalks
  const bladeGeo = new THREE.CapsuleGeometry(0.035, 0.5, 4, 8); bladeGeo.scale(1, 1, 0.35); bladeGeo.translate(0, 0.28, 0);
  const NB = 1400, blades = new THREE.InstancedMesh(bladeGeo, new THREE.MeshPhysicalMaterial({ roughness: 0.45, clearcoat: 0.4, sheen: 0.5, sheenColor: new THREE.Color(0xd9ff9e) }), NB);
  { const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), c = new THREE.Color(); let k = 0;
    for (let i = 0; k < NB && i < NB * 8; i++) { const a = hash(i * 1.3) * Math.PI * 2, r = 2.4 + Math.pow(hash(i * 2.1), 0.7) * 5.5;
      const x = Math.cos(a) * r, z = Math.sin(a) * r * 0.8 - 2.2; if (z > -1.3 && Math.abs(x) < 2.6) continue; if (z > 1.2) continue; const s = 0.6 + hash(i * 3.3) * 1.8 + (r > 3 ? 1.2 : 0);
      e.set((hash(i * 5.1) - 0.5) * 0.7, hash(i * 7.7) * 6.28, (hash(i * 9.9) - 0.5) * 0.7); q.setFromEuler(e);
      m.compose(V(x, 0, z), q, V(s, s, s)); blades.setMatrixAt(k, m); c.setHSL(0.24 + hash(i) * 0.08, 0.55 + hash(i + 1) * 0.25, 0.22 + hash(i + 2) * 0.22); blades.setColorAt(k, c); k++; } }
  blades.castShadow = true; blades.receiveShadow = true; world.add(blades);
  const stalks = new THREE.Group(); world.add(stalks);
  for (let i = 0; i < 14; i++) { const a = hash(i * 31) * 6.28, r = 2.2 + hash(i * 17) * 3; const h = 1.2 + hash(i * 13) * 1.6;
    const st = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.02, h, 8), new THREE.MeshStandardMaterial({ color: 0x9a6a2a, roughness: 0.5 })); st.position.set(Math.cos(a) * r, h / 2, -Math.abs(Math.sin(a)) * r * 0.7 - 1.6); st.rotation.z = (hash(i) - 0.5) * 0.3; stalks.add(st);
    const cap = new THREE.Mesh(new THREE.SphereGeometry(0.07, 16, 12), new THREE.MeshPhysicalMaterial({ color: 0xc98a2e, roughness: 0.35, clearcoat: 0.8 })); cap.scale.set(0.7, 1.4, 0.7); cap.position.set(0, h / 2 + 0.07, 0); st.add(cap); }
  // dew drops
  const dewMat = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.02, metalness: 0, transmission: 0, transparent: true, opacity: 0.28, clearcoat: 1, envMapIntensity: 2.2 });
  [[-0.9, 0.28, -0.6, 0.22], [1.1, 0.33, -1.4, 0.3], [-1.6, 0.42, -2.4, 0.4], [0.7, 0.18, 0.9, 0.12], [2.2, 0.6, -3.2, 0.55]].forEach(([x, y, z, r]) => { const d = new THREE.Mesh(new THREE.SphereGeometry(r, 40, 24), dewMat); d.scale.y = 0.86; d.position.set(x, y, z); world.add(d); });
  // floating spores (bokeh)
  const glowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'); const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.5, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const mkPts = (n, color, size, blend = THREE.AdditiveBlending) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    const p = new THREE.Points(g, new THREE.PointsMaterial({ map: glowTex, color, size, transparent: true, depthWrite: false, blending: blend, sizeAttenuation: true })); p.frustumCulled = false; return p; };
  const spores = mkPts(260, 0xe8ffc0, 0.05); world.add(spores);

  // ---------- the tardigrade ----------
  const skin = new THREE.MeshPhysicalMaterial({ color: 0xd99a72, roughness: 0.5, clearcoat: 0.35, clearcoatRoughness: 0.4, sheen: 0.5, sheenRoughness: 0.6, sheenColor: new THREE.Color(0xff9c80), emissive: 0x2a0e06, emissiveIntensity: 0.2, envMapIntensity: 0.45 });
  const clawM = new THREE.MeshStandardMaterial({ color: 0x2a1c14, roughness: 0.4 });
  const eyeM = new THREE.MeshStandardMaterial({ color: 0x08060a, roughness: 0.15 });
  const mkTardi = (scale = 1) => {
    const g = new THREE.Group(); const body = new THREE.Group(); g.add(body);
    const segs = []; const R = [0.13, 0.155, 0.16, 0.15, 0.125];   // head → tail
    R.forEach((r, i) => { const s = new THREE.Mesh(new THREE.SphereGeometry(r, 40, 28), skin); s.scale.set(1.05, 0.92, 1.12); s.position.set(0, r * 0.95, 0.2 - i * 0.135 + 0.07); s.castShadow = true; body.add(s); segs.push(s); });
    const snout = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.06, 0.07, 24), skin); snout.rotation.x = Math.PI / 2; snout.position.set(0, 0.12, 0.38); body.add(snout);
    const mouth = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.009, 10, 24), new THREE.MeshStandardMaterial({ color: 0x7a3a30, roughness: 0.5 })); mouth.position.set(0, 0.12, 0.415); body.add(mouth);
    const eyes = [-1, 1].map(s => { const e = new THREE.Mesh(new THREE.SphereGeometry(0.022, 16, 12), eyeM); e.position.set(s * 0.065, 0.19, 0.335); body.add(e);
      const gl = new THREE.Mesh(new THREE.SphereGeometry(0.007, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff })); gl.position.set(s * 0.06, 0.2, 0.355); body.add(gl); return [e, gl]; });
    const legs = [];
    for (let k = 0; k < 4; k++) for (const s of [-1, 1]) { const hip = new THREE.Group(); hip.position.set(s * 0.12, 0.08, 0.17 - k * 0.135 - (k === 3 ? 0.03 : 0)); hip.rotation.z = s * 0.35; body.add(hip);
      const leg = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 0.06, 6, 12), skin); leg.position.y = -0.05; hip.add(leg);
      for (let c = 0; c < 3; c++) { const claw = new THREE.Mesh(new THREE.ConeGeometry(0.006, 0.035, 6), clawM); claw.position.set((c - 1) * 0.014, -0.105, 0.01); claw.rotation.x = 0.9; hip.add(claw); }
      if (k === 3) hip.rotation.x = -0.9;
      legs.push({ hip, s, k }); }
    g.scale.setScalar(scale); g.userData = { body, segs, legs, eyes, snout };
    return g;
  };
  const tardi = mkTardi(1); world.add(tardi);
  const animTardi = (td, t, o) => {   // o: {walk, tun, wiggle, blink, wake}
    const { body, segs, legs, eyes } = td.userData; const tun = o.tun || 0, walk = o.walk || 0;
    legs.forEach(({ hip, s, k }) => { const ph = t * 7 + k * 1.6 + (s > 0 ? Math.PI : 0);
      hip.rotation.x = (k === 3 ? -0.9 : 0) + Math.sin(ph) * 0.55 * walk + (o.wiggle || 0) * Math.sin(t * 14 + k) * 0.4;
      hip.scale.setScalar(Math.max(0.001, 1 - tun)); });
    segs.forEach((sg, i) => { sg.position.y = sg.geometry.parameters.radius * 0.95 + Math.sin(t * 7 + i * 0.8) * 0.008 * walk; sg.position.x = Math.sin(t * 3.5 + i * 0.9) * 0.012 * walk;
      sg.scale.set(1.05 * (1 + tun * 0.15), 0.92 * (1 + tun * 0.25), 1.12 * (1 - tun * 0.45)); sg.position.z = (0.27 - i * 0.135) * (1 - tun * 0.55); });
    body.rotation.x = -tun * 0.5; body.position.y = tun * 0.03; body.rotation.z = Math.sin(t * 3.5) * 0.03 * walk;
    skin.color.setRGB(lerp(0.85, 0.5, tun), lerp(0.6, 0.36, tun), lerp(0.45, 0.22, tun)); skin.roughness = lerp(0.42, 0.85, tun); skin.clearcoat = lerp(0.45, 0, tun);
    const bl = o.blink ? 0.1 : 1; eyes.forEach(([e, gl]) => { e.scale.y = bl * (1 - tun * 0.9); gl.visible = bl > 0.5 && tun < 0.5; });
  };

  // ---------- ice ----------
  const iceMat = new THREE.MeshPhysicalMaterial({ color: 0xcdeeff, roughness: 0.08, metalness: 0, clearcoat: 1, transparent: true, opacity: 0.0, flatShading: true, envMapIntensity: 0.9, emissive: 0x2a6aa0, emissiveIntensity: 0.1 });
  const ice = new THREE.Mesh(new THREE.IcosahedronGeometry(0.5, 1), iceMat); ice.position.set(0, 0.32, 0); world.add(ice);
  const NC = 70, crystals = new THREE.InstancedMesh(new THREE.ConeGeometry(0.035, 0.4, 6), new THREE.MeshPhysicalMaterial({ color: 0xe0f6ff, roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.85, emissive: 0x6ab8ff, emissiveIntensity: 0.12, envMapIntensity: 0.9 }), NC);
  crystals.frustumCulled = false; world.add(crystals);
  const crystalSeed = Array.from({ length: NC }, (_, i) => { const a = hash(i * 3.7) * 6.28, r = 0.55 + hash(i * 1.9) * 1.6; return { x: Math.cos(a) * r, z: Math.sin(a) * r * 0.9, rx: (hash(i * 5) - 0.5) * 1.2, rz: (hash(i * 7) - 0.5) * 1.2, s: 0.6 + hash(i * 11) * 1.4, d: hash(i * 13) }; });
  const snow = mkPts(500, 0xdff3ff, 0.035); world.add(snow);
  // ---------- heat ----------
  const bubbles = mkPts(220, 0xffd2a0, 0.06); world.add(bubbles);
  // ---------- water drop + splash ----------
  const drop = new THREE.Mesh(new THREE.SphereGeometry(0.12, 40, 24), new THREE.MeshPhysicalMaterial({ color: 0xbfe6ff, roughness: 0.02, transparent: true, opacity: 0.55, clearcoat: 1, envMapIntensity: 3 }));
  drop.scale.set(1, 1.25, 1); world.add(drop);
  const splash = mkPts(140, 0xcfeeff, 0.05); world.add(splash);
  const puddle = new THREE.Mesh(new THREE.CircleGeometry(0.6, 48), new THREE.MeshPhysicalMaterial({ color: 0x9fd8ff, roughness: 0.03, transparent: true, opacity: 0, clearcoat: 1, envMapIntensity: 2.5 }));
  puddle.rotation.x = -Math.PI / 2; puddle.position.y = 0.135; world.add(puddle);

  // ---------- space set ----------
  const space = new THREE.Group(); space.position.set(0, 200, 0); scene.add(space);
  const stars = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ color: 0xffffff, size: 0.06, map: glowTex, transparent: true, depthWrite: false, fog: false }));
  { const n = 1500, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const u = hash(i * 1.1) * 2 - 1, th = hash(i * 2.3) * 6.28, r = 40; const s = Math.sqrt(1 - u * u);
      a[i * 3] = r * s * Math.cos(th); a[i * 3 + 1] = r * u; a[i * 3 + 2] = r * s * Math.sin(th); } stars.geometry.setAttribute('position', new THREE.BufferAttribute(a, 3)); }
  stars.frustumCulled = false; space.add(stars);
  const earthU = { uT: { value: 0 } };
  const earth = new THREE.Mesh(new THREE.SphereGeometry(14, 96, 64), new THREE.ShaderMaterial({ fog: false, uniforms: earthU,
    vertexShader: `varying vec3 vN; varying vec3 vP; void main(){ vN = normalize(normalMatrix*normal); vP = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uT; varying vec3 vN; varying vec3 vP;
      float h(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7)))*43758.5453); }
      float n(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
        return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
      float fbm(vec3 p){ float s=0., a=.5; for(int i=0;i<5;i++){ s+=a*n(p); p*=2.1; a*=.5; } return s; }
      void main(){ vec3 p = normalize(vP);
        float land = smoothstep(.52,.56, fbm(p*2.2+3.));
        vec3 col = mix(vec3(.03,.12,.38), vec3(.18,.34,.14), land);
        float c = smoothstep(.5,.75, fbm(p*3.5 + vec3(uT*.02,0.,0.)));
        col = mix(col, vec3(.95), c*.85);
        float l = clamp(dot(vN, normalize(vec3(.6,.5,.4))), 0., 1.);
        col *= .15 + 1.1*l;
        float rimv = pow(1.-abs(dot(vN, vec3(0,0,1))), 3.);
        col += vec3(.3,.6,1.)*rimv*.9;
        gl_FragColor = vec4(col,1.); }` }));
  earth.position.set(0, -16.5, -6); space.add(earth);
  const capsule = new THREE.Group(); space.add(capsule);
  { const m = new THREE.MeshStandardMaterial({ color: 0xa8acb6, metalness: 0.8, roughness: 0.35, envMapIntensity: 0.35 });
    const c1 = new THREE.Mesh(new THREE.SphereGeometry(0.55, 40, 24), m); capsule.add(c1);
    const c2 = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.62, 0.7, 40), new THREE.MeshStandardMaterial({ color: 0x8a6a3a, metalness: 0.6, roughness: 0.4 })); c2.position.y = -0.55; capsule.add(c2);
    const pan = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.02, 0.5), new THREE.MeshStandardMaterial({ color: 0x1a3a8a, metalness: 0.5, roughness: 0.3, emissive: 0x0a1a40 })); pan.position.y = -0.55; capsule.add(pan); }
  capsule.position.set(0.6, 0.2, -2.2); capsule.rotation.z = 0.3;
  const sunSp = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xfff3d0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); sunSp.scale.setScalar(6); sunSp.position.set(-5, 4, -12); space.add(sunSp);
  const spaceSun = new THREE.DirectionalLight(0xffffff, 1.4); spaceSun.position.set(-5, 4, 2); spaceSun.target = capsule; space.add(spaceSun); space.add(spaceSun.target);
  const flock = []; for (let i = 0; i < 9; i++) { const f = mkTardi(0.6); space.add(f); flock.push(f); }

  // ---------- post ----------
  const composer = new EffectComposer(renderer); composer.setSize(W, H);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.45, 0.5, 0.85); composer.addPass(bloom);
  const grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, uT: { value: 0 }, uCold: { value: 0 }, uHot: { value: 0 }, uFade: { value: 1 }, uFlash: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uT, uCold, uHot, uFade, uFlash; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
      void main(){ vec2 uv = vUv;
        uv.x += uHot * .004 * sin(uv.y*90. + uT*14.) ;  uv.y += uHot*.003*sin(uv.x*70. - uT*11.);   // heat shimmer
        vec4 c = texture2D(tDiffuse, uv);
        float l = dot(c.rgb, vec3(.299,.587,.114));
        c.rgb = mix(c.rgb, vec3(.5,.75,1.1)*l*.95, uCold*.7);
        c.rgb = mix(c.rgb, vec3(1.25,.6,.3)*l*1.05, uHot*.6);
        vec2 d = vUv-.5; d.x*=.5625; c.rgb *= mix(.6,1.,smoothstep(.72,.2,length(d)));
        c.rgb += (h(vUv*vec2(1080.,1920.)+fract(uT*7.))-.5)*.025;
        c.rgb = c.rgb*uFade + uFlash;
        gl_FragColor = c; }` });
  composer.addPass(grade); composer.addPass(new OutputPass());

  // ---------- camera rig ----------
  const tmp = new THREE.Vector3(), look = new THREE.Vector3();
  const tPos = new THREE.Vector3();
  const setCam = (p, l, fov) => { camera.position.copy(p); camera.lookAt(l); camera.fov = fov; camera.updateProjectionMatrix(); };

  // shot list in narration time. Each entry: [startTime, fn(t, k)] where k is 0..1 through the shot
  const S = [];
  const beat = (i, fn) => S.push([i]);

  const render = t => {
    earthU.uT.value = t; grade.uniforms.uT.value = t;
    // which line are we in? (line i owns [L[i]-0.3, L[i+1]-0.3))
    let li = 0; for (let i = 0; i < L.length; i++) if (t >= L[i] - 0.3) li = i;
    const kIn = i => cl((t - (L[i] - 0.3)) / ((i + 1 < L.length ? L[i + 1] - 0.3 : DURATION) - (L[i] - 0.3)));
    // defaults
    world.visible = true; space.visible = false;
    scene.background.copy(bgCol); scene.fog.color.copy(bgCol); scene.fog.density = 0.07;
    let walk = 0, tun = 0, wiggle = 0, iceA = 0, cryst = 0, cold = 0, hot = 0, snowA = 0, bubA = 0;
    tardi.position.set(0, 0.14, 0); tardi.rotation.set(0, 0, 0);
    const blink = [2.1, 5.3, 9.9, 15.2, 21.4, 27.1, 33.6, 39.8, 45.2].some(b => t > b && t < b + 0.13);
    drop.visible = false; puddle.material.opacity = 0;
    // ---- 0: hook — toughest animal, half a millimetre
    if (li === 0) { const k = kIn(0); walk = 1; tardi.position.z = lerp(-0.9, 0.05, k); tardi.rotation.y = 0.15 * Math.sin(t * 0.8);
      tPos.set(0.7 - k * 0.3, 0.5 - k * 0.12, 2.4 - k * 1.0); look.set(0, 0.22, tardi.position.z); setCam(tPos, look, 30 - k * 4); }
    // ---- 1: freeze
    if (li === 1) { const k = kIn(1); walk = 1 - smt(t, L[1], L[1] + 1.2); cold = smt(t, L[1] - 0.2, L[1] + 0.8); cryst = ease(smt(t, L[1], L[1] + 2.4)); iceA = smt(t, L[1] + 1.2, L[1] + 2.6); snowA = cold;
      tardi.position.z = 0.05; wiggle = (1 - iceA) * 0.4 * cold; if (t > LE(1) - 0.9) wiggle = 0.6 * smt(t, LE(1) - 0.9, LE(1) - 0.6);   // "...and it survives" → a little wiggle inside the ice
      const a = 0.9 - k * 1.4; tPos.set(Math.sin(a) * 2.0, 0.65 + k * 0.2, Math.cos(a) * 2.0); look.set(0, 0.25, 0); setCam(tPos, look, 30); }
    // ---- 2: heat
    if (li === 2) { const k = kIn(2); hot = smt(t, L[2] - 0.3, L[2] + 0.4); bubA = hot; iceA = 1 - smt(t, L[2] - 0.3, L[2] + 0.5); cryst = 1 - smt(t, L[2] - 0.3, L[2] + 0.6); wiggle = 0.3;
      tPos.set(-0.9 + k * 0.3, 0.45, 1.7 - k * 0.2); look.set(0, 0.2, 0); setCam(tPos, look, 28); }
    // ---- 3: space
    if (li === 3) { const k = kIn(3); world.visible = smt(t, L[3] - 0.3, L[3]) < 1; space.visible = !world.visible; scene.background.set(0x000000); scene.fog.density = 0;
      flock.forEach((f, i) => { const a = i / flock.length * 6.28 + t * 0.15; const r = 1.0 + hash(i) * 0.7;
        f.position.set(capsule.position.x + Math.cos(a) * r, capsule.position.y + Math.sin(a * 1.3) * 0.6, capsule.position.z + Math.sin(a) * r * 0.7);
        f.rotation.set(t * 0.4 + i, t * 0.3 + i * 2, t * 0.2); animTardi(f, t + i, { walk: 0.4, tun: 0 }); });
      capsule.rotation.y = t * 0.1;
      tPos.set(1.2 + Math.sin(k * 1.2) * 1.0, 0.9 + k * 0.3, 3.6 - k * 1.2).add(space.position); look.copy(capsule.position).add(space.position); look.y -= 0.9; setCam(tPos, look, 44 - k * 8); }
    // ---- 4: the tun
    if (li === 4) { const k = kIn(4); tun = ease(smt(t, L[4] + 1.6, LE(4) - 0.6)); walk = (1 - smt(t, L[4], L[4] + 1.0)) * 0.6;
      scene.background.set(0x2a2414); scene.fog.color.set(0x2a2414); leafMat.color.setRGB(lerp(0.44, 0.55, tun), lerp(0.75, 0.5, tun), lerp(0.23, 0.2, tun));
      tPos.set(0.85 - k * 0.2, 0.5, 1.7 - k * 0.3); look.set(0, 0.16, 0); setCam(tPos, look, 28 - k * 3); }
    else leafMat.color.set(0x6fbf3a);
    // ---- 5: one drop → wakes
    if (li === 5) { const k = kIn(5); const tHit = L[5] + 0.9; tun = 1 - ease(smt(t, tHit + 0.1, tHit + 1.3));
      drop.visible = t < tHit; drop.position.set(0, lerp(2.2, 0.3, Math.pow(cl((t - (L[5] - 0.3)) / (tHit - L[5] + 0.3)), 2)), 0.02);
      puddle.material.opacity = 0.45 * smt(t, tHit, tHit + 0.2) * (1 - smt(t, tHit + 1.5, tHit + 2.6));
      walk = smt(t, tHit + 1.3, tHit + 2.0) * 0.6;
      tPos.set(0.7, 0.38 + 0.2 * (1 - k), 1.6); look.set(0, 0.17 + 0.3 * (1 - smt(t, L[5], tHit)), 0); setCam(tPos, look, 28);
      grade.uniforms.uFlash.value = 0.12 * Math.exp(-Math.max(0, t - tHit) * 8) * (t > tHit ? 1 : 0); }
    else grade.uniforms.uFlash.value = 0;
    // ---- 6: frozen 1983 → woken 2015
    if (li === 6) { const k = kIn(6); const thaw = smt(t, LE(6) - 1.6, LE(6) - 0.4); cold = 1 - thaw; iceA = 1 - thaw; cryst = 0.6 * (1 - thaw); snowA = cold * 0.6; wiggle = thaw * 0.6;
      tPos.set(-0.7 + k * 1.2, 0.65, 1.9); look.set(0, 0.25, 0); setCam(tPos, look, 30); }
    // ---- 7: outro — it's in the moss outside your home
    if (li === 7) { const k = kIn(7); walk = 0.7; tardi.position.z = lerp(0.05, 0.35, k); tardi.rotation.y = lerp(0, -0.5, smt(t, L[7], L[7] + 1.5));
      const up = ease(smt(t, L[7] + 1.0, DURATION - 0.5)); tPos.set(0.6 + up * 0.6, 0.5 + up * 1.4, 2.0 + up * 1.4); look.set(0, 0.2 + up * 0.2, 0.2 - up * 0.6); setCam(tPos, look, 30 + up * 8); }
    animTardi(tardi, t, { walk, tun, wiggle, blink });
    // ice + crystals + particles
    iceMat.opacity = iceA * 0.55; ice.visible = iceA > 0.01; ice.scale.setScalar(0.6 + iceA * 0.4); ice.rotation.y = 0.3;
    { const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
      crystalSeed.forEach((c, i) => { const g = cl(cryst * 1.6 - c.d * 0.6); e.set(c.rx, 0, c.rz); q.setFromEuler(e); m.compose(V(c.x, 0.12, c.z), q, V(g * c.s, g * c.s, g * c.s)); crystals.setMatrixAt(i, m); });
      crystals.instanceMatrix.needsUpdate = true; crystals.visible = cryst > 0.01; }
    { const P = snow.geometry.attributes.position; for (let i = 0; i < 500; i++) { const y = ((hash(i * 3) * 3 - t * (0.15 + hash(i) * 0.2)) % 3 + 3) % 3; P.setXYZ(i, hash(i * 7) * 4 - 2 + Math.sin(t + i) * 0.1, y, hash(i * 11) * 3 - 1.8); }
      P.needsUpdate = true; snow.material.opacity = snowA; snow.visible = snowA > 0.01; }
    { const P = bubbles.geometry.attributes.position; for (let i = 0; i < 220; i++) { const y = ((hash(i * 5) * 2.5 + t * (0.3 + hash(i) * 0.5)) % 2.5); P.setXYZ(i, hash(i * 9) * 3 - 1.5 + Math.sin(t * 2 + i) * 0.05, y, hash(i * 13) * 2.4 - 1.6); }
      P.needsUpdate = true; bubbles.material.opacity = bubA * 0.8; bubbles.visible = bubA > 0.01; }
    { const P = spores.geometry.attributes.position; for (let i = 0; i < 260; i++) P.setXYZ(i, hash(i * 2) * 8 - 4 + Math.sin(t * 0.3 + i) * 0.2, 0.2 + hash(i * 4) * 2.5 + Math.sin(t * 0.5 + i * 2) * 0.1, hash(i * 6) * 7 - 5); P.needsUpdate = true; spores.material.opacity = 0.6 * (1 - cold) * (1 - hot); }
    { const tHit = L[5] + 0.9; const P = splash.geometry.attributes.position; const on = li === 5 && t > tHit && t < tHit + 1.0; splash.visible = on;
      if (on) { const u = t - tHit; for (let i = 0; i < 140; i++) { const a = hash(i) * 6.28, sp = 0.6 + hash(i * 3) * 0.9, up = 1.2 + hash(i * 5) * 1.4; P.setXYZ(i, Math.cos(a) * sp * u, 0.2 + up * u - 4.9 * u * u, Math.sin(a) * sp * u); } P.needsUpdate = true; splash.material.opacity = 1 - u; } }
    grade.uniforms.uCold.value = cold; grade.uniforms.uHot.value = hot;
    hemi.color.setRGB(lerp(0.81, 0.7, cold), lerp(1, 0.85, cold), lerp(0.85, 1, cold));
    sun.color.setRGB(1, lerp(0.95, 0.6, hot), lerp(0.82, 0.4, hot)); sun.intensity = 1.1 + hot * 0.8;
    bloom.strength = 0.4 + 0.12 * cold + 0.12 * hot + (li === 3 ? 0.1 : 0);
    grade.uniforms.uFade.value = smt(t, 0, 0.4) * (1 - smt(t, DURATION - 0.7, DURATION));
    composer.render();
  };

  // ---------- captions + number callouts (drawn over the picture) ----------
  const CAP = TM.lines.map(l => l.text || '');
  const chunks = [];
  CAP.forEach((txt, i) => { const words = txt.split(/\s+/).filter(Boolean); const total = words.reduce((s, w) => s + w.length + 1, 0); let acc = 0;
    for (let j = 0; j < words.length; j += 3) { const grp = words.slice(j, j + 3); const len = grp.reduce((s, w) => s + w.length + 1, 0);
      const a = L[i] + LD[i] * (acc / total), b = L[i] + LD[i] * ((acc + len) / total); acc += len; chunks.push({ a, b, text: grp.join(' ') }); } });
  const KEY = /^(toughest|half|millimetre|freeze|minus|seventy-two|survives|hundred|fifty|alive|space|three|thousand|tun|waits|drop|wakes|thirty-two|1983|2007|moss|home|now)/i;
  const CALL = [[0, '0.5 mm', '#ffffff'], [1, '−272°C', '#9fe0ff'], [2, '150°C', '#ffb067'], [3, 'SPACE · 2007', '#ffffff'], [4, 'TUN', '#ffd27a'], [6, '1983 → 2015', '#ffffff']];
  const hud = (x, t, w, h) => {
    const s = w / 1080; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round';
    // callout
    for (const [i, txt, col] of CALL) { const a = L[i] + (i === 3 ? 1.0 : 0.5), b = LE(i) + 0.15; if (t < a || t > b) continue;
      const k = back(cl((t - a) / 0.35)), out = 1 - smt(t, b - 0.25, b); let label = txt;
      if (i === 6) { const n = Math.round(lerp(1983, 2015, ease(smt(t, a + 0.6, b - 0.8)))); label = `1983 → ${n}`; }
      x.save(); x.translate(w / 2, h * 0.2); x.scale(k, k); x.globalAlpha = out; x.font = `700 ${132 * s}px Fredoka`;
      x.lineWidth = 18 * s; x.strokeStyle = 'rgba(0,0,0,.55)'; x.strokeText(label, 0, 0); x.fillStyle = col; x.fillText(label, 0, 0); x.restore(); }
    // captions
    const c = chunks.find(c => t >= c.a - 0.05 && t < c.b + 0.05); if (!c) return;
    const pop = back(cl((t - c.a + 0.05) / 0.18));
    x.save(); x.translate(w / 2, h * 0.7); x.scale(0.85 + 0.15 * pop, 0.85 + 0.15 * pop); x.font = `700 ${84 * s}px Fredoka`;
    const words = c.text.split(' '); const widths = words.map(wd => x.measureText(wd + ' ').width); let total = widths.reduce((a, b) => a + b, 0); let cx = -total / 2;
    words.forEach((wd, j) => { const mid = cx + widths[j] / 2 - x.measureText(' ').width / 2; x.lineWidth = 16 * s; x.strokeStyle = 'rgba(0,0,0,.8)'; x.strokeText(wd, mid, 0);
      x.fillStyle = KEY.test(wd.replace(/[^\w-]/g, '')) ? '#ffd84a' : '#ffffff'; x.fillText(wd, mid, 0); cx += widths[j]; });
    x.restore();
  };
  return { duration: DURATION, render, hud };
}
