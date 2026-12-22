// La tienda y su calle, en dibujo animado: todo son trazos vectoriales propios (ni imágenes ni personajes de terceros).
const Tienda = (() => {
  const TINTA = '#2b1a16', PIEL = '#ffcf33', PIEL2 = '#f2b51f'
  let g, B, T, D
  const suave = u => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u) }
  const tramo = (t, a, b) => suave((t - a) / (b - a))
  const rebote = u => { u = Math.min(1, Math.max(0, u)); return u === 1 ? 1 : 1 - Math.pow(2, -9 * u) * Math.cos(u * 10) }
  const hsh = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5; return s - Math.floor(s) }
  const mezcla = (a, b, k) => { const p = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), x = p(a), y = p(b); return '#' + x.map((v, i) => Math.round(v + (y[i] - v) * k).toString(16).padStart(2, '0')).join('') }
  const osc = (c, k = .2) => mezcla(c, '#3a1408', k), cla = (c, k = .4) => mezcla(c, '#ffffff', k)

  // --- trazos
  function pinta(color, ancho = 5) { if (color) { g.fillStyle = color; g.fill() } if (ancho) { g.strokeStyle = TINTA; g.lineWidth = ancho; g.lineJoin = g.lineCap = 'round'; g.stroke() } }
  const rect = (x, y, w, h, c, a = 5, r = 0) => { g.beginPath(); r ? g.roundRect(x, y, w, h, r) : g.rect(x, y, w, h); pinta(c, a) }
  const elipse = (x, y, a, b, c, l = 5, giro = 0) => { g.beginPath(); g.ellipse(x, y, a, b, giro, 0, 7); pinta(c, l) }
  const poli = (p, c, l = 5) => { g.beginPath(); p.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](q[0], q[1])); g.closePath(); pinta(c, l) }
  const linea = (p, a = 5, c = TINTA) => { g.beginPath(); p.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](q[0], q[1])); g.strokeStyle = c; g.lineWidth = a; g.lineJoin = g.lineCap = 'round'; g.stroke() }
  const tubo = (p, a, c) => { linea(p, a + 9); linea(p, a, c) }           // brazo o pierna: trazo gordo con contorno
  const trazo = (d, c, l = 5) => { const q = new Path2D(d); if (c) { g.fillStyle = c; g.fill(q) } if (l) { g.strokeStyle = TINTA; g.lineWidth = l; g.lineJoin = g.lineCap = 'round'; g.stroke(q) } }
  const en = (x, y, f, s = 1, sy = s, giro = 0) => { g.save(); g.translate(x, y); if (giro) g.rotate(giro); g.scale(s, sy); f(); g.restore() }
  const texto = (s, x, y, tam, c, o = {}) => { g.save(); g.font = `${tam}px ${o.f || 'Rotulo'}`; g.textAlign = o.al || 'center'; g.textBaseline = 'middle'; const an = g.measureText(s).width; g.translate(x, y); if (o.max && an > o.max) g.scale(o.max / an, o.max / an); if (o.giro) g.rotate(o.giro); if (o.b) { g.strokeStyle = o.bc || TINTA; g.lineWidth = o.b; g.lineJoin = 'round'; g.strokeText(s, 0, 0) } g.fillStyle = c; g.fillText(s, 0, 0); g.restore() }

  // --- paisaje
  function nube(x, y, s) { en(x, y, () => { trazo('M-150 40 C-205 40 -205 -20 -150 -22 C-150 -75 -80 -92 -52 -58 C-30 -112 60 -112 74 -52 C120 -78 170 -40 150 -8 C195 0 190 42 150 40 Z', '#fff', 0); trazo('M-150 40 C-190 40 -196 14 -180 -2 C-150 26 60 30 176 10 C186 30 172 42 150 40 Z', '#dcecff', 0) }, s) }
  function casa(x, y, w, h, c, o = {}) { // y = suelo
    rect(x, y - h, w, h, c); g.fillStyle = 'rgba(70,40,90,.10)'; g.fillRect(x + w * .8, y - h, w * .2, h)
    poli([[x - 14, y - h + 6], [x + w + 14, y - h + 6], [x + w - 4, y - h - 34], [x + 4, y - h - 34]], '#e8743b')
    for (let i = x + 16; i < x + w - 6; i += 24) linea([[i, y - h - 30], [i - 5, y - h + 2]], 3, '#b04c1f')
    const col = o.cont || '#2f86b5', nx = Math.max(1, Math.round(w / 125)), ny = Math.max(1, Math.floor((h - 60) / 165))
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const cx = x + w * (i + .5) / nx, cy = y - h + 62 + j * 165
      rect(cx - 21, cy, 42, 72, '#5b7fa6', 4); poli([[cx - 21, cy], [cx + 4, cy], [cx - 21, cy + 38]], '#a9cbe6', 0); linea([[cx, cy], [cx, cy + 72]], 4, '#fff'); rect(cx - 21, cy, 42, 72, null, 4)
      rect(cx - 45, cy - 3, 22, 78, col, 4); rect(cx + 23, cy - 3, 22, 78, col, 4)
      if ((i + j + (o.s || 0)) % 2 === 0) { rect(cx - 40, cy + 76, 80, 16, '#a65a34', 4, 4); for (let k = 0; k < 6; k++) elipse(cx - 32 + k * 13, cy + 72 - (k % 2) * 6, 8, 8, ['#ff4f7b', '#ffd23f', '#ff7ab0'][k % 3], 3) } }
  }
  function palmera(x, y, s, t) { en(x, y, () => { trazo('M-13 0 C-8 -120 -22 -230 4 -330 L24 -328 C6 -230 16 -120 15 0 Z', '#c98b4e'); for (let i = 1; i < 9; i++) linea([[-12 + i, -i * 36], [14, -i * 36 - 8]], 3, '#8f5a2b')
    for (let i = 0; i < 7; i++) { const a = -Math.PI * (i / 6) + Math.sin(t * 1.6 + i) * .05; en(14, -332, () => trazo('M0 0 C40 -46 120 -40 168 34 C140 22 128 26 120 30 C112 14 100 12 88 18 C78 4 62 4 52 8 C40 -2 20 -2 0 0 Z', i % 2 ? '#3fa34d' : '#57bd55', 4.5), 1, Math.abs(a) > Math.PI / 2 ? -1 : 1, a) } elipse(10, -322, 12, 12, '#8f5a2b', 4) }, s) }
  function fondo(t) {
    const gr = g.createLinearGradient(0, -800, 0, 1000); gr.addColorStop(0, '#2f9ff0'); gr.addColorStop(.62, '#7fcdfb'); gr.addColorStop(1, '#d6f2ff'); g.fillStyle = gr; g.fillRect(-1200, -1500, 3500, 3000)
    elipse(1010, 70, 78, 78, '#ffe45c', 0); elipse(1010, 70, 60, 60, '#fff3a8', 0)
    nube(250 + t * 14, 110, 1.0); nube(820 + t * 9, 190, .72); nube(-330 + t * 12, -120, 1.5); nube(1400 + t * 10, -250, 1.6); nube(480 + t * 8, -420, 1.7)
    trazo('M-1200 900 C-900 420 -560 380 -260 560 C-40 330 250 250 520 430 C760 230 1100 300 1330 520 C1600 360 1900 470 2300 900 Z', '#8fcf6a'); trazo('M-1200 1000 C-800 640 -420 640 -120 760 C260 560 760 560 1140 740 C1500 600 1900 700 2300 1000 Z', '#6cb955')
    // pueblo que sube por la colina, con su iglesia
    const col = ['#fff6e4', '#ffffff', '#ffe2b8', '#fbeedd', '#ffd9c2'], con = ['#2f86b5', '#3f9a6a', '#b5533c', '#4a69b0']
    for (let k = 0; k < 24; k++) { const x = -900 + k * 122, y = 760 - 90 * Math.sin((k - 2) / 22 * Math.PI) + hsh(k) * 40; if (x > -10 && x < 1000 && k % 5 === 0) continue; casa(x, y + 330, 118 + hsh(k + 9) * 30, 330 + hsh(k + 3) * 120, col[k % 5], {cont: con[k % 4], s: k}) }
    en(-190, 620, () => { rect(-60, -420, 120, 760, '#fffaf0'); poli([[-76, -420], [0, -520], [76, -420]], '#e8743b'); g.beginPath(); g.moveTo(-28, -300); g.lineTo(-28, -350); g.arc(0, -350, 28, Math.PI, 0); g.lineTo(28, -300); g.closePath(); pinta('#46618c'); en(0, -346, () => { trazo('M-15 30 C-15 0 -10 -12 0 -12 C10 -12 15 0 15 30 Z', '#f2b53c', 4) }, 1, 1, Math.sin(t * 5) * .35); linea([[0, -520], [0, -566]], 6); linea([[-14, -548], [14, -548]], 6) })
  }

  // --- escaparate
  const art = {
    alfombrilla: () => { for (const [x, k] of [[-31, 1], [31, -1]]) en(x, 0, () => { trazo('M-24 48 L-26 -34 C-26 -46 -14 -48 -4 -46 L22 -40 L26 48 Z', '#3b3f4a'); trazo('M-16 38 L-17 -28 C-17 -36 -8 -38 -2 -36 L14 -32 L17 38 Z', '#5a6072', 3); for (let i = -20; i < 36; i += 13) linea([[-11, i], [11, i]], 3.5, '#2b2f38'); rect(-9, -14, 18, 12, B.neon, 3, 3) }, k, 1) },
    movil: () => { rect(-16, 26, 32, 22, '#6b7284'); rect(-44, -48, 88, 62, '#20242e', 5, 9); rect(-36, -40, 72, 46, '#4fc3ff', 0, 4); trazo('M-30 0 L-6 -24 L8 -8 L30 -32', null, 5); elipse(0, 48, 34, 8, '#6b7284') },
    rueda: () => { elipse(0, 0, 50, 50, '#2d3038'); elipse(0, 0, 34, 34, '#dfe5ee'); for (let i = 0; i < 5; i++) { const a = i * 1.2566 - 1.57; linea([[0, 0], [Math.cos(a) * 32, Math.sin(a) * 32]], 11); linea([[0, 0], [Math.cos(a) * 31, Math.sin(a) * 31]], 4, '#9aa4b5') } elipse(0, 0, 8, 8, B.neon, 4) },
    consola: () => { rect(-54, -20, 108, 64, '#4a4f5e', 5, 12); rect(-42, -34, 40, 30, '#20242e', 5, 6); elipse(26, 12, 17, 17, '#20242e'); elipse(-22, 18, 15, 15, '#20242e'); trazo('M14 -8 L18 -46 L36 -46 L39 -8 Z', '#fff') },
    airfryer: () => { trazo('M-44 46 C-52 -10 -46 -54 0 -54 C46 -54 52 -10 44 46 Z', '#3a3f4d'); rect(-36, -2, 72, 38, '#565d70', 5, 9); rect(-13, 8, 26, 40, '#20242e', 5, 7); elipse(0, -30, 13, 10, '#8dffb0', 4) },
    pollo: () => { elipse(0, 36, 56, 13, '#fff'); trazo('M-40 26 C-46 -18 -14 -40 10 -34 C44 -30 48 8 34 28 Z', '#e8973a'); tubo([[32, 0], [54, -22]], 12, '#e8973a'); elipse(58, -28, 9, 8, '#fff', 4) },
    patatas: () => { for (let i = -2; i < 3; i++) en(i * 15, -18, () => rect(-7, -34, 14, 64, '#ffd84a', 4), 1, 1, i * .12); trazo('M-42 -8 L42 -8 L32 48 L-32 48 Z', '#e3263a') },
    libro: () => { rect(-42, -50, 84, 98, '#3c8c4a', 5, 6); rect(-30, -36, 60, 30, '#fff', 4, 4); texto('RECETAS', 0, -20, 15, TINTA); elipse(0, 20, 18, 18, '#ffd84a', 4) },
    cargador: () => { rect(-34, -52, 68, 90, '#f4f7fb', 5, 12); poli([[6, -40], [-16, -4], [-2, -4], [-8, 24], [16, -12], [2, -12]], B.neon2, 4); trazo('M34 10 C64 10 58 52 28 48', null, 9) },
    cable: () => { for (const r of [46, 34, 22]) { elipse(0, 0, r, r, null, 14); g.strokeStyle = '#ff8a1f'; g.lineWidth = 6; g.stroke() } rect(28, 20, 34, 26, '#20242e', 5, 6) },
    taladro: () => { trazo('M-46 -38 L20 -38 L28 -28 L28 -6 L-10 -6 L-4 34 L-34 34 L-34 -6 L-46 -8 Z', '#ffc81f'); rect(-42, 34, 46, 18, '#2d3038', 5, 4); rect(28, -26, 14, 16, '#6b7284'); linea([[42, -18], [66, -18]], 7) },
    martillo: () => en(0, 0, () => { rect(-7, -28, 14, 82, '#c98b4e', 5, 5); trazo('M-32 -50 L20 -50 C34 -50 40 -40 44 -30 L18 -26 L-32 -26 Z', '#8b95a7') }, 1, 1, .3),
    caja: () => { rect(-52, -14, 104, 58, '#e3263a', 5, 6); trazo('M-20 -14 L-20 -36 L20 -36 L20 -14', null, 8); linea([[-52, 10], [52, 10]], 5); rect(-9, 2, 18, 18, '#ffd84a', 4) },
    sierra: () => { trazo('M-20 -22 L62 20 L-20 26 Z', '#c9d2df'); rect(-54, -26, 38, 56, '#ff8a1f', 5, 10); elipse(-36, 2, 8, 14, '#fff', 4) }
  }
  const etiqueta = (x, y, s, c, giro) => en(x, y, () => { trazo('M-44 -20 L26 -20 L46 0 L26 20 L-44 20 Z', c, 4); elipse(28, 0, 4.5, 4.5, '#fff', 3); texto(s, -9, 1, 21, TINTA, {max: 62}) }, 1, 1, giro)

  // --- gente (piel amarilla y diseño propio)
  function persona(x, y, o) {
    const {dir = 1, f = 0, anda = true, s = 1, mira = 0} = o, bob = anda ? Math.abs(Math.sin(f)) * 7 : Math.sin(T * 2.4 + x) * 1.5 - (o.salto || 0)
    g.save(); g.globalAlpha = .20; elipse(x, y + 4, 62 * s, 13 * s, '#30204a', 0); g.restore()
    en(x, y, () => {
      const cad = -124 - bob + (anda ? 6 : 0), pa = o.pantalon || '#4a69b0', za = o.zapato || '#5b3a28'
      const pierna = (k, tono) => { const a = f + k * Math.PI, fx = anda ? 46 * Math.cos(a) : (k ? -17 : 17), fy = anda ? -Math.max(0, Math.sin(a)) * 26 : -(o.salto || 0), hx = k ? -9 : 9, dx = fx - hx, dy = fy - 12 - cad, d = Math.min(121, Math.hypot(dx, dy)), h = Math.sqrt(Math.max(0, 61 * 61 - d * d / 4)), mx = hx + dx / 2 + h * dy / (d || 1) * 1, my = cad + dy / 2 - h * dx / (d || 1)
        tubo([[hx, cad], [mx, my], [fx, fy - 12]], 25, o.falda ? PIEL : tono); en(fx, fy, () => trazo('M-17 -17 C-19 0 -16 2 0 2 L30 2 C36 -8 24 -15 11 -18 Z', za), 1, 1, anda ? -Math.max(0, Math.sin(a)) * .35 : 0) }
      const brazo = (k, tono) => { let a = anda ? Math.cos(f + (1 - k) * Math.PI) * .62 : .12; if (k === 0 && o.brazo != null) a = o.brazo; const hx = k ? -20 : 14, hy = -212 - bob, cx = hx + Math.sin(a) * 42, cy = hy + Math.cos(a) * 42, b = a + (o.codo ?? .5), mx = cx + Math.sin(b) * 40, my = cy + Math.cos(b) * 40
        tubo([[cx, cy], [mx, my]], 17, o.manga === 'larga' ? tono : PIEL); tubo([[hx, hy], [cx, cy]], 22, tono); elipse(mx + Math.sin(b) * 5, my + Math.cos(b) * 5, 13, 13, PIEL, 4.5); if (k === 0 && o.bolsa) en(mx, my + 8, () => { trazo('M-9 2 C-9 -20 12 -20 12 2', null, 4); rect(-25, 2, 54, 58, B.neon, 5, 4); en(2, 32, () => texto(B.letrero[0], 0, 0, 34, '#fff'), dir, 1) }) }
      const ro = o.ropa || '#e3263a'
      brazo(1, osc(ro, .18)); pierna(1, osc(pa, .2)); pierna(0, pa)
      const w = o.ancho || 40, bar = o.barriga || 0
      if (o.falda) trazo(`M${-w + 6} ${-232 - bob} C${-w - 4} -190 ${-w - 18} -130 ${-w - 22} -84 L${w + 22} -84 C${w + 16} -130 ${w} -190 ${w - 8} ${-232 - bob} Z`, ro)
      else trazo(`M-24 ${-236 - bob} C${-w - 8} ${-214 - bob} ${-w - 6} ${-150} ${-w + 2} ${cad + 8} L${w - 4} ${cad + 8} C${w + 4 + bar} -150 ${w + 2 + bar} ${-206 - bob} 20 ${-236 - bob} Z`, ro)
      if (o.rayas) { g.save(); g.clip(new Path2D(`M-24 ${-236 - bob} C${-w - 8} ${-214 - bob} ${-w - 6} -150 ${-w + 2} ${cad + 8} L${w - 4} ${cad + 8} C${w + 4 + bar} -150 ${w + 2 + bar} ${-206 - bob} 20 ${-236 - bob} Z`)); for (let i = 0; i < 5; i++) linea([[-70, -216 + i * 24 - bob], [90, -216 + i * 24 - bob]], 9, '#fff'); g.restore() }
      if (o.delantal) { rect(-22, -205 - bob, 48, 92, '#fff', 5, 8); en(2, -166 - bob, () => texto(B.letrero[0], 0, 0, 34, B.neon), dir, 1) }
      // cabeza
      en(4, -240 - bob, () => {
        rect(-11, -14, 24, 26, PIEL, 5)
        const p = o.pelo || 'corto', cp = o.cpelo || '#6b3b1f'
        if (p === 'melena') trazo('M-46 -66 C-62 -20 -60 20 -42 34 C-20 30 30 26 34 -10 Z', cp)
        if (p === 'coleta') { trazo('M-38 -70 C-92 -86 -96 -20 -70 4 C-66 -26 -50 -40 -34 -46 Z', cp) }
        if (p === 'moño') elipse(-22, -126, 26, 24, cp)
        trazo('M-40 -58 C-42 -106 -14 -120 8 -118 C40 -116 48 -88 46 -62 C52 -30 40 -4 10 -2 C-22 0 -40 -20 -40 -58 Z', PIEL)
        elipse(-30, -48, 9, 12, PIEL, 4.5); linea([[-33, -51], [-28, -46]], 3)
        if (p === 'corto') trazo('M-42 -56 C-50 -112 -20 -134 14 -128 C44 -126 54 -104 46 -90 C24 -100 2 -100 -14 -88 C-20 -76 -26 -72 -28 -62 Z', cp)
        if (p === 'melena' || p === 'coleta' || p === 'moño') trazo('M-42 -52 C-54 -116 -16 -132 12 -128 C44 -126 56 -100 48 -78 C30 -84 14 -96 6 -104 C-4 -84 -24 -78 -28 -62 Z', cp)
        if (p === 'rizos') for (const [a, b, r] of [[-38, -72, 18], [-32, -98, 20], [-10, -116, 21], [16, -120, 20], [38, -106, 18], [-44, -48, 13]]) elipse(a, b, r, r, cp)
        if (p === 'rizos') elipse(0, -96, 26, 16, cp, 0)
        if (p === 'calvo') { linea([[-6, -118], [-14, -130]], 4, cp); linea([[4, -119], [4, -133]], 4, cp); trazo('M-40 -62 C-48 -50 -42 -34 -34 -30 L-26 -58 Z', cp) }
        if (p === 'gorra') { trazo('M-43 -74 C-44 -126 40 -136 47 -80 Z', o.cgorra || B.neon); trazo('M20 -84 C50 -92 84 -84 88 -74 C70 -68 40 -70 20 -72 Z', osc(o.cgorra || B.neon, .2)) }
        if (p === 'boina') { trazo('M-50 -84 C-56 -124 50 -140 56 -96 C40 -84 -20 -82 -50 -84 Z', '#3b4a6b'); linea([[4, -122], [6, -132]], 6) }
        // cara: mira arriba cuando descubre el letrero
        const mx = 4 * (1 - mira), my = -7 * mira, cierra = hsh(Math.floor(T * 2.2 + x)) > .9 && !mira
        for (const [a, r] of [[4, 15], [32, 14]]) { elipse(a, -66, r, r + 1, '#fff', 4.5); if (cierra) { elipse(a, -66, r, r + 1, PIEL, 4.5); linea([[a - r, -64], [a + r, -64]], 4) } else elipse(a + mx + 2 * mira, -65 + my, 4.6, 5, TINTA, 0) }
        if (o.gafas) { elipse(4, -66, 20, 19, null, 5); elipse(33, -66, 18, 18, null, 5) }
        if (o.pestañas) for (const a of [2, 32]) { linea([[a - 6, -81], [a - 9, -90]], 3.5); linea([[a + 3, -82], [a + 4, -92]], 3.5) }
        trazo('M20 -54 C38 -58 46 -44 34 -38 C28 -35 20 -38 18 -42', PIEL2, 4.5)
        if (o.bigote) trazo('M2 -30 C14 -42 24 -38 28 -32 C34 -38 46 -36 50 -26 C36 -22 14 -20 2 -30 Z', cp, 4)
        const boca = o.boca ?? 0
        if (boca > .1) { trazo(`M4 -24 C16 -18 30 -18 40 -26 C40 ${-22 + boca * 26} 8 ${-18 + boca * 26} 4 -24 Z`, '#8c1f2b', 4.5); } else trazo('M4 -22 C14 -12 30 -12 40 -24', null, 4.5)
        if (o.barba) trazo('M-30 -34 C-24 14 32 20 44 -20 C36 -8 8 -6 0 -26 C-10 -36 -20 -30 -30 -34 Z', cp)
      })
      brazo(0, ro)
    }, s * dir, s)
  }
  function perro(x, y, f, dir = 1) { en(x, y, () => { const b = Math.abs(Math.sin(f)) * 4; for (const [k, hx] of [[0, 34], [1.6, 24], [3.1, -30], [4.7, -40]]) tubo([[hx, -38 - b], [hx + 14 * Math.cos(f + k), -4 - 9 * Math.max(0, Math.sin(f + k))]], 9, '#c98b4e'); en(-48, -58 - b, () => tubo([[0, 0], [-24, -26]], 8, '#c98b4e'), 1, 1, Math.sin(T * 18) * .4); trazo(`M-54 ${-50 - b} C-58 ${-82 - b} 20 ${-84 - b} 48 ${-76 - b} C58 ${-50 - b} 40 ${-30 - b} 0 ${-32 - b} C-30 ${-28 - b} -52 ${-30 - b} -54 ${-50 - b} Z`, '#d99a58'); trazo(`M34 ${-74 - b} C30 ${-116 - b} 70 ${-118 - b} 78 ${-94 - b} C104 ${-92 - b} 104 ${-70 - b} 80 ${-68 - b} C60 ${-60 - b} 40 ${-62 - b} 34 ${-74 - b} Z`, '#d99a58'); trazo(`M42 ${-106 - b} C22 ${-108 - b} 20 ${-72 - b} 36 ${-70 - b} C46 ${-76 - b} 50 ${-92 - b} 42 ${-106 - b} Z`, '#8f5a2b'); elipse(66, -94 - b, 7, 8, '#fff', 3.5); elipse(68, -93 - b, 3, 3, TINTA, 0); elipse(98, -86 - b, 6, 5, TINTA, 0); linea([[34, -66 - b], [50, -60 - b]], 8, B.neon) }, dir, 1) }
  function carrito(x, y, dir) { en(x, y, () => { linea([[-4, -40], [-44, -150]], 7); rect(-34, -108, 62, 92, '#7a4fb0', 5, 8); for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) elipse(-20 + i * 18, -92 + j * 20, 3.5, 3.5, '#ffd84a', 0); elipse(-4, -8, 15, 15, '#2d3038'); elipse(-4, -8, 5, 5, '#fff', 0); trazo('M-10 -108 C-16 -140 0 -150 4 -140 C14 -156 26 -140 16 -108 Z', '#57bd55') }, dir, 1) }
  function coche(x, y, t) { en(x, y + Math.sin(t * 26) * 1.5, () => {
    g.save(); g.globalAlpha = .25; elipse(0, 8, 330, 22, '#30204a', 0); g.restore()
    if (B.vehiculo === 'moto') { elipse(-86, -36, 40, 40, '#2d3038'); elipse(-86, -36, 18, 18, '#dfe5ee'); elipse(104, -36, 40, 40, '#2d3038'); elipse(104, -36, 18, 18, '#dfe5ee'); trazo('M-130 -70 C-120 -120 -30 -120 -10 -96 L10 -50 L56 -50 L84 -170 L104 -170 L116 -60 L72 -28 L-46 -28 C-60 -80 -100 -80 -130 -70 Z', B.coche); rect(-160, -220, 112, 100, '#fff', 5, 8); texto(B.letrero[0], -104, -168, 60, B.neon); linea([[78, -176], [116, -190]], 9); en(-6, 8, () => persona(0, 0, {anda: false, ropa: B.neon, pelo: 'gorra', brazo: 1.1, codo: .3, boca: .6, s: .92})); return }
    if (B.vehiculo === 'furgoneta') { trazo('M-300 -52 L-300 -300 C-300 -320 -290 -326 -270 -326 L120 -326 L210 -190 L290 -166 C306 -160 306 -60 296 -52 Z', B.coche); poli([[96, -300], [172, -188], [40, -188], [40, -300]], '#bfe6ff'); texto(B.letrero.replace('|', ''), -130, -200, 64, '#fff', {b: 14, max: 300}) }
    else { trazo('M-318 -62 C-330 -120 -300 -140 -236 -148 C-170 -216 -90 -236 0 -236 C90 -236 150 -196 200 -146 C270 -138 318 -122 322 -80 C324 -56 316 -50 300 -48 L-300 -48 C-312 -48 -316 -54 -318 -62 Z', B.coche); trazo('M-196 -150 C-140 -202 -80 -216 -16 -216 L-16 -150 Z', '#bfe6ff'); trazo('M6 -216 C76 -214 124 -186 166 -150 L6 -150 Z', '#bfe6ff'); linea([[-4, -150], [-4, -62]], 4); linea([[40, -124], [72, -124]], 6); linea([[-140, -124], [-108, -124]], 6); trazo('M306 -112 C290 -116 268 -112 262 -100 L314 -94 Z', '#fff7c2', 4); trazo('M-300 -118 L-262 -116 L-270 -102 L-312 -98 Z', '#ff7a7a', 4); trazo('M-280 -84 L280 -84', null, 3)
      en(70, -160, () => { elipse(0, -8, 24, 26, PIEL, 4.5); trazo('M-25 -12 C-26 -42 22 -44 24 -14 C8 -24 -8 -22 -25 -12 Z', '#6b3b1f', 4.5); elipse(9, -10, 7, 8, '#fff', 3); elipse(11, -9, 3, 3, TINTA, 0) }) }
    for (const w of [-196, 200]) { elipse(w, -46, 52, 52, '#2d3038'); elipse(w, -46, 32, 32, '#dfe5ee'); for (let i = 0; i < 5; i++) { const a = i * 1.2566 + t * 16; linea([[w, -46], [w + Math.cos(a) * 30, -46 + Math.sin(a) * 30]], 7, '#8b95a7') } }
  }) }

  // --- letrero de neón
  const FUGA = [1, .1, 1, .2, 0, 1, .4, 1, 1]
  const enciende = (t, ini) => t < ini ? 0 : t < ini + .5 ? FUGA[Math.floor((t - ini) / .5 * 9)] : (hsh(Math.floor(t * 12)) > .975 ? .72 : 1)
  function tuboTexto(s, x, y, tam, c, k, max) {
    g.save(); g.font = `${tam}px Neon`; g.textAlign = 'center'; g.textBaseline = 'middle'; const an = g.measureText(s).width; g.translate(x, y); if (an > max) g.scale(max / an, max / an); g.lineJoin = g.lineCap = 'round'
    g.strokeStyle = '#120c18'; g.lineWidth = 26; g.strokeText(s, 0, 5)
    if (k > .02) { g.globalAlpha = k; g.shadowColor = c; for (const [b, w] of [[90, 20], [46, 18], [20, 15]]) { g.shadowBlur = b; g.strokeStyle = c; g.lineWidth = w; g.strokeText(s, 0, 0) } g.shadowBlur = 0; g.strokeStyle = cla(c, .30); g.lineWidth = 9; g.strokeText(s, 0, 0); g.fillStyle = '#fff'; g.fillText(s, 0, 0); g.strokeStyle = '#fff'; g.lineWidth = 2; g.strokeText(s, 0, 0) }
    else { g.strokeStyle = '#6b5a66'; g.lineWidth = 14; g.strokeText(s, 0, 0); g.fillStyle = '#93808c'; g.fillText(s, 0, 0) }
    g.restore()
  }
  function marcoNeon(x, y, w, h, r, c, k) { g.save(); g.beginPath(); g.roundRect(x, y, w, h, r); g.lineWidth = 9; g.strokeStyle = k > .02 ? c : '#6b5a66'; g.globalAlpha = Math.max(.35, k); if (k > .02) { g.shadowColor = c; g.shadowBlur = 40; g.stroke(); g.stroke() } else g.stroke(); g.shadowBlur = 0; if (k > .02) { g.lineWidth = 3.5; g.strokeStyle = '#fff'; g.stroke() } g.restore() }
  function letrero(t) {
    const k = enciende(t, .45), k2 = enciende(t, 1.0), dos = B.letrero.split('|'), x = 120, w = 840, y = 262, h = 300
    if (k > .1) { const gr = g.createRadialGradient(540, 420, 80, 540, 420, 760); gr.addColorStop(0, B.neon + 'aa'); gr.addColorStop(1, B.neon + '00'); g.save(); g.globalAlpha = .55 * k; g.globalCompositeOperation = 'screen'; g.fillStyle = gr; g.fillRect(-300, -400, 1700, 1700); g.restore() }
    for (const q of [200, 880]) { linea([[q, y - 40], [q, y + 8]], 14); linea([[q, y - 40], [q, y + 8]], 6, '#8b95a7') }
    rect(x + 8, y + 12, w, h, 'rgba(43,26,22,.35)', 0, 34); rect(x, y, w, h, '#1c1430', 7, 34); marcoNeon(x + 22, y + 22, w - 44, h - 44, 22, B.neon2, k2)
    if (dos.length > 1) { tuboTexto(dos[0], 540, y + 92, 118, B.neon, k, 700); tuboTexto(dos[1], 540, y + 206, 128, B.neon, enciende(t, .62), 720) } else tuboTexto(dos[0], 540, y + h / 2 + 4, 176, B.neon, k, 720)
    // Telegram (o la web, si la marca no tiene canal), en luminoso justo debajo
    const hay = !!B.telegram, dice = hay ? B.telegram : B.web, s = rebote((t - 1.3) / .7), late = D.t_telegram != null ? tramo(t, D.t_telegram, D.t_telegram + .15) * (1 - tramo(t, D.t_telegram + 1.7, D.t_telegram + 2.1)) : 0
    if (t > 1.3) en(540, 634, () => { const c = hay ? '#229ed9' : B.toldo; if (late) { g.save(); g.shadowColor = '#7fd6ff'; g.shadowBlur = 70 * late; rect(-420, -52, 840, 104, c, 7, 52); g.restore() }
      rect(-420, -52, 840, 104, c, 7, 52); rect(-404, -40, 808, 30, 'rgba(255,255,255,.22)', 0, 16)
      if (hay) { elipse(-352, 0, 42, 42, '#fff', 5); trazo('M-376 -1 L-326 -22 L-336 24 L-354 11 L-363 20 L-364 5 Z', '#229ed9', 0); trazo('M-364 5 L-334 -14 L-354 11', '#8fd0f0', 0); texto(dice, 46, 3, 74, '#fff', {b: 12, bc: '#0f5f8a', max: 690}) } else texto(dice, 0, 3, 74, '#fff', {b: 12, max: 780}) }, s * (1 + .07 * late * (1 + .4 * Math.sin(t * 14))))
  }

  function tienda(t) {
    const S = 1262 // suelo de la fachada
    casa(-520, S, 300, 800, '#ffd9c2', {cont: '#3f9a6a', s: 1}); casa(-226, S, 300, 940, '#ffffff', {cont: '#2f86b5'}); casa(1012, S, 310, 880, '#ffe2b8', {cont: '#b5533c', s: 1}); casa(1316, S, 330, 760, '#ffffff', {cont: '#4a69b0'}); casa(-860, S, 340, 900, '#fff6e4', {cont: '#b5533c'}); casa(1640, S, 330, 930, '#ffd9c2', {cont: '#2f86b5'})
    // edificio
    rect(62, 196, 956, S - 196, B.pared, 7); g.fillStyle = 'rgba(120,70,60,.10)'; g.fillRect(930, 200, 84, S - 204)
    for (const [a, b] of [[84, 1010], [960, 720], [90, 740], [950, 1180], [86, 1210]]) { rect(a, b, 34, 15, null, 3); rect(a + 18, b + 15, 34, 15, null, 3) }
    poli([[36, 204], [1044, 204], [1006, 128], [74, 128]], '#e8743b', 7); for (let i = 96; i < 1010; i += 34) linea([[i, 134], [i + (i - 540) * .05, 198]], 4, '#b04c1f'); rect(30, 198, 1020, 24, '#fff', 6, 6)
    // escaparate
    rect(112, 806, 500, 396, '#fff', 6, 8); rect(130, 824, 464, 360, '#ffe9a8', 6); g.save(); g.beginPath(); g.rect(133, 827, 458, 354); g.clip()
    g.fillStyle = '#ffd98a'; g.fillRect(130, 1000, 464, 200); for (let i = 0; i < 2; i++) rect(120, 992 + i * 172, 484, 15, '#c98b4e', 5)
    B.escaparate.forEach((a, i) => { const x = 250 + (i % 2) * 232, y = 934 + (i >> 1) * 172, b = Math.max(0, Math.sin(t * 5 + i * 1.7)) * 9; en(x - 16, y - b, art[a], 1.06) })
    B.escaparate.forEach((a, i) => etiqueta(322 + (i % 2) * 226, 870 + (i >> 1) * 172, '¡CHOLLO!', '#ffd23f', -.10 + .05 * Math.sin(t * 4 + i)))
    g.fillStyle = 'rgba(255,255,255,.30)'; g.beginPath(); g.moveTo(150, 1190); g.lineTo(330, 820); g.lineTo(390, 820); g.lineTo(210, 1190); g.fill(); g.restore(); rect(130, 824, 464, 360, null, 6); linea([[362, 826], [362, 1182]], 6)
    rect(100, 1198, 524, 26, '#fff', 6, 5)
    // puerta: se abre cuando llega un cliente
    const ab = D.puerta(t); rect(668, 806, 262, S - 806, '#fff', 6, 8); g.save(); g.beginPath(); g.rect(690, 828, 218, S - 828); g.clip(); g.fillStyle = '#ffdf8e'; g.fillRect(690, 828, 218, 440); g.fillStyle = '#f5c25c'; g.fillRect(690, 1190, 218, 80); rect(716, 930, 170, 12, '#c98b4e', 4); rect(716, 1030, 170, 12, '#c98b4e', 4); for (let i = 0; i < 4; i++) { rect(724 + i * 40, 894, 28, 34, [B.neon, '#4fc3ff', B.neon2, '#57bd55'][i], 4); rect(724 + i * 40, 996, 28, 32, ['#ffd23f', '#7a4fb0', '#57bd55', B.neon][i], 4) }
    D.dentro(t); g.restore()
    const wp = 218 * (1 - .80 * ab); g.save(); g.beginPath(); g.rect(684, 822, 232, S - 822); g.clip(); poli([[690, 828], [690 + wp, 828 - 20 * ab], [690 + wp, S + 26 * ab], [690, S]], B.puerta, 6); const m = q => 690 + wp * q; poli([[m(.14), 860], [m(.86), 858], [m(.86), 1130], [m(.14), 1128]], '#bfe6ff', 5); if (ab < .3) { en(m(.5), 960, () => { linea([[-40, -34], [0, -62], [40, -34]], 4); rect(-74, -34, 148, 60, '#fff', 5, 8); texto('ABIERTO', 0, -2, 34, '#2f9a4a') }, 1 - ab, 1, Math.sin(t * 3) * .05) } elipse(m(.88), 1170, 9, 9, '#ffd23f', 4); g.restore()
    rect(690, 828, 218, S - 828, null, 6); rect(660, S - 10, 278, 20, '#cbb8a0', 6, 4)
    // toldo
    const n = 12, ax = 84, aw = 912, on = i => Math.sin(t * 2.2 + i) * 3; for (let i = 0; i < n; i++) { const a = ax + aw * i / n, b = ax + aw * (i + 1) / n, p = q => 540 + (q - 540) * .95, c = i % 2 ? '#fff' : B.toldo; poli([[p(a), 706], [p(b), 706], [b, 786], [a, 786]], c, 5); g.beginPath(); g.moveTo(a, 786); g.lineTo(b, 786); g.lineTo(b, 812 + on(i)); g.arc((a + b) / 2, 812 + on(i), (b - a) / 2, 0, Math.PI); g.closePath(); pinta(c, 5) }
    if (B.telegram) { rect(300, 726, 480, 74, '#fff', 5, 14); texto(B.web, 540, 765, 58, osc(B.toldo, .1), {max: 440}) }
    // farolas y macetas
    en(640, S, () => { trazo('M-24 0 L-32 -56 L32 -56 L24 0 Z', '#c9653a'); for (const [a, b, r] of [[-20, -74, 24], [16, -78, 26], [0, -106, 26]]) elipse(a, b, r, r, '#57bd55'); for (const [a, b] of [[-22, -84], [12, -112], [24, -76], [-2, -72]]) elipse(a, b, 7, 7, '#ff4f7b', 3) }, .86)
    letrero(t)
  }
  function calle(t) {
    rect(-1300, 1262, 3700, 118, '#e6d3b4', 6); for (let i = -1200; i < 2300; i += 150) linea([[i, 1266], [i - 34, 1376]], 3.5, '#c4ab86'); linea([[-1300, 1316], [2400, 1316]], 3.5, '#c4ab86')
    rect(-1300, 1376, 3700, 30, '#cbb693', 6); rect(-1300, 1406, 3700, 420, '#7d7a92', 6); g.fillStyle = '#8b88a0'; g.fillRect(-1300, 1409, 3700, 50); for (let i = -1200; i < 2300; i += 260) rect(i, 1604, 140, 20, '#ffe9a8', 0, 6)
    rect(-1300, 1800, 3700, 34, '#e6d3b4', 6); rect(-1300, 1834, 3700, 1200, '#ffe0a0', 6); for (let i = 0; i < 90; i++) elipse(-1100 + hsh(i) * 3200, 1860 + hsh(i + 50) * 700, 5, 3, '#e2b96f', 0)
    trazo('M-1300 2250 C-1100 2200 -900 2290 -700 2240 C-400 2190 -200 2290 60 2240 C300 2200 520 2290 760 2240 C1000 2200 1300 2290 1500 2240 C1800 2200 2000 2280 2400 2240 L2400 3300 L-1300 3300 Z', '#fff'); trazo('M-1300 2290 C-1100 2240 -900 2330 -700 2280 C-400 2230 -200 2330 60 2280 C300 2240 520 2330 760 2280 C1000 2240 1300 2330 1500 2280 C1800 2240 2000 2320 2400 2280 L2400 3300 L-1300 3300 Z', '#2ea7e0', 0)
  }

  // --- guion de los personajes (segundos desde que empieza el dibujo)
  const V = 205, paso = d => d / 92 * Math.PI * .98
  const quien = {
    juan: {ropa: '#2f86b5', pantalon: '#5a4a3a', pelo: 'gorra', barriga: 14, ancho: 44, bigote: true, cpelo: '#5b3a28'},
    lola: {ropa: '#ff7ab0', falda: true, pelo: 'rizos', cpelo: '#c2491d', pestañas: true, zapato: '#e3263a'},
    abuela: {ropa: '#7a4fb0', falda: true, pelo: 'moño', cpelo: '#d9d9e6', gafas: true, s: .9, zapato: '#3b3f4a'},
    papa: {ropa: '#57bd55', pantalon: '#3b4a6b', pelo: 'corto', barba: true, rayas: true},
    nina: {ropa: '#ffd23f', falda: true, pelo: 'coleta', cpelo: '#3a2218', s: .62, pestañas: true},
    joven: {ropa: '#ff8a1f', pantalon: '#3b3f4a', pelo: 'melena', cpelo: '#2a5bd7', manga: 'larga', zapato: '#fff'},
    tendero: {ropa: '#3b4a6b', pantalon: '#3b3f4a', pelo: 'calvo', cpelo: '#6b3b1f', delantal: true, gafas: true, bigote: true}
  }
  const PUERTA = 800
  const llega = (o, t, x0, x1, t0, y, extra = {}) => { // camina de x0 a x1
    const dir = Math.sign(x1 - x0), d = Math.min(Math.abs(x1 - x0), Math.max(0, (t - t0) * (extra.v || V))), fin = d >= Math.abs(x1 - x0); return {x: x0 + dir * d, y, o: {...o, dir, f: paso(d) / (o.s || 1), anda: !fin}, fin} }
  function clienteEntra(o, t, x0, t0, y, dibuja) {
    const a = llega(o, t, x0, PUERTA, t0, y), tl = t0 + Math.abs(PUERTA - x0) / V, u = tramo(t, tl, tl + .55); if (dibuja === 'fuera' && !u) persona(a.x, a.y, a.o)
    if (dibuja === 'dentro' && u && u < 1) { g.save(); persona(PUERTA - 6 * u, y - 62 * u, {...o, dir: a.o.dir, f: paso(400 + u * 120), s: 1 - .16 * u}); g.restore() } return tl }
  const ENTRADAS = [['juan', -90, .3, 1338], ['joven', 1560, 3.2, 1346]]
  function preparar(b) { B = b; D = {
    t_telegram: b.t_telegram ?? null,
    llegadas: ENTRADAS.map(e => e[2] + Math.abs(PUERTA - e[1]) / V),
    puerta(t) { return Math.max(...D.llegadas.map(a => tramo(t, a - .35, a - .1) * (1 - tramo(t, a + .65, a + .95))), tramo(t, D.llegadas[1] - .35, D.llegadas[1])) },
    dentro(t) { for (const [n, x, t0, y] of ENTRADAS) clienteEntra(quien[n], t, x, t0, y, 'dentro'); const s = tramo(t, D.llegadas[1] + .5, D.llegadas[1] + .9); if (s) persona(796, 1330 - 36 * (1 - s), {...quien.tendero, dir: -1, anda: false, s: .84 + .12 * s, brazo: 2.05 + Math.sin(t * 11) * .3, codo: .5, boca: .75}) } } }

  function dibujar(ctx, t, R) {
    g = ctx; T = t; D.t_telegram = R.t_telegram != null ? R.t_telegram - R.corte : null
    const z = .50 + .50 * suave(t / 1.9 * .5 + .5) * 2 - .50 + .035 * tramo(t, 1.2, 8.6), cy = 760
    g.save(); g.translate(540, 760); g.scale(z, z); g.translate(-540, -cy)
    fondo(t); calle(t); palmera(-300, 1300, 1.7, t); palmera(1420, 1300, 1.8, t + 1); tienda(t)
    // detrás: abuela con carrito y papá con la niña; delante: los que entran, el perro y el coche
    const tab = {...quien.abuela}, a = llega(tab, t, 1240, -500, .1, 1322, {v: 150}); if (a.x < 1130) { carrito(a.x + 84, 1322, -1); persona(a.x, a.y, {...a.o, brazo: -.7, codo: -.2}) }
    const p = llega(quien.papa, t, -520, 212, .0, 1350, {v: 235}), n = llega(quien.nina, t, -420, 330, .0, 1356, {v: 235}), mira = tramo(t, 3.3, 3.6)
    persona(p.x, p.y, {...p.o, mira: p.fin ? mira : 0, boca: p.fin ? .6 : 0, brazo: p.fin ? 2.1 : undefined, codo: p.fin ? .1 : undefined}); const sal = n.fin ? Math.abs(Math.sin(t * 7.5)) * 34 : 0; persona(n.x, n.y - sal, {...n.o, mira: n.fin ? 1 : 0, boca: n.fin ? .9 : 0, brazo: n.fin ? 2.2 + Math.sin(t * 15) * .2 : undefined, codo: n.fin ? .1 : undefined})
    const l = llega(quien.lola, t, 1720, 985, 1.5, 1362, {v: 190}); persona(l.x, l.y, {...l.o, bolsa: !l.fin, mira: l.fin ? 1 : 0, boca: l.fin ? .7 : 0, brazo: l.fin ? 2.0 : undefined, codo: l.fin ? .1 : undefined})
    for (const [q, x, t0, y] of ENTRADAS) clienteEntra(quien[q], t, x, t0, y, 'fuera')
    const pd = Math.max(0, t - 2.2) * 300; if (pd && pd < 2300) perro(-500 + pd, 1372, paso(pd) * 1.7)
    const cx = -900 + Math.max(0, t - .9) * 1050; if (cx > -880 && cx < 2300) coche(cx, 1700, t)
    g.restore()
  }
  return {preparar, dibujar}
})()
