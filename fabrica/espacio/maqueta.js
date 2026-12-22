// Fotografía la maqueta: node maqueta.js <pueblo> <poses.json> <carpeta> [parte partes]
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path')
const [pueblo, poses, salida, parte = 0, partes = 1] = process.argv.slice(2)
const THREE_DIR = process.env.THREE_DIR || path.join(__dirname, 'node_modules/three')
const tipos = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png'}
const srv = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = u.startsWith('/three/') ? path.join(THREE_DIR, u.slice(7)) : path.join(__dirname, u)
  fs.readFile(f, (e, b) => { s.writeHead(e ? 404 : 200, {'Content-Type': tipos[path.extname(f)] || 'application/octet-stream'}); s.end(b || '') })
})
srv.listen(0, async () => {
  const nav = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']})
  const pag = await nav.newPage({viewport: {width: 1080, height: 1920}})
  pag.on('console', m => ['error', 'warning'].includes(m.type()) && console.log(m.text().slice(0, 600))); pag.on('pageerror', e => console.log('ERROR', e.message))
  await pag.goto(`http://localhost:${srv.address().port}/maqueta.html?pueblo=${pueblo}`)
  await pag.waitForFunction('window.listo', null, {timeout: 120000})
  const lista = JSON.parse(fs.readFileSync(poses)).filter((_, i) => i % partes == parte)
  for (const f of lista) fs.writeFileSync(path.join(salida, String(f.i).padStart(4, '0') + '.jpg'), Buffer.from(await pag.evaluate(l => fotograma(l), f.poses), 'base64'))
  await nav.close(); srv.close()
})
