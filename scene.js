/*
  The drawing at the top of the home page, made with three.js: a voice on the
  left, a small network in the middle, and an e-ink reader on the right. A bead
  runs along the wires from the voice to the reader, and the next few words of
  a note show up on its page.

  Positions are in scene units. The scene is about 17 units wide and 5 tall,
  with the voice's centre line at y = 0.
*/
import * as THREE from './vendor/three/three.module.min.js';

// The part of the scene every screen must show: 2.75 wide to 1 tall.
// scene.webp is a picture of exactly this frame, so the still picture and the
// live drawing line up. index.html uses the same numbers to place the captions.
const FRAME = { x: -0.14, y: 0.16, w: 17.4, h: 17.4 / 2.75 };

const TONE = { clay: '#D6906F', peach: '#E4AE85', sage: '#ABA588', ivory: '#F1E1D3', coal: '#5F524A' };
const THREAD = { clay: '#D9A48C', sage: '#B5B29B', ivory: '#F4ECE5', cable: '#CDC3BA' };
const ROD = { clay: '#C98D72', sage: '#B5B29B', ivory: '#E6D6C7' };

// The voice: one entry per rod, left to right.
// [x, top of rod, bottom of rod, rod colour, beads as [height, size, colour]]
const VOICE = [
  [-8.32, 0, 0, null, [[-0.05, 0.045, 'ivory']]],
  [-8.17, 0, 0, null, [[-0.05, 0.055, 'ivory']]],
  [-8.01, 0, 0, null, [[-0.04, 0.08, 'ivory']]],
  [-7.83, 0.1, -0.17, 'ivory', [[0.1, 0.07, 'ivory'], [-0.17, 0.07, 'ivory']]],
  [-7.63, 0.24, -0.3, 'ivory', [[0.24, 0.07, 'ivory'], [-0.015, 0.105, 'clay'], [-0.3, 0.065, 'ivory']]],
  [-7.4, 0.235, -0.29, 'ivory', [[0.235, 0.09, 'ivory'], [-0.015, 0.12, 'peach'], [-0.29, 0.085, 'ivory']]],
  [-7.13, 0.58, -0.515, 'ivory', [[0.58, 0.1, 'ivory'], [0.075, 0.145, 'clay'], [-0.515, 0.105, 'sage']]],
  [-6.89, 1.0, -0.81, 'sage', [[1.0, 0.1, 'ivory'], [0.45, 0.13, 'sage'], [-0.535, 0.115, 'sage'], [-0.81, 0.095, 'ivory']]],
  [-6.655, 0.67, -0.465, 'ivory', [[0.67, 0.105, 'ivory'], [0.025, 0.145, 'clay'], [-0.465, 0.095, 'ivory']]],
  [-6.385, 0.5, -0.76, 'ivory', [[0.5, 0.1, 'ivory'], [0.055, 0.15, 'clay'], [-0.76, 0.095, 'ivory']]],
  [-6.04, 1.925, -1.415, 'clay', [[1.925, 0.095, 'ivory'], [1.465, 0.13, 'sage'], [0.97, 0.18, 'clay'], [0.36, 0.225, 'clay'], [-0.49, 0.215, 'clay'], [-1.01, 0.095, 'clay'], [-1.415, 0.105, 'ivory']]],
  [-5.745, 1.6, -1.14, 'clay', [[1.6, 0.1, 'ivory'], [-0.215, 0.085, 'sage'], [-1.14, 0.105, 'ivory']]],
  [-5.495, 1.285, -0.86, 'ivory', [[1.285, 0.1, 'ivory'], [0, 0.175, 'clay'], [-0.86, 0.1, 'ivory']]],
  [-5.29, 0.825, -0.615, 'sage', [[0.825, 0.115, 'sage'], [-0.26, 0.11, 'sage'], [-0.615, 0.075, 'ivory']]],
  [-5.075, 0.555, -0.435, 'sage', [[0.555, 0.095, 'sage'], [-0.115, 0.11, 'sage'], [-0.435, 0.065, 'ivory']]],
  [-4.845, 0.34, -0.355, 'ivory', [[0.34, 0.08, 'ivory'], [0.025, 0.125, 'sage'], [-0.355, 0.065, 'ivory']]],
  [-4.585, 0.13, -0.175, 'ivory', [[0.13, 0.08, 'ivory'], [-0.175, 0.06, 'ivory']]],
  [-4.38, 0.54, -0.275, 'ivory', [[0.54, 0.085, 'ivory'], [0.1, 0.08, 'ivory'], [-0.275, 0.07, 'ivory']]],
  [-4.185, 0.315, -0.01, 'ivory', [[0.315, 0.095, 'sage'], [-0.01, 0.1, 'clay']]],
  [-3.97, 0, 0, null, [[0.17, 0.085, 'ivory'], [0.035, 0.04, 'sage']]]
];
const VOICE_END = { x: -3.78, y: 0.115, r: 0.085, tone: 'sage' };

// The network: four columns of beads, every bead wired to every bead in the next column.
const NODE = 0.275;
const LAYERS = [
  { x: -2.17, beads: [[1.83, 'ivory'], [0.79, 'ivory'], [-0.38, 'ivory'], [-1.45, 'clay']] },
  { x: -0.57, beads: [[2.4, 'clay'], [1.33, 'sage'], [0.2, 'clay'], [-1.03, 'sage'], [-1.95, 'ivory']] },
  { x: 1.1, beads: [[2.39, 'coal'], [1.32, 'ivory'], [0.22, 'coal'], [-0.92, 'ivory'], [-1.95, 'coal']] },
  { x: 2.67, beads: [[1.83, 'sage'], [0.76, 'clay'], [-0.38, 'sage'], [-1.45, 'coal']] }
];
const OUT = { x: 4.66, y: 0.13, r: 0.14, tone: 'ivory' };

// The reader is an Xteink X4 Pro on its side: 111 by 69 mm, with a 4.3 inch
// page of 800 by 480 dots, a round home key beside the page and its keys on
// the top edge.
const READER = { x: 6.6, y: 0.15, z: 0.3, turn: -0.4, w: 3.1, h: 1.93 };
// What gets said. A few words reach the page each time a bead arrives.
const NOTES = [
  'Remind me to call Nani at half past seven.',
  'Pick up fresh coriander and two lemons on the way home.',
  'Meeting moved to four thirty, send the deck before then.'
];
const WORDS_AT_A_TIME = 3;

// One pass from voice to page, in seconds.
const SPEAK = 1.15;   // the voice swells from left to right
const FIRST_HOP = 1.0;
const HOP = 0.42;     // one bead-to-bead step; there are six
const WRITE = 0.45;   // new words darken on the page
const CYCLE = 4.6;

const FOV = 12;       // a long lens, so the reader out at the edge is not skewed
const WALL = -0.34;   // how far behind the beads their shadows fall
// Undoes the camera's perspective, so a shadow sits straight behind its bead.
const LEAN = -WALL / (FRAME.h / 2 / Math.tan(FOV * Math.PI / 360));

const host = document.getElementById('scene');
if (host) start(host);

function start(host) {
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  } catch (e) {
    return; // no WebGL: the still picture stays
  }
  renderer.setClearColor(0x000000, 0);
  renderer.toneMapping = THREE.NeutralToneMapping;
  const canvas = renderer.domElement;
  canvas.setAttribute('aria-hidden', 'true');
  host.appendChild(canvas);

  const scene = new THREE.Scene();
  scene.environment = studio(renderer);
  const camera = new THREE.PerspectiveCamera(FOV, 2.75, 5, 200);

  const key = new THREE.DirectionalLight('#FFF3E8', 1.5);
  key.position.set(-3, 4.5, 8.4);
  scene.add(key);

  // Everything hangs off one group that turns a little with the pointer,
  // around the middle of the frame.
  const pivot = new THREE.Group();
  pivot.position.set(FRAME.x, FRAME.y, 0);
  scene.add(pivot);
  const world = new THREE.Group();
  world.position.set(-FRAME.x, -FRAME.y, 0);
  pivot.add(world);

  // ---- shared pieces ----
  const ballBig = new THREE.SphereGeometry(1, 48, 32);
  const ballSmall = new THREE.SphereGeometry(1, 28, 18);
  const glossy = (color) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.16, ior: 2, clearcoat: 1, clearcoatRoughness: 0.02 });
  const beadMat = {};
  Object.keys(TONE).forEach((k) => { beadMat[k] = glossy(TONE[k]); });
  const threadMat = {};
  Object.keys(THREAD).forEach((k) => { threadMat[k] = new THREE.MeshStandardMaterial({ color: THREAD[k], roughness: 0.5 }); });
  const rodMat = {};
  Object.keys(ROD).forEach((k) => { rodMat[k] = new THREE.MeshStandardMaterial({ color: ROD[k], roughness: 0.45 }); });

  const shadowGeo = new THREE.PlaneGeometry(1, 1);
  const shadowMat = new THREE.MeshBasicMaterial({ map: softDisc(), color: '#9A7461', transparent: true, opacity: 0.26, depthWrite: false, toneMapped: false });

  // A bead and the soft shadow it throws on the wall behind it.
  function bead(x, y, z, r, tone) {
    const mesh = new THREE.Mesh(r > 0.12 ? ballBig : ballSmall, beadMat[tone]);
    const shadow = new THREE.Mesh(shadowGeo, shadowMat);
    shadow.renderOrder = -1;
    world.add(shadow, mesh);
    const b = { mesh, shadow, x, y, z, r };
    put(b, y, 1);
    return b;
  }
  function put(b, y, grow) {
    const r = b.r * grow;
    b.mesh.position.set(b.x, y, b.z);
    b.mesh.scale.setScalar(r);
    b.shadow.position.set(b.x + (b.x - FRAME.x) * LEAN + 0.015, y + (y - FRAME.y) * LEAN - r * 0.45 - 0.06, WALL);
    b.shadow.scale.setScalar(r * 5 + 0.16);
  }

  // A wire from a to b: level where it leaves and arrives, with a small bow
  // toward or away from the viewer so crossing wires pass over each other.
  const spools = { clay: [], sage: [], ivory: [], cable: [] };
  function thread(a, b, tone, bend, bow, wide) {
    const dx = b.x - a.x;
    const curve = new THREE.CubicBezierCurve3(
      new THREE.Vector3(a.x, a.y, a.z || 0),
      new THREE.Vector3(a.x + dx * bend, a.y, bow),
      new THREE.Vector3(b.x - dx * bend, b.y, bow),
      new THREE.Vector3(b.x, b.y, b.z || 0)
    );
    spools[tone].push(new THREE.TubeGeometry(curve, 40, wide || 0.0125, 6));
    return curve;
  }

  // ---- the voice ----
  const rodGeo = new THREE.CylinderGeometry(0.016, 0.016, 1, 10);
  const voice = VOICE.map(([x, top, bottom, rodTone, beads]) => {
    const col = { top, bottom, rod: null, beads: beads.map(([y, r, tone]) => Object.assign(bead(x, y, 0, r, tone), { y0: y })) };
    if (rodTone) {
      col.rod = new THREE.Mesh(rodGeo, rodMat[rodTone]);
      col.rod.position.x = x;
      world.add(col.rod);
    }
    return col;
  });
  function swell(col, a) {
    if (col.rod) {
      col.rod.scale.y = (col.top - col.bottom) * a;
      col.rod.position.y = ((col.top + col.bottom) / 2) * a;
    }
    col.beads.forEach((b) => put(b, b.y0 * a, 1));
  }
  voice.forEach((col) => swell(col, 1));
  const voiceEnd = bead(VOICE_END.x, VOICE_END.y, 0, VOICE_END.r, VOICE_END.tone);

  // ---- the network ----
  const layers = LAYERS.map((layer) => layer.beads.map(([y, tone]) => Object.assign(bead(layer.x, y, 0, NODE, tone), { tone, hit: -9 })));
  const out = Object.assign(bead(OUT.x, OUT.y, 0, OUT.r, OUT.tone), { hit: -9 });
  voiceEnd.hit = -9;

  // hops[0][a]: voice to first column. hops[1..3][from][to]: between columns.
  // hops[4][d]: last column to the small bead. hops[5]: on to the reader.
  const hops = [];
  let n = 0;
  const spool = { clay: 'clay', peach: 'clay', sage: 'sage', coal: 'sage', ivory: 'ivory' };
  const pick = (a, b) => { n += 1; return spool[n % 2 ? a.tone : b.tone]; };
  const bow = () => (((n * 7) % 9) - 4) * 0.035;
  hops[0] = layers[0].map((b, i) => thread(voiceEnd, b, ['ivory', 'clay', 'sage', 'clay'][i], 0.5, bow()));
  for (let i = 0; i < 3; i += 1) {
    hops[i + 1] = layers[i].map((a) => layers[i + 1].map((b) => thread(a, b, pick(a, b), 0.36, bow())));
  }
  hops[4] = layers[3].map((a, i) => thread(a, out, ['sage', 'clay', 'sage', 'clay'][i], 0.5, bow()));

  // ---- the reader ----
  const reader = new THREE.Group();
  reader.position.set(READER.x, READER.y, READER.z);
  reader.rotation.set(0.04, READER.turn, 0);
  world.add(reader);

  // A thin black slab. It takes most of its light from the lamp, not the
  // room, so the edge turned away from the window falls into shade.
  const shellGeo = new THREE.ExtrudeGeometry(roundedRect(READER.w - 0.08, READER.h - 0.08, 0.14), { depth: 0.09, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.04, bevelSegments: 6, curveSegments: 16 });
  shellGeo.center();
  reader.add(new THREE.Mesh(shellGeo, new THREE.MeshPhysicalMaterial({ color: '#2E2926', roughness: 0.42, clearcoat: 0.6, clearcoatRoughness: 0.3, envMapIntensity: 0.7 })));
  const face = 0.085 + 0.002; // the front of the slab: half its depth plus the bevel

  // The page is 93.6 mm of the reader's 111, five wide to three tall, and sits
  // to the left to leave room for the home key.
  const pageW = READER.w * 0.843;
  const pageH = pageW * 0.6;
  const paper = document.createElement('canvas');
  paper.width = 800;
  paper.height = 480;
  const ink = paper.getContext('2d');
  const paperTex = new THREE.CanvasTexture(paper);
  paperTex.colorSpace = THREE.SRGBColorSpace;
  paperTex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const page = new THREE.Mesh(new THREE.PlaneGeometry(pageW, pageH), new THREE.MeshBasicMaterial({ map: paperTex, toneMapped: false }));
  page.position.set(-0.093, 0, face + 0.002);
  reader.add(page);

  // The round home key beside the page, and the page and power keys on top.
  const keys = new THREE.MeshStandardMaterial({ color: '#544B45', roughness: 0.5, envMapIntensity: 0.7 });
  const home = new THREE.Mesh(new THREE.RingGeometry(0.064, 0.086, 40), keys);
  home.position.set(READER.w / 2 - 0.168, 0, face + 0.001);
  reader.add(home);
  [[0.42, 0.26], [0.8, 0.26], [-1.05, 0.14]].forEach(([x, long]) => {
    const key = new THREE.Mesh(new THREE.CapsuleGeometry(0.022, long, 4, 10), keys);
    key.rotation.z = Math.PI / 2;
    key.position.set(x, READER.h / 2 + 0.012, 0);
    reader.add(key);
  });

  const readerShadow = new THREE.Mesh(shadowGeo, new THREE.MeshBasicMaterial({ map: softSlab(), color: '#86685A', transparent: true, opacity: 0.4, depthWrite: false, toneMapped: false }));
  readerShadow.renderOrder = -1;
  readerShadow.position.set(READER.x + (READER.x - FRAME.x) * LEAN + 0.06, READER.y - 0.24, WALL);
  readerShadow.scale.set(READER.w * 1.95, READER.h * 2.2, 1);
  world.add(readerShadow);

  // The last wire runs from the small bead into the reader's left edge.
  scene.updateMatrixWorld(true);
  const plug = world.worldToLocal(reader.localToWorld(new THREE.Vector3(-READER.w / 2 - 0.05, OUT.y - READER.y, 0)));
  hops[5] = thread(out, plug, 'cable', 0.3, 0, 0.024);

  const wireShadow = new THREE.MeshBasicMaterial({ color: '#9A7461', transparent: true, opacity: 0.1, depthWrite: false, toneMapped: false });
  Object.keys(spools).forEach((tone) => {
    const wires = fuse(spools[tone]);
    world.add(new THREE.Mesh(wires, threadMat[tone]));
    const flat = new THREE.Mesh(wires, wireShadow);
    flat.renderOrder = -2;
    flat.scale.set(1 + LEAN, 1 + LEAN, 0.001);
    flat.position.set(-FRAME.x * LEAN + 0.01, -FRAME.y * LEAN - 0.04, WALL);
    world.add(flat);
  });

  // ---- the page ----
  // The reader's Notes screen as the firmware draws it: the date and battery
  // on top, the note, and the four tabs. The last `fresh` words of the note
  // are drawn at `strength` (0 to 1) while they darken.
  const sans = '"Helvetica Neue", Helvetica, Arial, sans-serif';
  const PAPER = '#E6E3DD';
  const INK = '#1F1D1B';
  function drawPage(text, fresh, strength, flash) {
    const w = paper.width;
    ink.globalAlpha = 1;
    ink.fillStyle = flash === 'dark' ? '#2A2725' : PAPER;
    ink.fillRect(0, 0, w, paper.height);
    if (!flash) {
      ink.fillStyle = INK;
      ink.font = '500 22px ' + sans;
      ink.textAlign = 'left';
      ink.fillText('Mon, Dec 7', 28, 36);
      ink.textAlign = 'right';
      ink.fillText('4:15 PM     80%', w - 28, 36);
      ink.fillRect(28, 50, w - 56, 2);

      ink.fillRect(0, 410, w, 2);
      ink.font = '500 26px ' + sans;
      ink.textAlign = 'center';
      ['Notes', 'Tasks', 'Timer', 'Menu'].forEach((tab, i) => {
        const x = i * 200;
        if (i === 0) {
          roundedBox(ink, x + 8, 420, 184, 52, 10);
          ink.fill();
          ink.fillStyle = PAPER;
        } else if (i > 1) {
          ink.fillRect(x, 430, 2, 32);
        }
        ink.fillText(tab, x + 100, 455);
        ink.fillStyle = INK;
      });

      // the note, wrapped to the page, with the cursor after its last word
      ink.font = '500 46px ' + sans;
      ink.textAlign = 'left';
      const words = text ? text.split(' ') : [];
      const gap = ink.measureText(' ').width;
      let x = 28;
      let y = 112;
      words.forEach((word, i) => {
        const wide = ink.measureText(word).width;
        if (x > 28 && x + wide > w - 28) {
          x = 28;
          y += 60;
        }
        ink.globalAlpha = i >= words.length - fresh ? strength : 1;
        ink.fillText(word, x, y);
        x += wide + gap;
      });
      ink.globalAlpha = 1;
      ink.fillRect(words.length ? x - gap + 4 : 28, y - 40, 3, 50);
    }
    paperTex.needsUpdate = true;
  }

  const count = (i) => NOTES[i].split(' ').length;
  let note = 0;          // which note is on the page
  let shown = count(0);  // how many of its words: the page starts full, like the still picture
  let fresh = 0;         // how many of those came with the last bead
  let wipeAt = -9;       // when the page last cleared itself
  let writeAt = -9;      // when the newest words started to darken
  let pageBusy = false;
  const said = () => NOTES[note].split(' ').slice(0, shown).join(' ');
  drawPage(said(), 0, 1, null);

  // What the page will hold once the next bead lands: which note, how many of
  // its words, and how many of those are new. A full page starts the next note.
  function coming() {
    const full = shown >= count(note);
    const n = full ? (note + 1) % NOTES.length : note;
    const have = full ? 0 : shown;
    const left = count(n) - have;
    let more = Math.min(WORDS_AT_A_TIME, left);
    if (left - more === 1) more += 1; // never leave one word for a bead of its own
    return { note: n, shown: have + more, fresh: more, wipe: full };
  }
  const upTo = (c) => NOTES[c.note].split(' ').slice(0, c.shown).join(' ');

  // A bead has reached the reader: the next few words show up. A page with a
  // whole note on it first clears to black, then to blank, as e-ink does.
  function arrive(t) {
    const c = coming();
    if (c.wipe) wipeAt = t;
    writeAt = c.wipe ? t + 0.34 : t;
    note = c.note;
    shown = c.shown;
    fresh = c.fresh;
    pageBusy = true;
  }
  function tickPage(t) {
    if (!pageBusy) return;
    const wipe = t - wipeAt;
    if (wipe < 0.16) { drawPage('', 0, 1, 'dark'); return; }
    if (wipe < 0.34) { drawPage('', 0, 1, null); return; }
    const part = Math.min(1, Math.max(0, (t - writeAt) / WRITE));
    drawPage(said(), fresh, 0.12 + 0.88 * ease(part), null);
    if (part >= 1) pageBusy = false;
  }

  // ---- the beads that travel ----
  const runners = [0, 1, 2].map(() => {
    const m = new THREE.Mesh(ballSmall, glossy('#D2603A'));
    m.visible = false;
    world.add(m);
    return m;
  });
  const spot = new THREE.Vector3();
  let routes = [];
  let pass = -1;
  let done = -1; // the last hop of this pass that has landed
  let asked = 0; // passes started by a tap

  function plan(k) {
    const rnd = mulberry(k * 7919 + 11);
    const any = (len) => Math.floor(rnd() * len);
    const firsts = [0, 1, 2, 3].sort(() => rnd() - 0.5);
    const lasts = [0, 1, 2, 3].sort(() => rnd() - 0.5);
    routes = [0, 1, 2].map((i) => [firsts[i], any(5), any(5), lasts[i]]);
  }
  function wire(hop, route) {
    if (hop === 0) return hops[0][route[0]];
    if (hop === 4) return hops[4][route[3]];
    if (hop === 5) return hops[5];
    return hops[hop][route[hop - 1]][route[hop]];
  }
  function land(hop, t) {
    if (hop === 4) out.hit = t;
    else if (hop === 5) arrive(t);
    else routes.forEach((route) => { layers[hop][route[hop]].hit = t; });
    if (hop === 0) tell('transcribe');
    if (hop === 4) tell('send', upTo(coming()));
    if (hop === 5) tell('read', said());
  }

  // ---- one frame ----
  let t = 0;
  let startAt = 0.7; // the first pass begins a moment after the drawing appears
  let aimX = 0;
  let aimY = 0;

  function frame(dt) {
    t += dt;
    const since = t - startAt;
    const k = since < 0 ? -1 : Math.floor(since / CYCLE);
    const tc = since < 0 ? -1 : since - k * CYCLE;
    if (k !== pass) {
      pass = k;
      done = -1;
      if (k >= 0) { plan(k + asked * 31); voiceEnd.hit = -9; tell('speak'); }
    }

    // the voice: a slow breath all the time, and a swell that crosses it as a pass begins
    const front = tc >= 0 && tc < SPEAK ? -0.2 + 1.4 * (tc / SPEAK) : -9;
    voice.forEach((col, i) => {
      const u = i / (voice.length - 1);
      const breath = 0.045 * Math.sin(t * 1.5 + i * 0.8) + 0.025 * Math.sin(t * 2.7 + i * 1.9);
      const d = (u - front) / 0.17;
      swell(col, 1 + breath + 0.3 * Math.exp(-d * d));
    });
    if (tc >= SPEAK - 0.12 && voiceEnd.hit < 0 && k >= 0) voiceEnd.hit = t;

    // the travelling beads
    const hop = tc < FIRST_HOP ? -1 : Math.floor((tc - FIRST_HOP) / HOP);
    const u = tc < FIRST_HOP ? 0 : (tc - FIRST_HOP) / HOP - hop;
    while (done < Math.min(hop - 1, 5)) { done += 1; land(done, t); }
    runners.forEach((m, i) => {
      const on = hop >= 0 && hop <= 5 && (hop < 5 || i === 0);
      m.visible = on;
      if (!on) return;
      wire(hop, routes[i]).getPoint(ease(u), spot);
      m.position.copy(spot);
      m.position.z += 0.02;
      m.scale.setScalar(0.074 * Math.min(1, u * 6, (1 - u) * 6 + 0.35));
    });

    // a bead swells for a moment when it is reached
    const kick = (b) => {
      const s = (t - b.hit) / 0.5;
      put(b, b.y, s > 0 && s < 1 ? 1 + 0.17 * Math.sin(Math.PI * s) * (1 - s * 0.5) : 1);
    };
    layers.forEach((layer) => layer.forEach(kick));
    kick(out);
    kick(voiceEnd);

    tickPage(t);

    pivot.rotation.y += (aimX * 0.075 - pivot.rotation.y) * 0.05;
    pivot.rotation.x += (aimY * 0.04 - pivot.rotation.x) * 0.05;
    renderer.render(scene, camera);
  }

  // ---- size, and when to run ----
  function fit() {
    const w = host.clientWidth;
    const h = host.clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(w, h, false);
    const tall = Math.max(FRAME.h, FRAME.w / (w / h));
    camera.aspect = w / h;
    camera.position.set(FRAME.x, FRAME.y, tall / 2 / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)));
    camera.updateProjectionMatrix();
  }

  let seen = true;
  let raf = 0;
  let last = 0;
  function loop(now) {
    raf = 0;
    frame(Math.min(0.1, last ? (now - last) / 1000 : 0));
    last = now;
    go();
  }
  function go() {
    if (still || raf || !seen || document.hidden) return;
    raf = requestAnimationFrame(loop);
  }
  function stop() {
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
    last = 0;
  }

  new ResizeObserver(() => { fit(); if (still || !raf) renderer.render(scene, camera); }).observe(host);
  new IntersectionObserver((entries) => {
    seen = entries[0].isIntersecting;
    if (seen) go(); else stop();
  }).observe(host);
  document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); else go(); });

  if (!still && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    window.addEventListener('pointermove', (e) => {
      const box = host.getBoundingClientRect();
      aimX = clamp((e.clientX - box.left - box.width / 2) / (window.innerWidth / 2));
      aimY = clamp((e.clientY - box.top - box.height / 2) / (window.innerHeight / 2));
    }, { passive: true });
  }
  // The page asks for a pass when someone taps a sound or an example note.
  window.addEventListener('bolovaat:say', () => {
    if (still) return;
    startAt = t;
    asked += 1;
    pass = -2;
  });

  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); stop(); host.classList.remove('is-live'); });
  canvas.addEventListener('webglcontextrestored', () => { host.classList.add('is-live'); go(); });

  fit();
  renderer.render(scene, camera);
  host.classList.add('is-live');
  go();
}

/* ---- helpers ---- */

// Tells the page where the note is, so the labels in index.html can follow it:
// 'speak' as a pass begins, 'transcribe' when it reaches the network, 'send'
// as it leaves for the reader (with the note so far, which is what the app
// sends) and 'read' once the reader has it.
function tell(stage, text) {
  window.dispatchEvent(new CustomEvent('bolovaat:stage', { detail: { stage, text: text || '' } }));
}

// The room the beads reflect: a dim room in front, a pale wall behind, a
// two-pane window up and to the left, a little light from the right and a
// warm bounce from below.
function studio(renderer) {
  const room = new THREE.Scene();
  const lit = (r, g, b) => new THREE.MeshBasicMaterial({ color: new THREE.Color(r, g, b), side: THREE.DoubleSide });
  room.add(new THREE.Mesh(new THREE.SphereGeometry(40, 32, 16), lit(0.34, 0.3, 0.27)));
  // the pale wall the beads hang in front of, which is what lights their edges
  const backdrop = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), lit(0.9, 0.81, 0.75));
  backdrop.position.z = -12;
  room.add(backdrop);
  const lamp = (w, h, x, y, z, power, warm) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), lit(power, power * (warm ? 0.9 : 0.98), power * (warm ? 0.8 : 0.95)));
    m.position.set(x, y, z);
    return m;
  };
  const windowFrame = new THREE.Group();
  windowFrame.position.set(-17, 22, 10);
  windowFrame.lookAt(0, 0, 0);
  windowFrame.add(lamp(11, 15, -6.2, 0, 0, 6), lamp(11, 15, 6.2, 0, 0, 6));
  room.add(windowFrame);
  const fill = lamp(12, 22, 27, 3, 9, 0.6);
  fill.lookAt(0, 0, 0);
  const bounce = lamp(34, 10, 4, -26, 8, 1.3, true);
  bounce.lookAt(0, 0, 0);
  room.add(fill, bounce);
  const pmrem = new THREE.PMREMGenerator(renderer);
  const map = pmrem.fromScene(room, 0.015).texture;
  pmrem.dispose();
  room.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } });
  return map;
}

// A round shadow that fades out toward its edge.
function softDisc() {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d');
  const fade = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  [[0, 0.62], [0.25, 0.5], [0.5, 0.27], [0.75, 0.08], [1, 0]].forEach(([at, a]) => fade.addColorStop(at, 'rgba(0,0,0,' + a + ')'));
  g.fillStyle = fade;
  g.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}

// The reader's shadow: a blurred slab, a little heavier along the bottom.
function softSlab() {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const g = c.getContext('2d');
  // Draw the slab off-canvas and keep only its blur.
  g.shadowColor = 'rgba(0,0,0,0.85)';
  g.shadowBlur = 30;
  g.shadowOffsetX = 600;
  g.fillRect(64 - 600, 76, 128, 104);
  g.shadowBlur = 16;
  g.fillRect(70 - 600, 150, 116, 30);
  return new THREE.CanvasTexture(c);
}

// A box with round corners, as a path on a 2D canvas.
function roundedBox(g, x, y, w, h, r) {
  g.beginPath();
  g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r);
  g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r);
  g.arcTo(x, y, x + w, y, r);
  g.closePath();
}

// Joins tube shapes into one, so each colour of wire is a single draw.
function fuse(parts) {
  let points = 0;
  let corners = 0;
  parts.forEach((g) => { points += g.attributes.position.count; corners += g.index.count; });
  const position = new Float32Array(points * 3);
  const normal = new Float32Array(points * 3);
  const index = new Uint32Array(corners);
  let p = 0;
  let c = 0;
  parts.forEach((g) => {
    position.set(g.attributes.position.array, p * 3);
    normal.set(g.attributes.normal.array, p * 3);
    const from = g.index.array;
    for (let i = 0; i < from.length; i += 1) index[c + i] = from[i] + p;
    p += g.attributes.position.count;
    c += from.length;
    g.dispose();
  });
  const all = new THREE.BufferGeometry();
  all.setAttribute('position', new THREE.BufferAttribute(position, 3));
  all.setAttribute('normal', new THREE.BufferAttribute(normal, 3));
  all.setIndex(new THREE.BufferAttribute(index, 1));
  return all;
}

function roundedRect(w, h, r) {
  const x = -w / 2;
  const y = -h / 2;
  const s = new THREE.Shape();
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0, false);
  s.lineTo(x + w, y + h - r);
  s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2, false);
  s.lineTo(x + r, y + h);
  s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI, false);
  s.lineTo(x, y + r);
  s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5, false);
  return s;
}

function ease(u) { return u * u * (3 - 2 * u); }
function clamp(v) { return Math.max(-1, Math.min(1, v)); }
function mulberry(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let x = Math.imul(a ^ (a >>> 15), 1 | a);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}
