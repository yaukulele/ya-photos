// MOMO description images scraper (run on store PC). Results -> Firebase /_momoDescScrape
const puppeteer = require('puppeteer-core');
const fs = require('fs');
const os = require('os');
const CHROME = process.argv[2];
const todo = JSON.parse(fs.readFileSync('todo.json', 'utf8'));
const KEY = 'AIzaSyBFIekk-vqXwYlnwBSRqJ6LtIq1vgInOaI';
const DB = 'https://order-system-dddca-default-rtdb.firebaseio.com/_momoDescScrape';
const sleep = ms => new Promise(r => setTimeout(r, ms));
let tok = null, tokAt = 0;
async function token() {
  if (tok && Date.now() - tokAt < 40 * 60000) return tok;
  const r = await fetch('https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=' + KEY, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ returnSecureToken: true }) });
  tok = (await r.json()).idToken; tokAt = Date.now(); return tok;
}
async function put(path, data, method = 'PATCH') {
  for (let a = 0; a < 3; a++) {
    try {
      const r = await fetch(DB + path + '.json?auth=' + await token(), { method, body: JSON.stringify(data) });
      if (r.ok) return; console.log('upload', r.status);
    } catch (e) { console.log('upload err', String(e).slice(0, 80)); }
    await sleep(3000);
  }
}
async function one(p, c) {
  await p.goto('https://www.momoshop.com.tw/goods/GoodsDetail.jsp?i_code=' + c, { waitUntil: 'domcontentloaded', timeout: 60000 });
  let d = null;
  for (let t = 0; t < 12; t++) {
    await p.evaluate(() => window.scrollBy(0, 1200)); await sleep(800);
    const h = await p.evaluate(() => { const f = [...document.querySelectorAll('iframe')].find(x => x.srcdoc && x.srcdoc.length > 0); return f ? f.srcdoc : null; });
    if (h !== null) { d = h; break; }
  }
  const r = await p.evaluate(c => [...new Set([...document.querySelectorAll('img')].map(i => i.src).filter(u => u.includes('/goodsimg/') && u.includes('/' + c + '_R')))], c);
  const title = await p.title();
  const imgs = d === null ? [] : [...d.matchAll(/<img[^>]+src="([^"]+)"/gi)].map(m => m[1].replace(/&amp;/g, '&')).map(u => u.startsWith('//') ? 'https:' + u : u);
  return { d: [...new Set(imgs)], r, ok: d !== null || /momo/.test(title) && r.length > 0, nodesc: d === null, title: title.slice(0, 40) };
}
(async () => {
  const host = os.hostname();
  console.log('Total', todo.length, 'browser', CHROME);
  await put('/status', { state: 'running', done: 0, total: todo.length, host, at: Date.now() });
  const b = await puppeteer.launch({ headless: 'new', executablePath: CHROME });
  const p = await b.newPage(); await p.setViewport({ width: 1280, height: 900 });
  await p.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36');
  await p.setRequestInterception(true);
  p.on('request', q => { const t = q.resourceType(); if (['image', 'media', 'font'].includes(t)) q.abort(); else q.continue(); });
  let done = 0, ok = 0, blocked = 0, batch = {};
  for (const c of todo) {
    let res;
    for (let a = 0; a < 2; a++) { try { res = await one(p, c); break; } catch (e) { res = { d: [], r: [], ok: false, err: String(e).slice(0, 80) }; } }
    done++; if (res.ok) ok++;
    if (res.title === 'Access Denied') { blocked++; console.log('BLOCKED', c); if (blocked >= 3 && ok === 0) { await put('/res', batch); await put('/status', { state: 'blocked', done, ok, total: todo.length, host, at: Date.now() }); console.log('This network is blocked by MOMO too. Stopped.'); await b.close(); return; } await sleep(60000); }
    batch[c] = res;
    console.log(done + '/' + todo.length, c, res.ok ? 'OK' : 'fail', res.d.length);
    if (done % 10 === 0) { await put('/res', batch); batch = {}; await put('/status', { state: 'running', done, ok, total: todo.length, host, at: Date.now() }); }
    await sleep(4000);
  }
  await put('/res', batch);
  await put('/status', { state: 'done', done, ok, total: todo.length, host, at: Date.now() });
  console.log('DONE. ok', ok, '/', todo.length, '- you can close this window.');
  await b.close();
})();
