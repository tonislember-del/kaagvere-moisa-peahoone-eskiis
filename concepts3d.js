(function () {
  const stage = document.getElementById('stage'), labelsEl = document.getElementById('labels');
  if (!window.THREE || !THREE.OrbitControls) { document.getElementById('fallback').style.display = 'block'; return; }
  const css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  stage.insertBefore(renderer.domElement, labelsEl);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 2, 1, 2000);
  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.maxPolarAngle = Math.PI / 2 - 0.02;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8d958c, 0.62));
  const sun = new THREE.DirectionalLight(0xffffff, 0.5); sun.position.set(-60, 120, 140); scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffffff, 0.48); fill.position.set(90, 70, -140); scene.add(fill);
  const M = {
    wall: new THREE.MeshLambertMaterial({ color: 0xe9dfcf, side: THREE.DoubleSide }),
    roof: new THREE.MeshLambertMaterial({ color: 0x9c4a36, side: THREE.DoubleSide, flatShading: true }),
    grey: new THREE.MeshLambertMaterial({ color: 0xbfc3bf, side: THREE.DoubleSide }),
    greyRoof: new THREE.MeshLambertMaterial({ color: 0x8f9490, side: THREE.DoubleSide, flatShading: true }),
    stone: new THREE.MeshLambertMaterial({ color: 0xa9a498 }),
    ground: new THREE.MeshLambertMaterial({ color: 0x9fae93 }),
    edge: new THREE.LineBasicMaterial({ color: 0x2a323d }),
    floor: new THREE.LineBasicMaterial({ color: 0x8a8578 }),
    zone: new THREE.LineDashedMaterial({ color: 0x55606c, dashSize: 2, gapSize: 1.2 })
  };
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), M.ground);
  ground.rotation.x = -Math.PI / 2; ground.position.y = -0.02; scene.add(ground);
  const state = { key: '3', view: 'iso' };
  let grp = null, labels = [];
  const fmt = (v) => v.toFixed(2).replace('.', ',');
  const P = (x, y, h) => new THREE.Vector3(x, h, -y);          // x ida, y põhi, h kõrgus

  function line(pts, mat, dashed) {
    const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), mat);
    if (dashed) l.computeLineDistances(); return l;
  }
  function mesh(tris, mat) {
    const a = []; tris.forEach(p => a.push(p.x, p.y, p.z));
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3));
    g.computeVertexNormals(); return new THREE.Mesh(g, mat);
  }
  function addLabel(text, pos, cls) {
    const el = document.createElement('div'); el.textContent = text;
    el.style.cssText = 'position:absolute;transform:translate(-50%,-100%);white-space:nowrap;padding:1px 6px;border-radius:4px;' +
      'background:var(--surface);border:1px solid var(--line);color:var(--ink);font-family:var(--f-mono);font-size:11px;' + (cls || '');
    labelsEl.appendChild(el); labels.push({ el: el, pos: pos });
  }
  // üldine maht: u piki harja, v risti harjaga
  function volume(G, o, mats) {
    const dx = o.dir === 'x';
    const u0 = dx ? o.x0 : o.y0, u1 = dx ? o.x1 : o.y1, v0 = dx ? o.y0 : o.x0, v1 = dx ? o.y1 : o.x1, vm = (v0 + v1) / 2;
    const Q = (u, v, h) => dx ? P(u, v, h) : P(v, u, h);
    const run = (v1 - v0) / 2;
    let ua = o.hip ? u0 + run : u0, ub = o.hip ? u1 - run : u1;
    if (ua > ub) ua = ub = (u0 + u1) / 2;
    const B = [Q(u0, v0, 0), Q(u1, v0, 0), Q(u1, v1, 0), Q(u0, v1, 0)];
    const E = [Q(u0, v0, o.e0), Q(u1, v0, o.e1), Q(u1, v1, o.e1), Q(u0, v1, o.e0)];
    const R0 = Q(ua, vm, o.r0), R1 = Q(ub, vm, o.r1);
    const w = [], r = [];
    [[0, 1], [1, 2], [2, 3], [3, 0]].forEach(s => { w.push(B[s[0]], B[s[1]], E[s[1]], B[s[0]], E[s[1]], E[s[0]]); });
    (o.hip ? r : w).push(E[3], E[0], R0, E[1], E[2], R1);
    r.push(E[0], E[1], R1, E[0], R1, R0, E[2], E[3], R0, E[2], R0, R1);
    G.add(mesh(w, mats[0])); G.add(mesh(r, mats[1]));
    G.add(line([B[0], B[1], B[2], B[3], B[0]], M.edge)); G.add(line([E[0], E[1], E[2], E[3], E[0]], M.edge));
    for (let i = 0; i < 4; i++) G.add(line([B[i], E[i]], M.edge));
    G.add(line([R0, R1], M.edge)); G.add(line([E[0], R0, E[3]], M.edge)); G.add(line([E[1], R1, E[2]], M.edge));
    if (o.st) for (let k = 0; k <= o.st; k++) {
      const L = DATA.socle + k * DATA.fh; if (L > o.e0 + 1e-6) break;
      const ux = L <= o.e1 + 1e-6 ? u1 : u0 + (o.e0 - L) / (o.e0 - o.e1) * (u1 - u0);
      G.add(line([Q(ux, v0, L), Q(u0, v0, L), Q(u0, v1, L), Q(ux, v1, L)].concat(ux === u1 ? [Q(ux, v0, L)] : []), M.floor));
    }
    return { R0: R0, R1: R1 };
  }
  function build() {
    if (grp) scene.remove(grp);
    labels.forEach(l => l.el.remove()); labels = [];
    grp = new THREE.Group(); scene.add(grp);
    const Z = DATA.zone, vm = DATA.vm;
    grp.add(line([P(0, 0, .05), P(Z[0], 0, .05), P(Z[0], Z[1], .05), P(0, Z[1], .05), P(0, 0, .05)], M.zone, true));
    volume(grp, { x0: vm.x0, x1: vm.x1, y0: vm.y0, y1: vm.y1, e0: 3.4, e1: 3.4, r0: vm.h, r1: vm.h, dir: 'y', hip: true }, [M.grey, M.greyRoof]);
    addLabel('valitsejamaja, u 9 m', P((vm.x0 + vm.x1) / 2, (vm.y0 + vm.y1) / 2, vm.h + 1));
    const v = DATA.variants.filter(a => a.key === state.key)[0];
    if (v.plinth) {
      const x0 = Math.min.apply(null, v.vols.map(a => a.x0)), b = new THREE.Mesh(new THREE.BoxGeometry(Z[0] - 1 - x0, 0.9, 16), M.stone);
      b.position.copy(P((x0 + Z[0] - 1) / 2, 9, 0.45)); grp.add(b);
      addLabel('kivisokkel vana maja pikkuses', P(50, 9, 1.6));
    }
    v.vols.forEach(function (o) {
      const res = volume(grp, o, [M.wall, M.roof]);
      if (o.e0 === o.e1) addLabel('+' + fmt(o.r0), res.R0.clone().add(res.R1).multiplyScalar(0.5).add(new THREE.Vector3(0, 0.6, 0)));
      else { addLabel('+' + fmt(o.r0), res.R0.clone().add(new THREE.Vector3(2, 0.6, 0))); addLabel('+' + fmt(o.r1), res.R1.clone().add(new THREE.Vector3(-2, 0.6, 0))); }
    });
    const plain = 'background:transparent;border:0;color:var(--muted);font-family:var(--f-body)';
    addLabel('Emajõgi · tagaväljaku terrassid', P(82, Z[1] + 16, 0.5), plain);
    addLabel('esiväljak · künnapuu', P(-12, -14, 0.5), plain);
  }
  function setCam() {
    const cx = 34, cy = 4, dist = 118 / (2 * Math.tan(camera.fov * Math.PI / 360) * Math.max(camera.aspect, 1)) * 1.1;
    controls.target.copy(P(cx, cy - 8, 5));
    if (state.view === 'north') camera.position.copy(P(cx, cy + dist, 7));
    else if (state.view === 'south') camera.position.copy(P(cx, cy - dist, 7));
    else camera.position.copy(P(cx + dist * 0.42, cy + dist * 0.72, dist * 0.4));
    controls.update();
  }
  function size() { const w = stage.clientWidth, h = stage.clientHeight; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); }
  function theme() { scene.background = new THREE.Color(css('--surface') || '#ffffff'); }
  function press(prefix, val) {
    document.querySelectorAll('button[id^="' + prefix + '-"]').forEach(b => b.setAttribute('aria-pressed', b.id === prefix + '-' + val ? 'true' : 'false'));
  }
  DATA.variants.forEach(v => document.getElementById('c-' + v.key).addEventListener('click', () => { state.key = v.key; press('c', v.key); build(); }));
  ['iso', 'north', 'south'].forEach(v => document.getElementById('v-' + v).addEventListener('click', () => { state.view = v; press('v', v); setCam(); }));
  window.addEventListener('resize', size);
  new MutationObserver(theme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  if (window.matchMedia) window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', theme);
  theme(); size(); build(); setCam();
  const v3 = new THREE.Vector3();
  (function tick() {
    controls.update(); renderer.render(scene, camera);
    const w = stage.clientWidth, h = stage.clientHeight;
    labels.forEach(function (l) {
      v3.copy(l.pos).project(camera);
      const vis = v3.z < 1 && Math.abs(v3.x) < 1.05 && Math.abs(v3.y) < 1.05;
      l.el.style.display = vis ? 'block' : 'none';
      if (vis) { l.el.style.left = ((v3.x + 1) / 2 * w) + 'px'; l.el.style.top = ((1 - v3.y) / 2 * h) + 'px'; }
    });
    requestAnimationFrame(tick);
  })();
})();
