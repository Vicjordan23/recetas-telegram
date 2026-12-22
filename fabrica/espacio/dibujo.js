// La tienda y su calle, en dibujo animado: todo son trazos vectoriales propios (ni imágenes ni personajes de terceros).
const Tienda = (() => {
  const TINTA = '#1d1218', PIEL = '#ffd81f', PIEL2 = '#f0bd12'
  let g, B, T, D, E = {lugar: 'sol', ambiente: 'dia', gag: 'perro', semilla: 1}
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

  // --- ambiente y paisaje
  const AMB = {
    dia: {cielo: ['#2f9df2', '#7cd0ff', '#d4f3ff'], monte: ['#8edb74', '#6cc65c']},
    tarde: {cielo: ['#6d55d8', '#ff86b4', '#ffe08a'], monte: ['#d99a7a', '#b97a86'], capa: '#ffd2b4', luces: .55},
    noche: {cielo: ['#1c2a8a', '#4a50c8', '#a884e6'], monte: ['#5a6ab8', '#4a569e'], capa: '#8385d6', luces: 1},
    lluvia: {cielo: ['#7f92bd', '#a9b9d8', '#d5deee'], monte: ['#8fb09a', '#7a9c8c'], capa: '#c3cce6', luces: .6},
    nieve: {cielo: ['#8fb4e6', '#bfd6f6', '#eef5ff'], monte: ['#f4f9ff', '#dfeafa'], capa: '#e6edff', luces: .35}
  }
  const amb = () => AMB[E.ambiente]
  const SUELO = () => E.ambiente === 'nieve' ? {acera: '#f3f7ff', calzada: '#a3a6c2'} : {acera: E.lugar === 'mayor' ? '#e9d2c4' : '#dcd3e6', calzada: '#85809e'}
  const TEJADO = {mayor: '#6f7ba6', sol: '#e8743b', santaana: '#c85a72'}
  const PARED = {mayor: ['#e2705c', '#d95f52', '#ea806a'], sol: ['#ffd7a6', '#f9b9cf', '#ffe9b8'], santaana: ['#c9b6f2', '#b5e6cf', '#ffc3b0']}
  function nube(x, y, s) { en(x, y, () => { trazo('M-150 40 C-205 40 -205 -20 -150 -22 C-150 -75 -80 -92 -52 -58 C-30 -112 60 -112 74 -52 C120 -78 170 -40 150 -8 C195 0 190 42 150 40 Z', '#fff', 0); trazo('M-150 40 C-190 40 -196 14 -180 -2 C-150 26 60 30 176 10 C186 30 172 42 150 40 Z', '#c9c6f2', 0) }, s) }
  function casa(x, y, w, h, c, o = {}) { // y = suelo; balcones de forja, como en el centro de Madrid
    const te = o.tejado || TEJADO[E.lugar]
    rect(x, y - h, w, h, c); g.fillStyle = 'rgba(80,40,120,.13)'; g.fillRect(x + w * .8, y - h, w * .2, h)
    poli([[x - 14, y - h + 6], [x + w + 14, y - h + 6], [x + w - 12, y - h - 46], [x + 12, y - h - 46]], E.ambiente === 'nieve' ? '#fbfdff' : te); rect(x - 16, y - h + 2, w + 32, 16, '#fff', 5, 4)
    const nx = Math.max(1, Math.round(w / 112)), ny = Math.max(1, Math.floor((h - 90) / 178))
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const cx = x + w * (i + .5) / nx, cy = y - h + 58 + j * 178, enc = amb().luces > .5 && hsh(i * 7 + j * 3 + x) > .35
      rect(cx - 30, cy - 7, 60, 122, '#fff', 4); rect(cx - 22, cy, 44, 112, enc ? '#ffe873' : '#6d8fc4', 4); if (!enc) poli([[cx - 20, cy + 2], [cx + 6, cy + 2], [cx - 20, cy + 50]], '#b6d6f4', 0); linea([[cx, cy], [cx, cy + 112]], 4, '#fff')
      rect(cx - 44, cy + 112, 88, 10, '#fff', 4); rect(cx - 40, cy + 66, 80, 46, null, 4); for (let k = 1; k < 7; k++) linea([[cx - 40 + k * 11.4, cy + 66], [cx - 40 + k * 11.4, cy + 112]], 3)
      if ((i + j + (o.s || 0)) % 3 === 0) for (let k = 0; k < 7; k++) elipse(cx - 37 + k * 12.5, cy + 66 - (k % 2) * 6, 9, 9, ['#ff4f7b', '#57c95a', '#ff8fbd'][k % 3], 3) }
  }
  function chapitel(x, y, s = 1) { en(x, y, () => { rect(-46, -150, 92, 152, PARED.mayor[0]); for (const q of [-20, 20]) rect(q - 11, -118, 22, 54, '#6d8fc4', 4); rect(-54, -160, 108, 16, '#fff', 5, 3); poli([[-50, -160], [50, -160], [12, -290], [-12, -290]], '#5b678f'); poli([[-12, -290], [12, -290], [0, -380]], '#5b678f'); elipse(0, -386, 8, 8, '#ffd23f', 4); linea([[0, -394], [0, -420]], 5) }, s) }
  function lejos(t) { // al fondo, la silueta de la ciudad; en medio, lo que se reconoce de cada plaza
    const lila = mezcla(amb().monte[1], '#b6a6e8', .7), l2 = osc(lila, .12)
    for (const [x, w, h] of [[-980, 110, 1000], [-840, 90, 1080], [1700, 100, 1060], [1830, 120, 980]]) { rect(x, 1200 - h, w, h, lila, 5); for (let k = 0; k < 9; k++) linea([[x + 10, 1240 - h + k * 60], [x + w - 10, 1240 - h + k * 60]], 4, l2) }
    if (E.lugar === 'mayor') { rect(-700, 260, 2500, 1000, PARED.mayor[1]); poli([[-720, 266], [1820, 266], [1780, 190], [-680, 190]], '#5b678f'); for (let i = 0; i < 24; i++) { rect(-660 + i * 104, 330, 44, 92, '#fff', 4); rect(-653 + i * 104, 337, 30, 80, '#6d8fc4', 3) } chapitel(-70, 230, 1.15); chapitel(1160, 230, 1.15) }
    if (E.lugar === 'sol') { rect(-760, 330, 760, 900, '#fff0cf'); poli([[-780, 336], [20, 336], [-10, 270], [-750, 270]], '#c8553c'); for (let i = 0; i < 7; i++) { rect(-715 + i * 104, 390, 48, 100, '#fff', 4); rect(-707 + i * 104, 398, 32, 86, '#6d8fc4', 3) }
      en(-370, 270, () => { rect(-92, -210, 184, 212, '#ffe2a0'); rect(-104, -222, 208, 18, '#fff', 5, 4); elipse(0, -110, 66, 66, '#fff', 7); for (let i = 0; i < 12; i++) linea([[Math.sin(i * .5236) * 50, -110 - Math.cos(i * .5236) * 50], [Math.sin(i * .5236) * 58, -110 - Math.cos(i * .5236) * 58]], 4); linea([[0, -110], [Math.sin(t * .9) * 48, -110 - Math.cos(t * .9) * 48]], 6); linea([[0, -110], [22, -134]], 8); rect(-46, -300, 92, 80, '#ffe2a0'); elipse(0, -262, 22, 26, '#8c5a3a', 4); trazo('M-58 -300 C-50 -360 50 -360 58 -300 Z', '#c8553c'); linea([[0, -346], [0, -400]], 6); elipse(0, -350, 10, 10, '#ffd23f', 4) })
      rect(1100, 250, 520, 1000, '#f9b9cf'); en(1240, 250, () => { rect(-70, -120, 140, 122, '#fff'); trazo('M-80 -120 C-76 -230 76 -230 80 -120 Z', '#5b678f'); for (const q of [-40, 0, 40]) linea([[q * .5, -200], [q, -122]], 3, '#ffd23f'); linea([[0, -200], [0, -262]], 6); elipse(0, -262, 9, 9, '#ffd23f', 4) }) }
    if (E.lugar === 'santaana') { rect(-660, 240, 620, 1000, '#fff'); poli([[-680, 246], [-20, 246], [-60, 176], [-640, 176]], '#c85a72'); for (let j = 0; j < 2; j++) for (let i = 0; i < 6; i++) { rect(-620 + i * 100, 300 + j * 150, 54, 104, '#c9b6f2', 4, 20); rect(-611 + i * 100, 312 + j * 150, 36, 90, '#6d8fc4', 3, 16) }
      en(-350, 180, () => { rect(-64, -150, 128, 152, '#fff'); for (const q of [-28, 28]) rect(q - 14, -120, 28, 70, '#6d8fc4', 4, 14); trazo('M-76 -150 C-60 -230 60 -230 76 -150 Z', '#c85a72'); linea([[0, -206], [0, -270]], 6); poli([[0, -270], [52, -254], [0, -238]], '#ffd23f', 4) }); rect(1080, 300, 560, 950, '#b5e6cf'); poli([[1060, 306], [1660, 306], [1630, 240], [1090, 240]], '#c85a72') }
  }
  function fondo(t) {
    const A = amb(), gr = g.createLinearGradient(0, -900, 0, 900); A.cielo.forEach((c, i) => gr.addColorStop([0, .6, 1][i], c)); g.fillStyle = gr; g.fillRect(-1200, -1500, 3500, 3000)
    if (E.ambiente === 'noche') { for (let i = 0; i < 90; i++) { const r = 2 + hsh(i + 200) * 4 * (.6 + .4 * Math.sin(t * 4 + i)); elipse(-1100 + hsh(i) * 3300, -1000 + hsh(i + 77) * 1250, r, r, '#fff', 0) } }
    else if (E.ambiente === 'dia') { elipse(1010, 40, 88, 88, '#ffe45c', 0); elipse(1010, 40, 66, 66, '#fff6b8', 0) } else if (E.ambiente === 'tarde') { elipse(960, 90, 130, 130, '#ffb35c', 0); elipse(960, 90, 100, 100, '#ffe08a', 0) }
    if (E.ambiente !== 'noche') for (const [x, v, y, s] of [[250, 14, 40, 1], [820, 9, 60, .72], [-330, 12, -120, 1.5], [1400, 10, -250, 1.6], [480, 8, -420, 1.7], [-700, 9, -520, 1.9]]) nube(x + t * v, y, s)
    trazo('M-1200 900 C-900 420 -560 380 -260 560 C-40 330 250 250 520 430 C760 230 1100 300 1330 520 C1600 360 1900 470 2300 900 Z', A.monte[0]); lejos(t)
  }
  function vecinos(S) { const p = PARED[E.lugar]; casa(-860, S, 340, 860, p[2], {s: 2}); casa(-520, S, 300, 760, p[1], {s: 1}); casa(-226, S, 300, 900, p[0]); casa(1012, S, 310, 860, p[1], {s: 1}); casa(1316, S, 330, 760, p[2]); casa(1640, S, 330, 900, p[0], {s: 2}) }
  const PLACA = {mayor: 'PLAZA MAYOR', sol: 'PUERTA DEL SOL', santaana: 'PLAZA DE SANTA ANA'}
  function placa() { en(-76, 430, () => { rect(-104, -50, 208, 100, '#fff', 6, 5); rect(-94, -40, 188, 80, null, 3, 3); const p = PLACA[E.lugar].split(' '); texto(p.slice(0, -1).join(' '), 0, -17, 24, '#2346a8', {max: 170}); texto(p.pop(), 0, 17, 38, '#2346a8', {max: 172}) }) }
  function arbol(x, y, s, t) { en(x, y, () => { trazo('M-20 0 C-12 -110 -18 -190 -34 -250 L-12 -262 L0 -210 L14 -270 L34 -262 C18 -190 14 -100 22 0 Z', '#a8764a'); if (E.ambiente === 'nieve') { linea([[-20, -240], [-90, -330]], 12); linea([[20, -250], [80, -350]], 12); linea([[0, -230], [0, -380]], 12); linea([[-20, -246], [-86, -334]], 5, '#fff'); linea([[24, -258], [76, -352]], 5, '#fff'); return }
    const v = Math.sin(t * 1.5 + x) * 5, c = E.ambiente === 'tarde' ? ['#f2a53a', '#ffc24d'] : ['#3fae4e', '#63cc5b']; trazo(`M${-150 + v} -260 C${-200 + v} -340 ${-130 + v} -420 ${-80 + v} -410 C${-50 + v} -490 ${70 + v} -490 ${90 + v} -412 C${160 + v} -410 ${190 + v} -320 ${146 + v} -262 C100 -226 -110 -222 ${-150 + v} -260 Z`, c[0]); trazo(`M${-90 + v} -330 C${-90 + v} -400 ${40 + v} -430 ${70 + v} -360 C${40 + v} -376 ${-40 + v} -376 ${-90 + v} -330 Z`, c[1], 0) }, s) }
  const FAROLAS = [[40, 1290, .92], [1052, 1290, .92], [-560, 1290, 1.05], [1600, 1290, 1.05]]
  function farola(x, y, s) { en(x, y, () => { trazo('M-22 0 L-14 -40 L14 -40 L22 0 Z', '#2f6b52'); rect(-7, -400, 14, 362, '#2f6b52', 5, 4); elipse(0, -210, 13, 9, '#2f6b52', 4); poli([[-20, -404], [20, -404], [32, -478], [-32, -478]], amb().luces > .3 ? '#fff3a0' : '#eaf6ff'); linea([[0, -404], [0, -478]], 4); poli([[-40, -478], [40, -478], [0, -512]], '#2f6b52'); elipse(0, -518, 7, 7, '#2f6b52', 4) }, s) }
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

  // --- gente: piel amarilla, ojos saltones que se tocan y morro salido; todos son personajes inventados aquí
  function mano(x, y, giro, abierta) { // cuatro dedos
    en(x, y, () => { const d = abierta ? [[-.55, 21], [0, 24], [.55, 21], [1.5, 17]] : [[1.3, 11]]; for (const [m, c] of [[17, TINTA], [9, PIEL]]) { for (const [a, l] of d) linea([[0, 0], [Math.sin(a) * l, Math.cos(a) * l]], m, c); elipse(0, 2, m === 17 ? 15 : 11, m === 17 ? 15 : 11, c, 0) } }, 1, 1, giro) }
  function cabeza(o) {
    const p = o.pelo || 'corto', cp = o.cpelo || '#6b3b1f', mira = o.mira || 0, boca = o.boca || 0, ho = o.cgorra || B.neon
    if (p === 'melena') trazo('M-34 -112 C-78 -70 -70 10 -46 26 C-20 34 14 22 10 -20 Z', cp)
    if (p === 'coleta') { trazo('M-36 -104 C-104 -128 -112 -40 -78 -10 C-76 -48 -58 -66 -34 -72 Z', cp); elipse(-42, -92, 9, 12, '#ff4f9a', 4) }
    if (p === 'coletas') { trazo('M-30 -96 C-86 -110 -92 -50 -66 -26 C-62 -52 -46 -62 -28 -66 Z', cp); elipse(-36, -84, 8, 11, '#ff4f9a', 4) }
    if (p === 'moño') { elipse(-14, -152, 30, 26, cp); elipse(-14, -132, 22, 7, '#ff4f9a', 4) }
    if (p === 'afro') elipse(-6, -112, 72, 66, cp)
    if (p === 'rizos') for (const [a, b, r] of [[-44, -30, 17], [-50, -56, 19], [-50, -86, 20]]) elipse(a, b, r, r, cp)
    trazo('M-20 8 L-22 -18 C-42 -34 -42 -70 -38 -94 C-34 -124 -8 -132 12 -130 C38 -128 46 -110 45 -90 L46 -54 C62 -50 68 -34 56 -25 C62 -10 44 3 20 2 L18 10 Z', PIEL)
    elipse(-26, -52, 11, 13, PIEL, 4.5); trazo('M-32 -56 C-26 -62 -20 -54 -27 -50', null, 3)
    const visera = c => trazo('M-42 -78 C-54 -128 -20 -150 12 -146 C46 -144 58 -120 48 -98 C28 -110 2 -110 -12 -98 C-20 -88 -24 -76 -27 -64 Z', c)
    if (['corto', 'melena', 'coleta', 'coletas', 'moño'].includes(p)) visera(cp)
    if (p === 'rizos') for (const [a, b, r] of [[-36, -112, 20], [-14, -132, 21], [14, -138, 20], [38, -122, 18]]) elipse(a, b, r, r, cp)
    if (p === 'afro') trazo('M-40 -70 C-58 -120 -20 -160 14 -152 C50 -146 62 -118 47 -98 C28 -112 0 -112 -12 -98 C-20 -88 -24 -74 -26 -62 Z', cp, 0)
    if (p === 'tupe') trazo('M-42 -64 C-50 -110 -40 -130 -20 -134 C-30 -176 60 -184 76 -132 C80 -112 64 -100 46 -100 C28 -112 2 -112 -12 -98 C-20 -88 -24 -76 -27 -58 Z', cp)
    if (p === 'flequillo') trazo('M-46 -40 C-60 -120 -24 -150 10 -148 C46 -148 62 -120 52 -92 C30 -100 6 -100 -16 -90 L-22 -38 Z', cp)
    if (p === 'calva') { trazo('M-39 -84 C-58 -70 -56 -34 -34 -26 C-28 -40 -24 -56 -26 -70 Z', cp); trazo('M-10 -116 C0 -122 12 -122 18 -118', '#fff', 0) }
    if (p === 'gorra') { trazo('M-42 -84 C-46 -150 46 -158 48 -98 C20 -106 -16 -104 -42 -84 Z', ho); trazo('M22 -104 C56 -116 92 -106 96 -94 C74 -88 44 -90 20 -92 Z', osc(ho, .2)); trazo('M-39 -86 C-50 -70 -46 -46 -36 -42 L-26 -66 Z', cp) }
    if (p === 'parpusa') { trazo('M-50 -92 C-62 -138 56 -160 68 -112 C62 -96 34 -100 10 -100 C-14 -100 -34 -92 -50 -92 Z', '#e9e4ee'); g.save(); g.clip(new Path2D('M-50 -92 C-62 -138 56 -160 68 -112 C62 -96 34 -100 10 -100 C-14 -100 -34 -92 -50 -92 Z')); for (let i = -5; i < 8; i++) { linea([[i * 14, -160], [i * 14 - 10, -80]], 3, '#8f86a8'); linea([[-70, -160 + (i + 5) * 12], [80, -160 + (i + 5) * 12]], 3, '#8f86a8') } g.restore(); trazo('M30 -106 C56 -112 82 -106 84 -98 C66 -92 44 -94 30 -98 Z', '#8f86a8'); trazo('M-39 -86 C-50 -70 -46 -46 -36 -42 L-26 -66 Z', cp) }
    if (p === 'pañuelo') { trazo('M-46 -20 C-62 -120 -24 -154 14 -148 C50 -144 60 -116 47 -100 C24 -112 0 -108 -10 -94 C-20 -70 -16 -30 -10 0 C-28 8 -44 0 -46 -20 Z', '#fff'); elipse(-6, -148, 14, 13, '#f0304a'); elipse(12, -154, 12, 11, '#ff5a70') }
    if (p === 'cocinero') { trazo('M-40 -96 L-42 -132 C-84 -150 -62 -206 -20 -190 C0 -218 50 -210 48 -184 C86 -180 76 -136 48 -132 L46 -100 C20 -110 -16 -108 -40 -96 Z', '#fff'); trazo('M-39 -86 C-50 -70 -46 -46 -36 -42 L-26 -66 Z', cp) }
    if (p === 'navidad') { trazo('M-44 -96 C-40 -170 10 -186 -50 -196 C10 -214 60 -170 50 -100 Z', '#e3263a'); rect(-52, -112, 108, 22, '#fff', 5, 11); elipse(-54, -192, 14, 14, '#fff') }
    if (o.casco) { g.save(); g.globalAlpha = .28; elipse(8, -66, 92, 92, '#bfe9ff', 0); g.restore() }
    // ojos, con el párpado que sube y baja
    const cierra = hsh(Math.floor(T * 2.2 + (o.n || 0) * 3.1)) > .92 && !mira, par = o.parpado || 0
    for (const [a, b, r] of [[38, -80, 18], [9, -78, 21]]) { elipse(a, b, r, r, '#fff', 4.5); if (cierra) { elipse(a, b, r, r, PIEL, 4.5); linea([[a - r + 1, b + 3], [a + r - 1, b + 3]], 4) } else { if (par) { g.save(); g.beginPath(); g.ellipse(a, b, r, r, 0, 0, 7); g.clip(); rect(a - r - 4, b - r - 6, r * 2 + 8, r * par + 6, o.sombraojos || PIEL2, 4); g.restore(); elipse(a, b, r, r, null, 4.5) } elipse(a + 5 * (1 - mira) + 2 * mira, b + 1 - 9 * mira, 4.4, 4.8, TINTA, 0) } }
    if (o.pestañas) for (const [a, b, r] of [[38, -80, 18], [9, -78, 21]]) for (const q of [-.75, -.15, .45]) linea([[a + Math.sin(q) * r, b - Math.cos(q) * r], [a + Math.sin(q) * (r + 13), b - Math.cos(q) * (r + 13)]], 4)
    if (o.gafas) { elipse(9, -78, 25, 24, null, 6); elipse(41, -80, 22, 22, null, 6) }
    // nariz y morro
    trazo('M27 -64 C40 -70 66 -68 66 -56 C66 -45 46 -44 30 -49', PIEL, 4.5); trazo('M24 -62 C34 -68 34 -48 26 -49 Z', PIEL, 0)
    if (o.barba) trazo('M-30 -44 C-32 14 36 26 58 -8 C62 -20 60 -28 56 -30 C40 -38 20 -38 4 -32 C-8 -34 -18 -44 -30 -44 Z', cp)
    if (boca > .1) { const y = -30, b = 8 + boca * 26; trazo(`M8 ${y} C24 ${y + 5} 44 ${y + 4} 58 ${y - 1} C58 ${y + b * .9} 40 ${y + b + 6} 28 ${y + b + 4} C16 ${y + b} 8 ${y + b * .6} 8 ${y} Z`, '#7a1430', 4.5); g.save(); g.clip(new Path2D(`M8 ${y} C24 ${y + 5} 44 ${y + 4} 58 ${y - 1} C58 ${y + b * .9} 40 ${y + b + 6} 28 ${y + b + 4} C16 ${y + b} 8 ${y + b * .6} 8 ${y} Z`)); elipse(32, y + b + 6, 18, 12, '#ff6f86', 3); trazo(`M8 ${y - 6} L60 ${y - 8} L58 ${y + 7} C44 ${y + 11} 24 ${y + 11} 8 ${y + 6} Z`, '#fff', 3); g.restore() } else { trazo('M57 -28 C44 -15 24 -15 9 -29', null, 4.5); linea([[5, -33], [12, -27]], 4); linea([[36, -9], [45, -11]], 4) }
    if (o.bigote) trazo('M12 -36 C22 -48 34 -46 40 -40 C48 -46 62 -44 68 -32 C52 -28 28 -26 12 -36 Z', cp, 4)
    if (o.casco) { elipse(8, -66, 92, 92, null, 7); g.save(); g.globalAlpha = .8; trazo('M-54 -96 C-46 -122 -28 -138 -8 -142', null, 0); linea([[-56, -92], [-46, -112], [-30, -128]], 9, '#fff'); g.restore() }
  }
  function persona(x, y, o) {
    const {dir = 1, f = 0, anda = true, s = 1} = o, bob = anda ? Math.abs(Math.sin(f)) * 7 : Math.sin(T * 2.4 + x) * 1.5 - (o.salto || 0)
    if (o.sombra !== false) { g.save(); g.globalAlpha = .22; elipse(x, y + 4, 62 * s, 13 * s, '#30204a', 0); g.restore() }
    en(x, y, () => {
      const cad = -112 - bob + (anda ? 6 : 0), pa = o.pantalon || '#4a69b0', za = o.zapato || '#5b3a28', moja = E.ambiente === 'lluvia' && o.paraguas !== false && !o.casco && !(o.brazo != null && !anda)
      const pierna = (k, tono) => { const a = f + k * Math.PI, fx = anda ? 44 * Math.cos(a) : (k ? -17 : 17), fy = anda ? -Math.max(0, Math.sin(a)) * 26 : -(o.salto || 0), hx = k ? -10 : 10, dx = fx - hx, dy = fy - 12 - cad, d = Math.min(111, Math.hypot(dx, dy)), h = Math.sqrt(Math.max(0, 56 * 56 - d * d / 4)), mx = hx + dx / 2 + h * dy / (d || 1), my = cad + dy / 2 - h * dx / (d || 1)
        tubo([[hx, cad], [mx, my], [fx, fy - 12]], 27, o.falda || o.corto ? PIEL : tono); if (o.corto) tubo([[hx, cad], [mx, my]], 32, tono); en(fx, fy, () => trazo('M-18 -18 C-20 0 -16 3 0 3 L32 3 C40 -9 26 -17 12 -19 Z', za), 1, 1, anda ? -Math.max(0, Math.sin(a)) * .35 : 0) }
      const brazo = (k, tono) => { let a = anda ? Math.cos(f + (1 - k) * Math.PI) * .62 : .14, cod = o.codo ?? .5; if (k === 0 && o.brazo != null) a = o.brazo; if (k === 1 && o.brazo2 != null) { a = o.brazo2; cod = .15 } if (k === 0 && moja) { a = .7; cod = 1.7 } const hx = k ? -22 : 14, hy = -204 - bob, cx = hx + Math.sin(a) * 42, cy = hy + Math.cos(a) * 42, b = a + cod, mx = cx + Math.sin(b) * 40, my = cy + Math.cos(b) * 40
        if (k === 0 && moja) { linea([[mx + 4, my + 14], [mx + 4, my - 262]], 8); en(mx + 4, my - 250, () => { trazo('M-150 40 C-140 -60 -60 -96 0 -96 C60 -96 140 -60 150 40 C120 16 80 16 52 40 C30 16 -30 16 -52 40 C-80 16 -120 16 -150 40 Z', o.ropa); trazo('M-52 40 C-50 -30 -20 -80 0 -96 C20 -80 50 -30 52 40 C30 16 -30 16 -52 40 Z', cla(o.ropa, .35)) }) }
        tubo([[cx, cy], [mx, my]], 17, o.manga === 'larga' ? tono : PIEL); tubo([[hx, hy], [cx, cy]], 24, tono); mano(mx + Math.sin(b) * 6, my + Math.cos(b) * 6, -b, !anda && Math.cos(b) < .2)
        if (k === 0 && o.bolsa && !moja) en(mx, my + 8, () => { trazo('M-9 2 C-9 -20 12 -20 12 2', null, 4); rect(-25, 2, 54, 58, B.neon, 5, 4); en(2, 32, () => texto(B.letrero[0], 0, 0, 34, '#fff'), dir, 1) }) }
      const ro = o.ropa || '#e3263a', w = o.ancho || 42, bar = o.barriga ?? 8
      brazo(1, osc(ro, .18)); pierna(1, osc(pa, .2)); pierna(0, pa)
      const tronco = `M-26 ${-226 - bob} C${-w - 10} ${-200 - bob} ${-w - 8} -140 ${-w + 2} ${cad + 14} C-14 ${cad + 24} 14 ${cad + 24} ${w - 4} ${cad + 14} C${w + 8 + bar} -138 ${w + 2 + bar} ${-196 - bob} 22 ${-226 - bob} Z`
      if (o.falda) { trazo(`M${-w + 8} ${-224 - bob} C${-w - 2} -182 ${-w - 20} -120 ${-w - 26} -66 C-20 -56 20 -56 ${w + 26} -66 C${w + 18} -120 ${w} -182 ${w - 10} ${-224 - bob} Z`, ro); if (o.lunares) for (const [a, b] of [[-30, -170], [6, -186], [30, -160], [-10, -146], [-44, -116], [-14, -106], [24, -120], [48, -96], [4, -80]]) elipse(a, b - bob * .5, 7, 7, '#fff', 0) }
      else trazo(tronco, ro)
      if (o.rayas) { g.save(); g.clip(new Path2D(tronco)); for (let i = 0; i < 6; i++) linea([[-70, -210 + i * 22 - bob], [90, -210 + i * 22 - bob]], 8, '#fff'); g.restore(); trazo(tronco, null) }
      if (o.chaleco) { g.save(); g.clip(new Path2D(tronco)); poli([[2, -230 - bob], [30, -230 - bob], [22, -90], [6, -90]], '#fff', 4); g.restore(); trazo(tronco, null); elipse(-8, -186 - bob, 8, 8, '#f0304a', 4) }
      if (o.delantal) { rect(-20, -196 - bob, 52, 92, '#fff', 5, 8); en(6, -156 - bob, () => texto(B.letrero[0], 0, 0, 34, B.neon), dir, 1) }
      if (o.casco) { rect(-14, -186 - bob, 44, 30, '#c9d2e6', 4, 5); elipse(-4, -171 - bob, 5, 5, '#e3263a', 3); elipse(12, -171 - bob, 5, 5, '#57c95a', 3) }
      en(2, -226 - bob, () => cabeza({...o, n: x0(o)}))
      if (E.ambiente === 'nieve' && !o.casco) { trazo(`M-28 ${-228 - bob} C-10 ${-212 - bob} 20 ${-212 - bob} 32 ${-226 - bob} L30 ${-206 - bob} C14 ${-196 - bob} -14 ${-196 - bob} -30 ${-208 - bob} Z`, B.neon) }
      brazo(0, ro)
    }, s * dir, s)
  }
  const x0 = o => (o.ropa || '#1').charCodeAt(2) % 13
  function perro(x, y, f, dir = 1) { en(x, y, () => { const b = Math.abs(Math.sin(f)) * 4; for (const [k, hx] of [[0, 34], [1.6, 24], [3.1, -30], [4.7, -40]]) tubo([[hx, -38 - b], [hx + 14 * Math.cos(f + k), -4 - 9 * Math.max(0, Math.sin(f + k))]], 9, '#c98b4e'); en(-48, -58 - b, () => tubo([[0, 0], [-24, -26]], 8, '#c98b4e'), 1, 1, Math.sin(T * 18) * .4); trazo(`M-54 ${-50 - b} C-58 ${-82 - b} 20 ${-84 - b} 48 ${-76 - b} C58 ${-50 - b} 40 ${-30 - b} 0 ${-32 - b} C-30 ${-28 - b} -52 ${-30 - b} -54 ${-50 - b} Z`, '#d99a58'); trazo(`M34 ${-74 - b} C30 ${-116 - b} 70 ${-118 - b} 78 ${-94 - b} C104 ${-92 - b} 104 ${-70 - b} 80 ${-68 - b} C60 ${-60 - b} 40 ${-62 - b} 34 ${-74 - b} Z`, '#d99a58'); trazo(`M42 ${-106 - b} C22 ${-108 - b} 20 ${-72 - b} 36 ${-70 - b} C46 ${-76 - b} 50 ${-92 - b} 42 ${-106 - b} Z`, '#8f5a2b'); elipse(66, -94 - b, 7, 8, '#fff', 3.5); elipse(68, -93 - b, 3, 3, TINTA, 0); elipse(98, -86 - b, 6, 5, TINTA, 0); linea([[34, -66 - b], [50, -60 - b]], 8, B.neon) }, dir, 1) }
  function carrito(x, y, dir) { en(x, y, () => { linea([[-4, -40], [-44, -150]], 7); rect(-34, -108, 62, 92, '#7a4fb0', 5, 8); for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) elipse(-20 + i * 18, -92 + j * 20, 3.5, 3.5, '#ffd84a', 0); elipse(-4, -8, 15, 15, '#2d3038'); elipse(-4, -8, 5, 5, '#fff', 0); trazo('M-10 -108 C-16 -140 0 -150 4 -140 C14 -156 26 -140 16 -108 Z', '#57bd55') }, dir, 1) }
  function coche(x, y, t) { en(x, y + Math.sin(t * 26) * 1.5, () => {
    g.save(); g.globalAlpha = .25; elipse(0, 8, 330, 22, '#30204a', 0); g.restore()
    if (B.vehiculo === 'moto') { elipse(-86, -36, 40, 40, '#2d3038'); elipse(-86, -36, 18, 18, '#dfe5ee'); elipse(104, -36, 40, 40, '#2d3038'); elipse(104, -36, 18, 18, '#dfe5ee'); trazo('M-130 -70 C-120 -120 -30 -120 -10 -96 L10 -50 L56 -50 L84 -170 L104 -170 L116 -60 L72 -28 L-46 -28 C-60 -80 -100 -80 -130 -70 Z', B.coche); rect(-160, -220, 112, 100, '#fff', 5, 8); texto(B.letrero[0], -104, -168, 60, B.neon); linea([[78, -176], [116, -190]], 9); en(-6, 8, () => persona(0, 0, {...quien.juan, anda: false, ropa: B.neon, brazo: 1.1, codo: .3, boca: .6, s: .92, sombra: false})); return }
    if (B.vehiculo === 'furgoneta') { trazo('M-300 -52 L-300 -300 C-300 -320 -290 -326 -270 -326 L120 -326 L210 -190 L290 -166 C306 -160 306 -60 296 -52 Z', B.coche); poli([[96, -300], [172, -188], [40, -188], [40, -300]], '#bfe6ff'); texto(B.letrero.replace('|', ''), -130, -200, 64, '#fff', {b: 14, max: 300}) }
    else { trazo('M-318 -62 C-330 -120 -300 -140 -236 -148 C-170 -216 -90 -236 0 -236 C90 -236 150 -196 200 -146 C270 -138 318 -122 322 -80 C324 -56 316 -50 300 -48 L-300 -48 C-312 -48 -316 -54 -318 -62 Z', B.coche); trazo('M-196 -150 C-140 -202 -80 -216 -16 -216 L-16 -150 Z', '#bfe6ff'); trazo('M6 -216 C76 -214 124 -186 166 -150 L6 -150 Z', '#bfe6ff'); linea([[-4, -150], [-4, -62]], 4); linea([[40, -124], [72, -124]], 6); linea([[-140, -124], [-108, -124]], 6); trazo('M306 -112 C290 -116 268 -112 262 -100 L314 -94 Z', '#fff7c2', 4); trazo('M-300 -118 L-262 -116 L-270 -102 L-312 -98 Z', '#ff7a7a', 4); trazo('M-280 -84 L280 -84', null, 3)
      g.save(); g.beginPath(); g.moveTo(6, -216); g.bezierCurveTo(76, -214, 124, -186, 166, -150); g.lineTo(6, -150); g.closePath(); g.clip(); en(66, -138, () => cabeza({...quien[REPARTO[5]], boca: .7}), .56); g.restore(); trazo('M6 -216 C76 -214 124 -186 166 -150 L6 -150 Z', null) }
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
vecinos(S)
    // edificio
    rect(62, 196, 956, S - 196, B.pared, 7); g.fillStyle = 'rgba(120,70,60,.10)'; g.fillRect(930, 200, 84, S - 204)
    for (const [a, b] of [[84, 1010], [960, 720], [90, 740], [950, 1180], [86, 1210]]) { rect(a, b, 34, 15, null, 3); rect(a + 18, b + 15, 34, 15, null, 3) }
    poli([[36, 204], [1044, 204], [1006, 128], [74, 128]], E.ambiente === 'nieve' ? '#fbfdff' : TEJADO[E.lugar], 7); for (let i = 96; i < 1010; i += 34) linea([[i, 134], [i + (i - 540) * .05, 198]], 4, osc(TEJADO[E.lugar], .25)); rect(30, 198, 1020, 24, '#fff', 6, 6)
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
    placa(t)
    en(640, S, () => { trazo('M-24 0 L-32 -56 L32 -56 L24 0 Z', '#c9653a'); for (const [a, b, r] of [[-20, -74, 24], [16, -78, 26], [0, -106, 26]]) elipse(a, b, r, r, '#57bd55'); for (const [a, b] of [[-22, -84], [12, -112], [24, -76], [-2, -72]]) elipse(a, b, 7, 7, '#ff4f7b', 3) }, .86)
  }
  function calle(t) {
    rect(-1300, 1262, 3700, 118, SUELO().acera, 6); for (let i = -1200; i < 2300; i += 150) linea([[i, 1266], [i - 34, 1376]], 3.5, '#a79bb8'); linea([[-1300, 1316], [2400, 1316]], 3.5, '#a79bb8')
    rect(-1300, 1376, 3700, 30, '#b9adc6', 6); rect(-1300, 1406, 3700, 420, SUELO().calzada, 6); g.fillStyle = cla(SUELO().calzada, .10); g.fillRect(-1300, 1409, 3700, 50); for (let i = -1200; i < 2300; i += 260) rect(i, 1604, 140, 20, '#fff', 0, 6)
    rect(-1300, 1800, 3700, 34, '#b9adc6', 6); rect(-1300, 1834, 3700, 1400, SUELO().acera, 6); for (let i = -1200; i < 2300; i += 170) linea([[i, 1838], [i - 190, 2900]], 4, '#a79bb8'); for (const y of [1930, 2070, 2260, 2520]) linea([[-1300, y], [2400, y]], 4, '#a79bb8')
    for (const x of [-420, 330, 1080]) en(x, 2230, () => { rect(-240, -60, 480, 130, '#fff', 7, 10); trazo('M-236 -52 C-270 -130 -190 -170 -150 -140 C-120 -190 -40 -190 -10 -146 C40 -196 110 -180 130 -140 C190 -170 262 -130 236 -52 Z', E.ambiente === 'nieve' ? '#eef5ff' : '#4db554', 7); for (let k = 0; k < 9; k++) elipse(-190 + k * 47, -90 - (k % 3) * 22, 13, 13, ['#ff4f7b', '#ffd23f', '#fff'][k % 3], 4) })
  }

  // --- reparto y guion de los personajes (segundos desde que empieza el dibujo)
  const V = 205, paso = d => d / 92 * Math.PI * .98
  const quien = {
    juan: {ropa: '#2f8fd0', pantalon: '#5a4a3a', pelo: 'gorra', barriga: 26, ancho: 46, bigote: true, cpelo: '#5b3a28'},
    lola: {ropa: '#ff5fa2', falda: true, lunares: true, pelo: 'rizos', cpelo: '#c2491d', pestañas: true, zapato: '#e3263a', barriga: 0, ancho: 36},
    abuela: {ropa: '#8a5cc8', falda: true, pelo: 'moño', cpelo: '#dcdcf0', gafas: true, s: .9, zapato: '#3b3f4a', barriga: 14},
    papa: {ropa: '#4dbb58', pantalon: '#3b4a6b', pelo: 'corto', barba: true, rayas: true, barriga: 20, cpelo: '#4a2a1a'},
    joven: {ropa: '#ff8a1f', pantalon: '#3b3f4a', pelo: 'melena', cpelo: '#2a5bd7', manga: 'larga', zapato: '#fff', parpado: .5, barriga: 0, ancho: 36},
    marta: {ropa: '#18a99a', pantalon: '#e9e4ee', pelo: 'coleta', cpelo: '#7a3b1f', pestañas: true, barriga: 0, ancho: 36, zapato: '#ff5fa2'},
    chulapo: {ropa: '#5d5870', pantalon: '#2f2b3c', pelo: 'parpusa', cpelo: '#2b1d1a', chaleco: true, bigote: true, manga: 'larga', zapato: '#1d1a24'},
    chulapa: {ropa: '#f0304a', falda: true, lunares: true, pelo: 'pañuelo', pestañas: true, barriga: 0, ancho: 36, zapato: '#1d1a24'},
    paco: {ropa: '#ffd9e6', pantalon: '#7a5a3c', pelo: 'calva', cpelo: '#b9b3c6', bigote: true, gafas: true, barriga: 34, ancho: 48, s: .95},
    ines: {ropa: '#7a4fd0', pantalon: '#2f6fb0', pelo: 'afro', cpelo: '#3a1f1a', pestañas: true, barriga: 4, ancho: 38, manga: 'larga'},
    hugo: {ropa: '#e23d3d', pantalon: '#2f4a7a', pelo: 'tupe', cpelo: '#23182a', parpado: .35, manga: 'larga', barriga: 2},
    carmen: {ropa: '#ffb02e', falda: true, pelo: 'flequillo', cpelo: '#1f2f5a', gafas: true, barriga: 4, ancho: 38, zapato: '#1f2f5a'},
    nina: {ropa: '#ffd23f', falda: true, pelo: 'coletas', cpelo: '#3a2218', s: .62, pestañas: true, barriga: 4},
    nino: {ropa: '#35b1e8', pantalon: '#c8472f', corto: true, pelo: 'flequillo', cpelo: '#b5562a', s: .62, barriga: 12},
    tendero: {ropa: '#3b4a6b', pantalon: '#3b3f4a', pelo: 'corto', cpelo: '#7a3b1f', delantal: true, gafas: true, bigote: true, barriga: 16},
    cocinero: {ropa: '#ffffff', pantalon: '#6b7284', pelo: 'cocinero', cpelo: '#3a2218', bigote: true, barriga: 30, ancho: 48},
    astronauta: {ropa: '#f4f6fc', pantalon: '#f4f6fc', pelo: 'corto', cpelo: '#8a4a22', casco: true, manga: 'larga', zapato: '#8b95a7', barriga: 16, ancho: 48}
  }
  const ADULTOS = ['juan', 'lola', 'abuela', 'papa', 'joven', 'marta', 'chulapo', 'chulapa', 'paco', 'ines', 'hugo', 'carmen']
  let REPARTO = ADULTOS.slice(0, 6), PEQUE = 'nina'
  const PUERTA = 800
  const llega = (o, t, x0, x1, t0, y, extra = {}) => { // camina de x0 a x1
    const dir = Math.sign(x1 - x0), d = Math.min(Math.abs(x1 - x0), Math.max(0, (t - t0) * (extra.v || V))), fin = d >= Math.abs(x1 - x0); return {x: x0 + dir * d, y, o: {...o, dir, f: paso(d) / (o.s || 1), anda: !fin}, fin} }
  function clienteEntra(o, t, x0, t0, y, dibuja) {
    const a = llega(o, t, x0, PUERTA, t0, y), tl = t0 + Math.abs(PUERTA - x0) / V, u = tramo(t, tl, tl + .55); if (dibuja === 'fuera' && !u) persona(a.x, a.y, a.o)
    if (dibuja === 'dentro' && u && u < 1) { g.save(); persona(PUERTA - 6 * u, y - 62 * u, {...o, dir: a.o.dir, f: paso(400 + u * 120), s: (o.s || 1) * (1 - .16 * u), paraguas: false}); g.restore() } return tl }
  const ENTRADAS = [[0, -90, .3, 1338], [1, 1560, 3.2, 1346]]

  // --- la sorpresa del día en la calle: `lado` ocupa el sitio de la familia de la izquierda, `via` cruza la calzada y `acera` pasa por delante
  function bolsaMarca(x, y, s = 1) { en(x, y, () => { trazo('M-12 0 C-12 -28 16 -28 16 0', null, 5); rect(-32, 0, 68, 72, B.neon, 5, 5); texto(B.letrero[0], 2, 38, 44, '#fff') }, s) }
  function alien(x, y, t, s = 1) { en(x, y, () => { const h = Math.abs(Math.sin(t * 6)) * 8; g.save(); g.globalAlpha = .22; elipse(0, 4, 60, 12, '#30204a', 0); g.restore(); for (const q of [-18, 18]) tubo([[q, -70 - h], [q * 1.3, -6]], 15, '#6fd36a'); trazo(`M-34 ${-150 - h} C-54 -100 -44 -56 0 -56 C44 -56 54 -100 34 ${-150 - h} Z`, '#6fd36a'); tubo([[30, -130 - h], [66, -170 - h], [62 + Math.sin(t * 13) * 14, -214 - h]], 13, '#6fd36a'); tubo([[-30, -130 - h], [-60, -100 - h], [-62, -70 - h]], 13, '#6fd36a'); bolsaMarca(-64, -66 - h, .8)
    trazo(`M-70 ${-214 - h} C-76 ${-290 - h} 76 ${-290 - h} 70 ${-214 - h} C64 ${-160 - h} -64 ${-160 - h} -70 ${-214 - h} Z`, '#7fe07a'); for (const [a, r] of [[-26, 25], [26, 25]]) { elipse(a, -222 - h, r, r + 3, '#fff'); elipse(a + 4, -224 - h, 6, 7, TINTA, 0) } trazo(`M-26 ${-184 - h} C-8 ${-168 - h} 12 ${-168 - h} 28 ${-184 - h}`, null); for (const q of [-30, 30]) { linea([[q * .7, -268 - h], [q, -306 - h]], 6); elipse(q, -310 - h, 9, 9, '#ff5fa2', 4) } }, s) }
  function platillo(x, y, t) { en(x, y, () => { trazo('M-78 -20 C-74 -100 74 -100 78 -20 Z', '#bff3ff'); elipse(0, 0, 190, 44, '#b7bfd6', 6); elipse(0, -12, 150, 24, '#d9def0', 0); for (let i = 0; i < 6; i++) elipse(-140 + i * 56, 12 - Math.abs(i - 2.5) * 5, 11, 11, (i + Math.floor(t * 7)) % 2 ? '#ffd23f' : '#ff4f7b', 4) }, 1, 1, Math.sin(t * 3) * .05) }
  function oso(x, y, f, anda, t) { en(x, y, () => { const b = anda ? Math.abs(Math.sin(f)) * 8 : 0, c = '#9a6236', d = '#c98f5a'; g.save(); g.globalAlpha = .22; elipse(0, 4, 90, 15, '#30204a', 0); g.restore()
    for (const k of [1, 0]) { const a = f + k * Math.PI, fx = (k ? -30 : 30) + (anda ? 26 * Math.cos(a) : 0), fy = anda ? -Math.max(0, Math.sin(a)) * 20 : 0; tubo([[k ? -28 : 28, -90 - b], [fx, fy - 16]], 46, k ? osc(c, .15) : c); elipse(fx + 10, fy - 10, 34, 15, osc(c, .25)) }
    tubo([[-50, -230 - b], [-92, -180 - b], [-86, -130 - b]], 34, osc(c, .15)); bolsaMarca(-86, -128 - b); trazo(`M-62 ${-250 - b} C-104 -180 -92 -76 0 -72 C92 -76 104 -180 62 ${-250 - b} Z`, c, 6); elipse(8, -150 - b, 52, 62, d, 0)
    tubo([[52, -230 - b], [98, -270 - b], [104, anda ? -310 : -330 + Math.sin(t * 12) * 12]], 34, c); en(108, -338 - b, () => { linea([[0, 40], [0, -30]], 9, '#7a4a28'); for (const [a, e] of [[-26, -36], [22, -44], [0, -70], [-6, -34]]) elipse(a, e, 28, 24, '#4db554', 5); for (const [a, e] of [[-20, -38], [22, -52], [2, -72]]) elipse(a, e, 9, 9, '#ff4a3a', 4) })
    for (const q of [-46, 50]) { elipse(q, -352 - b, 20, 20, c); elipse(q, -352 - b, 10, 10, d, 0) } elipse(2, -300 - b, 72, 66, c, 6); elipse(40, -276 - b, 38, 30, d); elipse(62, -292 - b, 14, 11, TINTA, 0); for (const q of [8, 42]) { elipse(q, -326 - b, 17, 17, '#fff'); elipse(q + 5, -326 - b, 4.5, 5, TINTA, 0) } trazo(`M22 ${-262 - b} C36 ${-250 - b} 54 ${-250 - b} 66 ${-264 - b}`, null) }) }
  function carroSuper(x, y, t) { en(x, y + Math.sin(t * 30) * 2, () => { for (let i = 0; i < 3; i++) { const u = (t * 5 + i / 3) % 1; g.save(); g.globalAlpha = 1 - u; elipse(170 + u * 170, -110 + Math.sin(i * 9 + t) * 14, 20 + u * 34, 18 + u * 26, '#fff', 0); g.restore() } trazo(`M120 -140 L${190 + hsh(Math.floor(t * 20)) * 60} -112 L120 -86 Z`, '#ff8a1f'); trazo('M120 -128 L160 -112 L120 -98 Z', '#ffe45c', 0); rect(74, -146, 58, 66, '#e3263a', 5, 10)
    persona(20, -34, {...quien.abuela, s: .92, dir: -1, anda: false, brazo: 1.9 + Math.sin(t * 14) * .2, codo: .35, brazo2: 2.2, boca: 1, sombra: false, paraguas: false}); trazo('M-130 -176 L110 -176 L84 -50 L-104 -50 Z', '#dfe6f5'); for (let i = 0; i < 7; i++) linea([[-108 + i * 31, -174], [-88 + i * 27, -52]], 4, '#8b95a7'); for (const q of [-134, -92]) linea([[-120 - (q + 134) * .1, q], [100 + (q + 134) * -.2, q]], 4, '#8b95a7'); trazo('M-130 -176 L110 -176 L84 -50 L-104 -50 Z', null, 6); linea([[110, -176], [150, -206]], 9); for (const q of [-84, 64]) elipse(q, -22, 21, 21, '#2d3038') }) }
  function patinete(x, y, t, o, dir) { en(x, y, () => { linea([[-74, -34], [70, -34]], 17, '#3b3f4a'); linea([[70, -34], [92, -262]], 14, '#3b3f4a'); linea([[70, -262], [112, -256]], 13, '#3b3f4a'); for (const q of [-74, 78]) { elipse(q, -22, 22, 22, '#2d3038'); elipse(q, -22, 8, 8, '#dfe5ee', 3) } persona(-6, -40, {...o, dir: 1, anda: false, brazo: 1.0, codo: .55, brazo2: .8, boca: .5, sombra: false, paraguas: false}) }, dir, 1) }
  function globos(x, y, t) { const c = ['#ff4f7b', '#35b1e8', '#ffd23f', '#57c95a', '#b07af0']; c.forEach((q, i) => { const a = (i - 2) * 46, b = -170 - (i % 2) * 58 + Math.sin(t * 3 + i) * 8; linea([[x, y], [x + a, y + b + 42]], 3); elipse(x + a, y + b, 38, 46, q); elipse(x + a - 13, y + b - 16, 8, 12, '#fff', 0) }) }
  function paloma(x, y, t, vuela, i) { en(x, y, () => { const a = Math.sin(t * 26 + i) * .9; trazo('M-34 -10 C-30 -34 6 -40 20 -26 C24 -44 46 -44 46 -28 L58 -24 L45 -20 C40 0 -8 8 -20 -4 L-52 -2 Z', i % 3 ? '#aab4d2' : '#fff', 4); elipse(37, -31, 3, 3, TINTA, 0); if (vuela) en(-2, -22, () => trazo('M-14 0 C-30 -40 -14 -70 10 -76 C14 -44 16 -18 12 0 Z', '#8b96bd', 4), 1, 1, a); else { linea([[0, 0], [0, 12]], 4, '#ff7a4a'); linea([[10, -2], [10, 12]], 4, '#ff7a4a'); } }, .9) }
  const GAGS = {
    perro: {acera(t) { const p = Math.max(0, t - 2.2) * 300; if (p && p < 2300) perro(-500 + p, 1372, paso(p) * 1.7) }},
    salchichas: {acera(t) { const p = Math.max(0, t - 2.0) * 350; if (!p || p > 3000) return; for (let i = 5; i >= 0; i--) { const x = -500 + p - 100 - i * 40, y = 1356 - Math.abs(Math.sin(t * 13 + i)) * 26; elipse(x + 150, y, 24, 12, '#e8604a', 5, Math.sin(t * 13 + i) * .6) } perro(-500 + p + 120, 1372, paso(p) * 1.7); const o = {...quien.cocinero, f: paso(p), boca: 1, brazo: 2.3, codo: .35, paraguas: false}; persona(-840 + p, 1376, o) }},
    astronauta: {lado(t) { const v = tramo(t, 1.7, 4.1), y = -760 + 2110 * (t < 1.7 ? 0 : Math.min(1, (t - 1.7) / 2.4)), en_suelo = t > 4.1; if (t < 1.7) return
      if (!en_suelo || t < 5.2) { const k = en_suelo ? 1 - tramo(t, 4.1, 5.0) : 1, dx = en_suelo ? (t - 4.1) * -260 : 0; en(215 + dx, y - 330 + (1 - k) * 300, () => { for (const q of [-150, -50, 50, 150]) linea([[q, 0], [0, 210]], 4); trazo('M-190 10 C-180 -150 180 -150 190 10 C160 -20 120 -20 95 8 C70 -20 25 -20 0 8 C-25 -20 -70 -20 -95 8 C-120 -20 -160 -20 -190 10 Z', B.neon); trazo('M-95 8 C-80 -90 -40 -112 0 -110 C40 -112 80 -90 95 8 C70 -20 25 -20 0 8 C-25 -20 -70 -20 -95 8 Z', '#fff') }, 1, Math.max(.12, k), en_suelo ? -.5 * (1 - k) : Math.sin(t * 3) * .05) }
      const sal = t > 5 ? Math.abs(Math.sin((t - 5) * 6)) * 26 : 0; persona(215, Math.min(1350, y) - sal, {...quien.astronauta, anda: false, brazo: t > 4.4 ? 2.5 + Math.sin(t * 13) * .3 : 2.8, codo: .35, brazo2: t > 4.4 ? .3 : -2.8, boca: t > 4.4 ? .9 : .4, mira: t > 4.6 ? .8 : 0, sombra: en_suelo}) }},
    platillo: {lado(t) { const a = suave((t - .7) / 1.2), f = suave((t - 7.6) / .9), x = 215 + (1 - a) * 900 + f * 700, y = 60 - (1 - a) * 300 - f * 500 + Math.sin(t * 2.4) * 10, u = suave((t - 2.1) / 1.5)
      if (t > 1.8 && t < 4.2) { g.save(); g.globalAlpha = .42 * tramo(t, 1.8, 2.1) * (1 - tramo(t, 3.8, 4.2)); poli([[x - 60, y + 30], [x + 60, y + 30], [360, 1360], [70, 1360]], '#c9ff8a', 0); g.restore() } if (t > 2.05) alien(215, 200 + 1150 * u, t, .55 + .45 * u) }, alto(t) { const a = suave((t - .7) / 1.2), f = suave((t - 7.6) / .9); platillo(215 + (1 - a) * 900 + f * 700, 60 - (1 - a) * 300 - f * 500 + Math.sin(t * 2.4) * 10, t) }},
    oso: {lado(t) { const d = Math.min(760, Math.max(0, t - .2) * 215), fin = d >= 760; oso(-545 + d, 1352, paso(d), !fin, t) }},
    abuela: {via(t) { const p = Math.max(0, t - 4.1) * 900; if (p && p < 3400) carroSuper(1900 - p, 1750, t) }},
    patinete: {via(t) { const p = Math.max(0, t - 3.9) * 560; if (p && p < 2900) { patinete(-600 + p, 1760, t, quien[REPARTO[4]], 1); patinete(-920 + p, 1735, t + 1, quien[REPARTO[5]], 1) } }},
    globos: {lado(t) { const a = llega(quien[REPARTO[2]], t, -520, 150, 0, 1350, {v: 235}), n = llega(quien[PEQUE], t, -400, 330, 0, 1356, {v: 235}), sube = Math.max(0, t - 4.2), y = 1356 - 34 * sube * sube * (sube > 0) - sube * 26, m = tramo(t, 4.4, 4.7); globos(n.x + 34, y - 210, t); persona(n.x, y, {...n.o, anda: n.o.anda && !sube, brazo: 2.75, codo: .35, boca: .9, sombra: !sube, paraguas: false}); persona(a.x, a.y, {...a.o, boca: m, mira: m, brazo: m ? 1.9 + Math.sin(t * 16) * .3 : undefined, codo: m ? .35 : undefined, brazo2: m ? -2.4 : undefined}) }},
    palomas: {acera(t) { for (let i = 0; i < 11; i++) { const s = 2.9 + hsh(i) * .35, u = Math.max(0, t - s), x = 330 + hsh(i + 5) * 560; if (u < 2.4) paloma(x + u * (260 + hsh(i + 9) * 380) * (i % 2 ? 1 : -1), 1366 + hsh(i + 2) * 24 - u * u * 420 - u * 160 - (u ? 0 : Math.abs(Math.sin(t * 7 + i)) * 5), t, u > 0, i) } const p = Math.max(0, t - 2.1) * 420; if (p && p < 2600) perro(-420 + p, 1380, paso(p) * 1.7) }}
  }

  function preparar(b, escena = {}) { B = b; E = {lugar: 'sol', ambiente: 'dia', gag: 'perro', semilla: 1, navidad: false, ...escena}
    REPARTO = ADULTOS.filter(n => n !== E.gag).map((n, i) => [hsh(E.semilla * 13 + i * 7.3), n]).sort((a, c) => a[0] - c[0]).map(q => q[1]); PEQUE = E.semilla % 2 ? 'nina' : 'nino'; const c = E.semilla % B.escaparate.length; B.escaparate = [...B.escaparate.slice(c), ...B.escaparate.slice(0, c)]
    if (E.navidad) quien.tendero.pelo = 'navidad'
    D = {
      t_telegram: null, llegadas: ENTRADAS.map(e => e[2] + Math.abs(PUERTA - e[1]) / V),
      puerta(t) { return Math.max(...D.llegadas.map(a => tramo(t, a - .35, a - .1) * (1 - tramo(t, a + .65, a + .95))), tramo(t, D.llegadas[1] - .35, D.llegadas[1])) },
      dentro(t) { for (const [n, x, t0, y] of ENTRADAS) clienteEntra(quien[REPARTO[n]], t, x, t0, y, 'dentro'); const s = tramo(t, D.llegadas[1] + .5, D.llegadas[1] + .9); if (s) persona(796, 1330 - 36 * (1 - s), {...quien.tendero, dir: -1, anda: false, s: .84 + .12 * s, brazo: 1.9 + Math.sin(t * 11) * .3, codo: .35, boca: .9, paraguas: false}) } } }

  const familia = t => { const o = quien[REPARTO[2]], p = llega(o, t, -520, 200, 0, 1350, {v: 235}), n = llega(quien[PEQUE], t, -400, 330, 0, 1356, {v: 235}), mira = tramo(t, 3.3, 3.6), sal = n.fin ? Math.abs(Math.sin(t * 7.5)) * 34 : 0
    persona(p.x, p.y, {...p.o, mira: p.fin ? mira : 0, boca: p.fin ? .6 : 0, brazo: p.fin ? 1.9 : undefined, codo: p.fin ? .35 : undefined}); persona(n.x, n.y - sal, {...n.o, mira: n.fin ? 1 : 0, boca: n.fin ? .9 : 0, brazo: n.fin ? 1.9 + Math.sin(t * 15) * .2 : undefined, brazo2: n.fin ? -2.4 : undefined, codo: n.fin ? .35 : undefined}) }
  const sombra = document.createElement('canvas'); sombra.width = 475; sombra.height = 625
  const halo = (x, y, r, c, k) => { const q = g.createRadialGradient(x, y, 4, x, y, r); q.addColorStop(0, c); q.addColorStop(1, c.slice(0, 7) + '00'); g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = k; g.fillStyle = q; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore() }
  function luces(t) { const A = amb(), k = A.luces || 0 // la capa del ambiente oscurece todo; encima vuelven a brillar farolas, escaparate y neón
    if (A.capa) { // en pequeño: es un degradado y luego se estira
      const c = sombra.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = A.capa; c.fillRect(0, 0, 475, 625); c.setTransform(.125, 0, 0, .125, 162.5, 200)
      const foco = (x, y, r, k) => { const q = c.createRadialGradient(x, y, r * .15, x, y, r); q.addColorStop(0, '#fff3d6'); q.addColorStop(1, '#fff3d600'); c.globalAlpha = k; c.fillStyle = q; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.globalAlpha = 1 }
      if (k) { foco(362, 1040, 620, k * .95); foco(800, 1080, 560, k * .95); foco(540, 420, 900, k * .5); for (const [x, y, s] of FAROLAS) { foco(x, y - 440 * s, 420, k * .8); foco(x, y + 40, 420, k * .6) } }
      g.save(); g.globalCompositeOperation = 'multiply'; g.drawImage(sombra, -1300, -1600, 3800, 5000); g.restore() }
    if (k > .3) { for (const [x, y, s] of FAROLAS) halo(x, y - 440 * s, 190, '#ffd98a', k * .75); g.save(); g.translate(540, 1500); g.scale(1, .16); halo(0, 0, 640, B.neon, k * .55); g.restore() }
    if (E.ambiente === 'noche') trazo('M1010 -60 C930 -40 930 70 1010 90 C1060 100 1090 74 1098 50 C1030 60 980 0 1010 -60 Z', '#fff9d2', 0)
    if (E.navidad) { const c = ['#ff4f5e', '#ffd23f', '#57e07a', '#4fc3ff']; linea(Array.from({length: 33}, (_, i) => [40 + i * 31.25, 226 + Math.abs(Math.sin(i / 32 * Math.PI * 6)) * 26]), 4, '#1f5a3a'); for (let i = 0; i < 33; i++) { const q = (i + Math.floor(t * 4)) % 4 < 3, x = 40 + i * 31.25, y = 236 + Math.abs(Math.sin(i / 32 * Math.PI * 6)) * 26; if (q) halo(x, y, 36, c[i % 4], .8); elipse(x, y, 9, 11, q ? c[i % 4] : osc(c[i % 4], .4), 3) } }
    letrero(t) }
  function cae(t) { // lluvia o nieve
    if (E.ambiente === 'lluvia') { g.save(); g.globalAlpha = .55; for (let i = 0; i < 190; i++) { const x = -1100 + hsh(i) * 3400, y = -900 + (hsh(i + 300) * 3400 + t * 2600) % 3400; linea([[x, y], [x - 12, y + 62]], 4, '#eef5ff') } g.restore(); for (let i = 0; i < 40; i++) { const u = (t * 2.4 + hsh(i)) % 1; g.save(); g.globalAlpha = 1 - u; elipse(-900 + hsh(i + Math.floor(t * 2.4 + hsh(i)) * 41) * 3000, 1420 + hsh(i + 60) * 420, 26 * u, 8 * u, null, 0); g.strokeStyle = '#fff'; g.lineWidth = 3; g.stroke(); g.restore() } }
    if (E.ambiente === 'nieve') for (let i = 0; i < 230; i++) { const r = 4 + hsh(i + 9) * 8; elipse(-1100 + hsh(i) * 3400 + Math.sin(t * 1.4 + i) * 36, -900 + (hsh(i + 300) * 3400 + t * (150 + r * 26)) % 3400, r, r, '#fff', 0) }
  }
  function abeto(x, y, t) { en(x, y, () => { rect(-16, -40, 32, 42, '#8f5a2b'); for (const [a, w, h] of [[-30, 118, 120], [-108, 94, 108], [-180, 68, 96]]) poli([[-w, a], [w, a], [0, a - h]], '#2f9a4a'); for (let i = 0; i < 13; i++) elipse(-70 + hsh(i) * 140 * (1 - i / 16), -50 - i * 16, 8, 8, ['#ff4f5e', '#ffd23f', '#4fc3ff', '#fff'][(i + Math.floor(t * 3)) % 4], 3); trazo('M0 -318 L10 -290 L38 -290 L16 -272 L24 -244 L0 -260 L-24 -244 L-16 -272 L-38 -290 L-10 -290 Z', '#ffd23f', 4) }) }

  function dibujar(ctx, t, R) {
    g = ctx; T = t; D.t_telegram = R.t_telegram != null ? R.t_telegram - R.corte : null
    const z = suave(t / 1.9 * .5 + .5) + .035 * tramo(t, 1.2, 8.6), G = GAGS[E.gag]
    g.save(); g.translate(540, 760); g.scale(z, z); g.translate(-540, -760)
    fondo(t); calle(t); arbol(-420, 1290, 1.9, t); arbol(1490, 1290, 1.9, t + 1); tienda(t); for (const q of FAROLAS) farola(...q)
    if (E.navidad) abeto(644, 1266, t); else en(640, 1262, () => { trazo('M-24 0 L-32 -56 L32 -56 L24 0 Z', '#c9653a'); for (const [a, b, r] of [[-20, -74, 24], [16, -78, 26], [0, -106, 26]]) elipse(a, b, r, r, E.ambiente === 'nieve' ? '#f4f9ff' : '#57bd55'); for (const [a, b] of [[-22, -84], [12, -112], [24, -76], [-2, -72]]) elipse(a, b, 7, 7, '#ff4f7b', 3) }, .86)
    // detrás, quien pasa con el carrito; a la izquierda la familia (o la sorpresa del día); delante, los que entran
    const a = llega(quien[REPARTO[4]], t, 1240, -500, .1, 1322, {v: 150}); if (a.x < 1130) { carrito(a.x + 84, 1322, -1); persona(a.x, a.y, {...a.o, brazo: -.7, codo: -.2, paraguas: false}) }
    ;(G.lado || familia)(t)
    const l = llega(quien[REPARTO[3]], t, 1720, 975, 1.5, 1362, {v: 190}); persona(l.x, l.y, {...l.o, bolsa: !l.fin, mira: l.fin ? 1 : 0, boca: l.fin ? .7 : 0, brazo: l.fin ? 1.9 : undefined, codo: l.fin ? .35 : undefined})
    for (const [q, x, t0, y] of ENTRADAS) clienteEntra(quien[REPARTO[q]], t, x, t0, y, 'fuera')
    if (G.acera) G.acera(t)
    if (G.via) G.via(t)
    const cx = -900 + Math.max(0, t - .9) * 1050; if (cx > -880 && cx < 2300) coche(cx, 1700, t)
    luces(t); if (G.alto) G.alto(t); cae(t)
    g.restore()
  }
  return {preparar, dibujar, GAGS: Object.keys(GAGS)}
})()
