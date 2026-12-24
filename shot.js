// node shot.js <ad> [genişlik yükseklik] [js...]
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
(async () => {
  const srv = http.createServer((q, r) => { let f = path.join(__dirname, 'game', q.url.split('?')[0] == '/' ? 'index.html' : q.url.split('?')[0]); if (process.env.ALT && /jpg|png|geo_/.test(f)) f = path.join(process.env.ALT, path.basename(f)); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': { '.js': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.jpg': 'image/jpeg', '.png': 'image/png' }[path.extname(f)] }); fs.createReadStream(f).pipe(r); }).listen(0);
  const [, , w = 844, h = 390, file] = process.argv; const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h }, ignoreHTTPSErrors: true }); p.on('console', m => { if (m.type() == 'error' || m.type() == 'warning') console.log(m.type(), m.text().slice(0, 600)); }); p.on('pageerror', e => console.log('PAGEERR', (e.message + ' ' + (e.stack || '')).slice(0, 600)));
  await p.goto('http://localhost:' + srv.address().port); const t = Date.now(); await p.waitForFunction(() => window.BT && BT.S.ready, null, { timeout: 45000 }).catch(e => console.log('TIMEOUT')); console.log('yükleme', Date.now() - t); if (process.env.LOW) await p.evaluate(() => { BT.S.q = .25; dispatchEvent(new Event('resize')); }); // LOW: yavaş makinede hızlı test
  await require(path.resolve(file))(p, n => p.screenshot({ path: 'shots/' + n + '.png' })).catch(e => console.log('ERR', e.message.slice(0, 500))); await b.close(); srv.close();
})();
