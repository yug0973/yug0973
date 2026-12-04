// The one look every render shares: a dark studio, polished chrome with a
// thin-film rainbow at grazing angles, and the four-pointed star.
import * as THREE from "three";

export function makeRenderer(canvas, W, H, exposure = 0.85) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, alpha: true });
  r.setPixelRatio(window.devicePixelRatio || 1);
  r.setSize(W, H);   // sets the canvas's CSS size too, so it stays sharp at any pixel ratio
  r.toneMapping = THREE.ACESFilmicToneMapping;
  r.toneMappingExposure = exposure;
  return r;
}

function studio(warm = true, light = false) {
  const s = new THREE.Scene();
  s.background = new THREE.Color(0x000000);
  // a dome: dim sky, a hard bright horizon, dark ground. This is what makes metal read as chrome.
  s.add(new THREE.Mesh(new THREE.SphereGeometry(40, 64, 32), new THREE.ShaderMaterial({
    side: THREE.BackSide,
    vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec3 vP; void main(){ float y = vP.y;
      float band = exp(-pow((y-.02)/.035, 2.));
      vec3 c;
      if (${light ? "true" : "false"}) {   // a pale studio: bright sky, a dark horizon, grey ground
        float sky = mix(.7, 1.3, smoothstep(.0, .9, y));
        float ground = mix(.04, .22, smoothstep(-.9, -.05, y));
        float wide = exp(-pow((y-.03)/.09, 2.));
        c = vec3(y > 0. ? sky : ground) * (1. - .97 * max(band, .8 * wide));
      } else {
        float sky = mix(.10, .55, smoothstep(.0, .9, y));
        float ground = mix(.03, .09, smoothstep(-.9, -.05, y));
        c = vec3(y > 0. ? sky : ground) + vec3(band * 2.6);
      }
      c += vec3(.25,.85,1.) * exp(-pow((vP.x-.75)/.06,2.)) * .6 * step(-.2,y);
      c += vec3(1.,.35,.85) * exp(-pow((vP.x+.7)/.05,2.)) * .45 * step(-.3,y);
      gl_FragColor = vec4(c, 1.); }`,
  })));
  const panel = (w, h, color, k, pos) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(...pos); m.lookAt(0, 0, 0); s.add(m);
  };
  panel(14, 3, 0xffffff, 6, [0, 9, 2]);       // the long softbox above
  panel(1.2, 10, 0xffffff, 5, [-8, 1, 3]);    // a white strip, left
  panel(0.5, 10, 0x6ff3ff, 4, [7, 0, 4]);     // cyan strip, right
  panel(0.5, 10, 0xff5fd6, 3, [6, 0, -6]);    // magenta strip, behind
  panel(20, 1, 0xffffff, 1.2, [0, -6, 0]);    // a floor line
  if (warm) panel(3, 3, 0xffd38a, 1.1, [-4, 4, -8]);    // warm kicker
  return s;
}

export function studioEnv(renderer, warm = true, light = false) {
  return new THREE.PMREMGenerator(renderer).fromScene(studio(warm, light), 0.015).texture;
}

export function chromeMaterial(extra = {}) {
  return new THREE.MeshPhysicalMaterial({
    color: 0xffffff, metalness: 1, roughness: 0.04, envMapIntensity: 1.0,
    iridescence: 1, iridescenceIOR: 1.6, iridescenceThicknessRange: [220, 520],
    clearcoat: 1, clearcoatRoughness: 0.02, ...extra,
  });
}

// four needle points with concave sides (|x|^n + |y|^n = R^n, n < 1), inflated like a cushion
export function starGeometry(R = 2.05, depth = 0.5, nTheta = 720, nS = 90, n = 0.62) {
  const outline = (th) => R * Math.pow(Math.pow(Math.abs(Math.cos(th)), n) + Math.pow(Math.abs(Math.sin(th)), n), -1 / n);
  const pos = [], idx = [];
  for (const side of [1, -1]) {
    const base = pos.length / 3;
    for (let i = 0; i <= nTheta; i++) {
      const th = (i / nTheta) * Math.PI * 2, r = outline(th);
      for (let j = 0; j <= nS; j++) {
        const s = j / nS;
        const z = side * depth * Math.sqrt(Math.max(0, 1 - s * s)) * Math.pow(r / R, 0.75);
        pos.push(Math.cos(th) * r * s, Math.sin(th) * r * s, z);
      }
    }
    for (let i = 0; i < nTheta; i++) for (let j = 0; j < nS; j++) {
      const a = base + i * (nS + 1) + j, b = a + nS + 1;
      if (side > 0) idx.push(a, b, a + 1, b, b + 1, a + 1); else idx.push(a, a + 1, b, b, a + 1, b + 1);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

export function mulberry(a) {
  return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}

// far stars that twinkle with the loop's phase
export function starfield(scene, seed = 973, n = 900, spread = [60, 30], z = -20) {
  const rnd = mulberry(seed), p = [], seeds = [];
  for (let i = 0; i < n; i++) { p.push((rnd() - .5) * spread[0], (rnd() - .5) * spread[1], z - rnd() * 10); seeds.push(rnd()); }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute("seed", new THREE.Float32BufferAttribute(seeds, 1));
  const mat = new THREE.ShaderMaterial({
    uniforms: { uPhase: { value: 0 } }, transparent: true, depthWrite: false,
    vertexShader: `attribute float seed; varying float vA; uniform float uPhase;
      void main(){ gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.);
        float tw = .55+.45*sin(6.2831853*(uPhase*float(int(seed*3.)+1) + seed*7.));
        vA = mix(.15,1.,seed*seed)*tw; gl_PointSize = 1. + 1.8*seed*seed; }`,
    fragmentShader: `varying float vA; void main(){ float d = length(gl_PointCoord-.5); gl_FragColor = vec4(vec3(1.), vA*smoothstep(.5,.0,d)); }`,
  });
  scene.add(new THREE.Points(g, mat));
  return mat;
}
