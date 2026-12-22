// Fotografía el reel: node reel.js <datos.json> <carpeta de fotogramas reales> <salida> [parte partes] [--solo i,i,i]
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path')
const args = process.argv.slice(2), k = args.indexOf('--solo'), solo = k >= 0 ? args.splice(k, 2)[1].split(',').map(Number) : null
const [datos, reales, salida, parte = 0, partes = 1] = args, R = JSON.parse(fs.readFileSync(datos))
const srv = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = u.startsWith('/real/') ? path.join(reales, u.slice(6)) : path.join(__dirname, u)
  fs.readFile(f, (e, b) => { s.writeHead(e ? 404 : 200, {'Content-Type': {'.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg'}[path.extname(f)] || 'application/octet-stream'}); s.end(b || '') })
})
srv.listen(0, async () => {
  const nav = await chromium.launch(), pag = await nav.newPage({viewport: {width: 1080, height: 1920}})
  let mal = false; pag.on('pageerror', e => { mal = true; console.log('ERROR', e.message, e.stack) })
  await pag.goto(`http://localhost:${srv.address().port}/reel.html`); await pag.waitForFunction('window.listo'); await pag.evaluate(d => preparar(d), R)
  const lista = solo || Array.from({length: R.fotogramas}, (_, i) => i).filter(i => i % partes == parte)
  for (const i of lista) fs.writeFileSync(path.join(salida, String(i).padStart(4, '0') + '.jpg'), Buffer.from(await pag.evaluate(i => fotograma(i), i), 'base64'))
  await nav.close(); srv.close(); process.exit(mal ? 1 : 0)
})
