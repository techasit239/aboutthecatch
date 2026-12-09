/* About the Catch — "the thought": one glowing dot that travels as the reader scrolls.
   Home (data-mind="zigzag"): reads each section left → right, then sweeps down to the next, like a line of text.
   Article (data-mind="rail"): runs down the left margin and lights up at each heading.
   The dot leaves a trail that links the sections together. */
{
  const root = document.documentElement;
  root.classList.add('js');
  const mode = document.body.dataset.mind;
  const mind = document.querySelector('.mind');
  if (mode && mind) {
    const NS = 'http://www.w3.org/2000/svg';
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    mind.innerHTML = '<svg aria-hidden="true"><defs><linearGradient id="trailGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5FD3A6" stop-opacity=".15"/><stop offset="1" stop-color="#FFF4D6" stop-opacity=".9"/></linearGradient></defs><path class="route"/><path class="trail"/><g class="nodes"></g></svg><div class="glow"></div><div class="dot"></div>';
    const svg = mind.querySelector('svg'), route = mind.querySelector('.route'), trail = mind.querySelector('.trail');
    const nodesG = mind.querySelector('.nodes'), glow = mind.querySelector('.glow'), dot = mind.querySelector('.dot');
    let pts = [], nodes = [], secs = [], raf = 0;

    const box = el => { const r = el.getBoundingClientRect(), m = mind.getBoundingClientRect(); return { l: r.left - m.left, r: r.right - m.left, t: r.top - m.top, b: r.bottom - m.top }; };
    
    function layout() {
      pts = []; nodes = []; secs = [];
      const vh = innerHeight, W = mind.clientWidth;
      if (mode === 'zigzag') {
        const els = [...document.querySelectorAll('[data-node]')];
        const wrap = box(document.querySelector('main .wrap') || document.body);
        const xL = Math.max(10, wrap.l - 22), xR = Math.min(W - 10, wrap.r + 22);
        const run = Math.min(320, vh * 0.4);
        // Snake through the gaps between sections: left → right above the first, down the margin,
        // right → left above the next, and so on — the line never crosses the text.
        const R = 26;
        let v = vh * 0.5, prev = null;
        els.forEach((el, i) => {
          const b = box(el);
          const y = i === 0 ? b.t + 36 : Math.max(20, b.t - 22);
          const vs = Math.max(v, y - run * 0.6);
          const dir = i % 2 ? -1 : 1, xs = dir > 0 ? xL : xR, xe = dir > 0 ? xR : xL;
          if (prev) { // down the margin, rounding both corners
            const [x0, y0, v0] = prev, steps = 36;
            for (let k = 1; k <= steps; k++) { const t = k / steps, yy = y0 + (y - y0) * t;
              let xx = x0;
              if (yy > y - R) { const a = (yy - (y - R)) / R; xx = x0 + dir * R * (1 - Math.sqrt(1 - a * a)); }
              pts.push([xx, yy, v0 + (vs - v0) * t]); }
          } else pts.push([xs, y, vs]);
          nodes.push([xs, y, vs]);
          secs.push([el, vs]);
          const x1 = prev ? xs + dir * R : xs;
          for (let k = 1; k <= 24; k++) { const t = k / 24; pts.push([x1 + (xe - dir * R - x1) * t, y, vs + run * 0.85 * t]); }
          for (let k = 1; k <= 8; k++) { const a = k / 8 * Math.PI / 2; // turn down into the margin
            pts.push([xe - dir * R + dir * R * Math.sin(a), y + R * (1 - Math.cos(a)), vs + run * (0.85 + 0.15 * k / 8)]); }
          nodes.push([xe, y + R, vs + run]);
          v = vs + run; prev = [xe, y + R, v];
        });
        const maxT = document.documentElement.scrollHeight - vh * 0.5, vmax = v;
        if (vmax > maxT) { const k = (maxT - vh * 0.5) / (vmax - vh * 0.5);
          for (const a of [pts, nodes, secs]) for (const p of a) { const j = p.length - 1; p[j] = vh * 0.5 + (p[j] - vh * 0.5) * k; } }
      } else {
        const art = document.querySelector('.art'); if (!art) return;
        const a = box(art), body = box(art.querySelector('.body') || art);
        const x = a.l > 70 ? a.l - 8 : 10;
        const y0 = a.t + 30, y1 = body.b;
        pts.push([x, y0, y0]); pts.push([x, y1, y1]);
        nodes.push([x, y0, y0]);
        art.querySelectorAll('.body h2').forEach(h => { const y = box(h).t + 18; nodes.push([x, y, y]); });
        nodes.push([x, y1, y1]);
      }
      route.setAttribute('d', 'M' + pts.map(p => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('L'));
      nodesG.innerHTML = nodes.map(n => `<circle class="node" cx="${n[0]}" cy="${n[1]}" r="3.5"/>`).join('');
      update();
    }

    function at(target) { // point on the route for this scroll target
      if (!pts.length) return null;
      if (target <= pts[0][2]) return { i: 0, x: pts[0][0], y: pts[0][1] };
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1], b = pts[i];
        if (target <= b[2]) { const t = b[2] === a[2] ? 1 : (target - a[2]) / (b[2] - a[2]);
          return { i, x: a[0] + (b[0] - a[0]) * t, y: a[1] + (b[1] - a[1]) * t }; }
      }
      const l = pts[pts.length - 1]; return { i: pts.length, x: l[0], y: l[1] };
    }

    function update() {
      raf = 0;
      const target = reduce ? Infinity : scrollY + innerHeight * (mode === 'rail' ? 0.4 : 0.5);
      const p = at(target); if (!p) return;
      const done = pts.slice(0, p.i).map(q => q[0].toFixed(1) + ' ' + q[1].toFixed(1));
      done.push(p.x.toFixed(1) + ' ' + p.y.toFixed(1));
      trail.setAttribute('d', 'M' + done.join('L'));
      const tr = `translate3d(${p.x}px,${p.y}px,0)`;
      dot.style.transform = tr; glow.style.transform = tr;
      dot.style.opacity = reduce ? 0 : 1;
      [...nodesG.children].forEach((c, i) => c.classList.toggle('lit', nodes[i][2] <= target + 1));
      secs.forEach(([el, v]) => el.classList.toggle('on', v <= target + 1));
    }

    addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(update); }, { passive: true });
    const ro = new ResizeObserver(() => layout()); ro.observe(document.body);
    if (document.fonts) document.fonts.ready.then(layout);
    layout();
  }

  // fallacy library filter
  const q = document.getElementById('q');
  if (q) {
    const items = [...document.querySelectorAll('.fal')], none = document.getElementById('none');
    const run = () => { const s = q.value.trim().toLowerCase(); let n = 0;
      items.forEach(it => { const hit = !s || it.textContent.toLowerCase().includes(s); it.hidden = !hit; n += hit; });
      none.hidden = n > 0; };
    q.addEventListener('input', run);
  }
}
