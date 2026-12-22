(function () {
  const stage = document.getElementById('stage'), labelsEl = document.getElementById('labels');
  if (!window.THREE || !THREE.OrbitControls) { document.getElementById('fallback').style.display = 'block'; return; }
  const css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  stage.insertBefore(renderer.domElement, labelsEl);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(32, 2, 1, 2000);
  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.maxPolarAngle = Math.PI / 2 - 0.02;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8d958c, 0.62));
  const sun = new THREE.DirectionalLight(0xffffff, 0.5); sun.position.set(-80, 120, 140); scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffffff, 0.28); fill.position.set(90, 60, -140); scene.add(fill);

  const M = {
    wall: new THREE.MeshLambertMaterial({ color: 0xe6e0d2 }),
    socle: new THREE.MeshLambertMaterial({ color: 0x9a968c }),
    corn: new THREE.MeshLambertMaterial({ color: 0xf2eee4 }),
    roof: new THREE.MeshLambertMaterial({ color: 0x70463a, side: THREE.DoubleSide, flatShading: true }),
    win: new THREE.MeshBasicMaterial({ color: 0x3c4853 }),
    ground: new THREE.MeshLambertMaterial({ color: 0x9fae93 }),
    edge: new THREE.LineBasicMaterial({ color: 0x2a323d }),
    floor: new THREE.LineBasicMaterial({ color: 0x8a8578 }),
    old: new THREE.LineDashedMaterial({ color: 0x55606c, dashSize: 2, gapSize: 1.2 }),
    axis: new THREE.LineDashedMaterial({ color: 0xb3261e, dashSize: 3, gapSize: 1.5 })
  };
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), M.ground);
  ground.rotation.x = -Math.PI / 2; ground.position.y = -0.02; scene.add(ground);

  const OFF = { A: -52, B: 52 };
  const state = { view: 'iso', focus: 'both', mode: '3' };
  let groups = [], labels = [];
  const tan = Math.tan(DATA.pitch * Math.PI / 180);
  const fmt = (v) => v.toFixed(2).replace('.', ',');

  function line(points, mat, dashed) {
    const g = new THREE.BufferGeometry().setFromPoints(points.map(p => new THREE.Vector3(p[0], p[1], p[2])));
    const l = new THREE.Line(g, mat); if (dashed) l.computeLineDistances(); return l;
  }
  function addLabel(text, pos, cls, minor) {
    const el = document.createElement('div'); el.textContent = text;
    el.style.cssText = 'position:absolute;transform:translate(-50%,-100%);white-space:nowrap;padding:1px 6px;border-radius:4px;' +
      'background:var(--surface);border:1px solid var(--line);color:var(--ink);font-family:var(--f-mono);font-size:11px;' + (cls || '');
    labelsEl.appendChild(el); labels.push({ el: el, pos: pos, minor: !!minor });
  }
  function roof(x0, x1, z0, z1, e, hipW, hipE) {
    const run = (z1 - z0) / 2, zm = (z0 + z1) / 2, r = e + run * tan;
    let xa = hipW ? x0 + run : x0, xb = hipE ? x1 - run : x1;
    if (xa > xb) { xa = xb = (x0 + x1) / 2; }
    const o = 0.3, A0 = [x0 - (hipW ? o : 0), e, z0 - o], B0 = [x1 + (hipE ? o : 0), e, z0 - o],
      C0 = [x1 + (hipE ? o : 0), e, z1 + o], D0 = [x0 - (hipW ? o : 0), e, z1 + o], Ra = [xa, r, zm], Rb = [xb, r, zm];
    const tris = [D0, C0, Rb, D0, Rb, Ra, B0, A0, Ra, B0, Ra, Rb, A0, D0, Ra, C0, B0, Rb];
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([].concat.apply([], tris), 3));
    g.computeVertexNormals();
    const grp = new THREE.Group(); grp.add(new THREE.Mesh(g, M.roof));
    grp.add(line([Ra, Rb], M.edge)); [[A0, Ra], [D0, Ra], [B0, Rb], [C0, Rb]].forEach(s => grp.add(line(s, M.edge)));
    grp.add(line([A0, B0, C0, D0, A0], M.edge));
    return { grp: grp, ridge: r, mid: [(xa + xb) / 2, r, zm] };
  }
  function build() {
    groups.forEach(g => scene.remove(g)); groups = [];
    labels.forEach(l => l.el.remove()); labels = [];
    DATA.variants.forEach(function (v) {
      const G = new THREE.Group(); G.position.x = OFF[v.key]; scene.add(G); groups.push(G);
      const hx = DATA.oldL / 2, hz = DATA.oldD / 2;
      G.add(line([[-hx, 0.05, -hz], [hx, 0.05, -hz], [hx, 0.05, hz], [-hx, 0.05, hz], [-hx, 0.05, -hz]], M.old, true));
      G.add(line([[0, 0.06, 45], [0, 0.06, -60]], M.axis, true));
      v.parts.forEach(function (p, pi) {
        const fl = state.mode === '3' ? p.fl : Math.min(p.fl, 2);
        const x0 = p.x0 + v.ox - hx, x1 = p.x1 + v.ox - hx, z1 = -(p.y0 + v.oy - hz), z0 = -(p.y1 + v.oy - hz);
        const w = x1 - x0, d = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
        const top = DATA.socle + fl * DATA.fh, eave = top + DATA.corn;
        const box = (h, y, mat, grow) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w + grow, h, d + grow), mat); m.position.set(cx, y + h / 2, cz); G.add(m); return m; };
        box(DATA.socle, 0, M.socle, 0.1);
        const body = box(fl * DATA.fh, DATA.socle, M.wall, 0);
        const eg = new THREE.LineSegments(new THREE.EdgesGeometry(body.geometry), M.edge); eg.position.copy(body.position); G.add(eg);
        box(DATA.corn, top, M.corn, 0.5);
        for (let k = 1; k < fl; k++) { const y = DATA.socle + k * DATA.fh; G.add(line([[x0, y, z0 - .01], [x1, y, z0 - .01]], M.floor)); G.add(line([[x0, y, z1 + .01], [x1, y, z1 + .01]], M.floor)); }
        const nwin = Math.max(2, Math.round(w / 2.9)), step = w / nwin;
        for (let k = 0; k < fl; k++) {
          const y = DATA.socle + k * DATA.fh + 1.75;
          for (let i = 0; i < nwin; i++) {
            const x = x0 + step * (i + 0.5);
            [[z1 + 0.03, 0], [z0 - 0.03, Math.PI]].forEach(function (f) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.65), M.win); m.position.set(x, y, f[0]); m.rotation.y = f[1]; G.add(m); });
          }
          if (p.hipW !== p.hipE) {
            const xe = p.hipW ? x0 - 0.03 : x1 + 0.03, ry = p.hipW ? -Math.PI / 2 : Math.PI / 2;
            for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.65), M.win); m.position.set(xe, y, z0 + d * (i + 0.5) / 3); m.rotation.y = ry; G.add(m); }
          }
        }
        const rf = roof(x0, x1, z0, z1, eave, p.hipW, p.hipE); G.add(rf.grp);
        const wp = (a) => new THREE.Vector3(a[0] + OFF[v.key], a[1], a[2]);
        if (pi === 1) {
          addLabel('hari +' + fmt(rf.ridge) + ' m', wp([rf.mid[0], rf.ridge + 0.6, rf.mid[2]]), 'font-weight:600');
          addLabel('räästas +' + fmt(eave), wp([x1 - 1, eave - 1.2, z1]), '', true);
          addLabel('Variant ' + v.key + ' · ' + String(v.foot.toFixed(1)).replace('.', ',') + ' m² · ' + fl + ' / ' + Math.min(2, fl) + ' korrust',
            wp([0, rf.ridge + 5.5, cz]), 'font-family:var(--f-body);font-size:13px;font-weight:600;border-color:var(--accent)');
        } else if (pi === 0) {
          addLabel('tiib: hari +' + fmt(rf.ridge), wp([x0 + 1, rf.ridge + 0.5, rf.mid[2]]), '', true);
        }
      });
      const wp0 = new THREE.Vector3(OFF[v.key] + 22, 0.5, 30);
      addLabel('esiväljak', wp0, 'background:transparent;border:0;color:var(--muted);font-family:var(--f-body)');
      addLabel('tagaväljak · Emajõgi', new THREE.Vector3(OFF[v.key] + 22, 0.5, -30), 'background:transparent;border:0;color:var(--muted);font-family:var(--f-body)');
    });
  }
  function setCam() {
    const f = state.focus, cx = f === 'both' ? 0 : OFF[f], span = f === 'both' ? 200 : (f === 'A' ? 60 : 96);
    const dist = span / (2 * Math.tan(camera.fov * Math.PI / 360) * Math.max(camera.aspect, 1)) * 1.12;
    controls.target.set(cx, 6, 0);
    if (state.view === 'front') camera.position.set(cx, 9, dist);
    else if (state.view === 'back') camera.position.set(cx, 9, -dist);
    else camera.position.set(cx - dist * 0.35, dist * 0.42, dist * 0.82);
    controls.update();
  }
  function size() {
    const w = stage.clientWidth, h = stage.clientHeight;
    renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  function theme() { scene.background = new THREE.Color(css('--surface') || '#ffffff'); }
  function press(prefix, val) {
    document.querySelectorAll('button[id^="' + prefix + '-"]').forEach(b => b.setAttribute('aria-pressed', b.id === prefix + '-' + val ? 'true' : 'false'));
  }
  ['iso', 'front', 'back'].forEach(v => document.getElementById('v-' + v).addEventListener('click', () => { state.view = v; press('v', v); setCam(); }));
  ['both', 'A', 'B'].forEach(v => document.getElementById('f-' + v).addEventListener('click', () => { state.focus = v; press('f', v); setCam(); }));
  ['3', '2'].forEach(v => document.getElementById('m-' + v).addEventListener('click', () => { state.mode = v; press('m', v); build(); }));
  window.addEventListener('resize', () => { size(); });
  new MutationObserver(theme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  if (window.matchMedia) window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', theme);
  theme(); size(); build(); setCam();
  const v3 = new THREE.Vector3();
  (function tick() {
    controls.update(); renderer.render(scene, camera);
    const w = stage.clientWidth, h = stage.clientHeight;
    labels.forEach(function (l) {
      v3.copy(l.pos).project(camera);
      const vis = !(l.minor && state.focus === 'both') && v3.z < 1 && Math.abs(v3.x) < 1.05 && Math.abs(v3.y) < 1.05;
      l.el.style.display = vis ? 'block' : 'none';
      if (vis) { l.el.style.left = ((v3.x + 1) / 2 * w) + 'px'; l.el.style.top = ((1 - v3.y) / 2 * h) + 'px'; }
    });
    requestAnimationFrame(tick);
  })();
})();
