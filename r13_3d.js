(function () {
  const stage = document.getElementById('stage'), labelsEl = document.getElementById('labels');
  if (!window.THREE || !THREE.OrbitControls) { document.getElementById('fallback').style.display = 'block'; return; }
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  stage.insertBefore(renderer.domElement, labelsEl);
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0xe9ece6);
  const camera = new THREE.PerspectiveCamera(32, 2, 0.5, 3000);
  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.maxPolarAngle = Math.PI / 2 - 0.02;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8d958c, 0.7));
  const sun = new THREE.DirectionalLight(0xffffff, 0.55); sun.position.set(-80, 120, 160); scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffffff, 0.35); fill.position.set(90, 60, -140); scene.add(fill);
  const P = (x, y, h) => new THREE.Vector3(x, h, -y);            // x ida, y põhi, h kõrgus
  const lam = (c, o) => new THREE.MeshLambertMaterial(Object.assign({ color: c, side: THREE.DoubleSide }, o || {}));
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), lam(0x9fae93));
  ground.rotation.x = -Math.PI / 2; ground.position.y = -0.03; scene.add(ground);
  let grp = null, labels = [];
  const state = { key: 'V1', view: 'iso' };
  const fmt = v => v.toFixed(2).replace('.', ',');
  function line(pts, color, dashed) {
    const m = dashed ? new THREE.LineDashedMaterial({ color: color, dashSize: 1.2, gapSize: 0.8 }) : new THREE.LineBasicMaterial({ color: color });
    const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), m); if (dashed) l.computeLineDistances(); return l;
  }
  function mesh(tris, mat) {
    const a = []; tris.forEach(p => a.push(p.x, p.y, p.z));
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); g.computeVertexNormals();
    return new THREE.Mesh(g, mat);
  }
  function boxMesh(x0, x1, y0, y1, z0, z1, mat) {
    const g = new THREE.BoxGeometry(x1 - x0, z1 - z0, y1 - y0); const m = new THREE.Mesh(g, mat);
    m.position.set((x0 + x1) / 2, (z0 + z1) / 2, -(y0 + y1) / 2); return m;
  }
  function addLabel(text, pos) {
    const el = document.createElement('div'); el.textContent = text;
    el.style.cssText = 'position:absolute;transform:translate(-50%,-100%);white-space:nowrap;padding:1px 6px;border-radius:4px;background:var(--surface);border:1px solid var(--line);color:var(--ink);font-family:var(--f-mono);font-size:11px';
    labelsEl.appendChild(el); labels.push({ el: el, pos: pos });
  }
  function volume(G, o, wallMat, roofMat) {
    const dx = o.ridge === 'x';
    const u0 = dx ? o.x0 : o.y0, u1 = dx ? o.x1 : o.y1, v0 = dx ? o.y0 : o.x0, v1 = dx ? o.y1 : o.x1, vm = (v0 + v1) / 2;
    const Q = (u, v, h) => dx ? P(u, v, h) : P(v, u, h);
    const run = (v1 - v0) / 2;
    let ua = o.roof === 'hip' ? u0 + run : u0, ub = o.roof === 'hip' ? u1 - run : u1;
    if (ua > ub) ua = ub = (u0 + u1) / 2;
    const B = [Q(u0, v0, 0), Q(u1, v0, 0), Q(u1, v1, 0), Q(u0, v1, 0)];
    const E = [Q(u0, v0, o.e), Q(u1, v0, o.e), Q(u1, v1, o.e), Q(u0, v1, o.e)];
    const R0 = Q(ua, vm, o.r), R1 = Q(ub, vm, o.r);
    const w = [], r = [];
    [[0, 1], [1, 2], [2, 3], [3, 0]].forEach(s => { w.push(B[s[0]], B[s[1]], E[s[1]], B[s[0]], E[s[1]], E[s[0]]); });
    (o.roof === 'hip' ? r : w).push(E[3], E[0], R0, E[1], E[2], R1);
    r.push(E[0], E[1], R1, E[0], R1, R0, E[2], E[3], R0, E[2], R0, R1);
    G.add(mesh(w, wallMat)); G.add(mesh(r, roofMat));
    const ink = 0x1d2530;
    G.add(line([B[0], B[1], B[2], B[3], B[0]], ink)); G.add(line([E[0], E[1], E[2], E[3], E[0]], ink));
    for (let i = 0; i < 4; i++) G.add(line([B[i], E[i]], ink));
    G.add(line([R0, R1], ink)); G.add(line([E[0], R0, E[3]], ink)); G.add(line([E[1], R1, E[2]], ink));
    for (let k = 1; k < o.floors; k++) { const L = DATA.ffl0 + k * DATA.fh; G.add(line([Q(u0, v0, L), Q(u1, v0, L), Q(u1, v1, L), Q(u0, v1, L), Q(u0, v0, L)], 0x6f747a)); }
  }
  function build() {
    if (grp) scene.remove(grp);
    labels.forEach(l => l.el.remove()); labels = [];
    grp = new THREE.Group(); scene.add(grp);
    const V = DATA.variants[state.key], pal = V.pal;
    // hoonestusala, vaatekoridor 3, kelder, valitsejamaja
    grp.add(line([P(0, 0, .05), P(65, 0, .05), P(65, 18, .05), P(0, 18, .05), P(0, 0, .05)], 0x55606c, true));
    grp.add(line([P(DATA.c3(-25), -25, .08), P(DATA.c3(40), 40, .08)], 0xc800c8));
    grp.add(line(DATA.cellar.map(p => P(p[0], p[1], .06)), 0xe67800));
    const vm = DATA.vm;
    volume(grp, { x0: vm[0], x1: vm[2], y0: vm[1], y1: vm[3], e: 3.4, r: 8.3, roof: 'hip', ridge: 'y', floors: 1 }, lam(0xbfc3bf), lam(0x8f9490, { flatShading: true }));
    addLabel('valitsejamaja', P((vm[0] + vm[2]) / 2, (vm[1] + vm[3]) / 2, 9));
    const wall = lam(pal.wall3), wallT = lam(pal.wall3t), roof = lam(pal.roof3, { flatShading: true });
    V.parts.forEach(p => {
      volume(grp, p, p.kind === 'tower' ? wallT : wall, roof);
      if (p.kind === 'tower' && pal.brickGround) grp.add(boxMesh(p.x0 - 0.02, p.x1 + 0.02, p.y0 - 0.02, p.y1 + 0.02, 0, DATA.ffl0 + DATA.fh - 0.1, lam(0x9b4a3a)));
    });
    const wood = lam(pal.wood3, { transparent: true, opacity: 0.8 }), slab = lam(0x2a2a2a), rail = lam(0x555555, { transparent: true, opacity: 0.55 });
    V.slabs.forEach(s => {
      if (s.kind === 'terrass') { grp.add(boxMesh(s.x0, s.x1, s.y0, s.y1, 0, 0.12, lam(0xb9a07a))); return; }
      if (s.kind === 'trepp') { grp.add(boxMesh(s.x0, s.x1, s.y0, s.y1, 0, DATA.ffl0 + 2 * DATA.fh + 1.1, wood)); return; }
      grp.add(boxMesh(s.x0, s.x1, s.y0, s.y1, s.z - 0.25, s.z, slab));
      grp.add(boxMesh(s.x0, s.x1, s.y0, s.y1, s.z, s.z + 1.1, s.kind === 'rõdu' ? rail : wood));
    });
    const t = V.parts.find(p => p.kind === 'tower'), b = V.parts.filter(p => p.kind === 'box').reduce((a, c) => c.x1 > a.x1 ? c : a);
    addLabel('torn, hari +' + fmt(t.r) + ' m', P((t.x0 + t.x1) / 2, (t.y0 + t.y1) / 2, t.r + 0.6));
    addLabel('boks, hari +' + fmt(b.r) + ' m', P((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2, b.r + 0.6));
    addLabel('vaatekoridor 3', P(DATA.c3(-6), -6, 1.5));
    setView(state.view);
  }
  function setView(v) {
    state.view = v;
    const c = new THREE.Vector3(30, 4, -6);
    if (v === 'iso') camera.position.set(-22, 42, 58);
    else if (v === 'S') camera.position.set(30, 1.7, 62);       // esiväljakult
    else camera.position.set(30, 1.7, -95);                     // tagaväljakult, jõe poolt
    controls.target.copy(v === 'iso' ? c : new THREE.Vector3(28, 6, -8)); controls.update();
  }
  function resize() {
    const w = stage.clientWidth, h = stage.clientHeight; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  window.addEventListener('resize', resize);
  document.querySelectorAll('[data-var]').forEach(b => b.addEventListener('click', () => {
    state.key = b.dataset.var; document.querySelectorAll('[data-var]').forEach(x => x.setAttribute('aria-pressed', x === b)); build();
  }));
  document.querySelectorAll('[data-view]').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('[data-view]').forEach(x => x.setAttribute('aria-pressed', x === b)); setView(b.dataset.view);
  }));
  resize(); build();
  (function loop() {
    requestAnimationFrame(loop); controls.update(); renderer.render(scene, camera);
    const w = stage.clientWidth, h = stage.clientHeight;
    labels.forEach(l => { const p = l.pos.clone().project(camera); const vis = p.z < 1; l.el.style.display = vis ? 'block' : 'none';
      l.el.style.left = ((p.x + 1) / 2 * w) + 'px'; l.el.style.top = ((1 - p.y) / 2 * h) + 'px'; });
  })();
})();
