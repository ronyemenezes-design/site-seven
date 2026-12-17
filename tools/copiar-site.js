// Abre o site atual como um visitante, rola a página inteira (computador e celular)
// e salva cada arquivo do próprio site que o navegador carrega, no mesmo caminho.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const SITE = 'https://contecomseven.com.br';
const DESTINO = process.argv[2] || 'copia';
const salvos = new Map();

async function visitar(browser, viewport, mobile) {
  const ctx = await browser.newContext({
    viewport, isMobile: mobile, hasTouch: mobile, deviceScaleFactor: mobile ? 3 : 1,
    userAgent: mobile
      ? 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
      : 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
  });
  const page = await ctx.newPage();
  page.on('response', async (r) => {
    try {
      const u = new URL(r.url());
      if (!/(^|\.)contecomseven\.com\.br$/.test(u.hostname)) return;
      if (r.status() !== 200) return;
      let p = decodeURIComponent(u.pathname);
      if (p.endsWith('/')) p += 'index.html';
      if (/wp-json|admin-ajax|xmlrpc/.test(p)) return;
      const corpo = await r.body();
      const arq = path.join(DESTINO, p);
      fs.mkdirSync(path.dirname(arq), { recursive: true });
      fs.writeFileSync(arq, corpo);
      salvos.set(p, corpo.length);
    } catch (e) { /* resposta sem corpo */ }
  });
  await page.goto(SITE + '/', { waitUntil: 'networkidle', timeout: 90000 });
  const altura = await page.evaluate(() => document.body.scrollHeight);
  for (let y = 0; y <= altura + 1000; y += 300) {
    await page.mouse.wheel(0, 300);
    await page.waitForTimeout(200);
  }
  await page.waitForTimeout(4000);
  // abre o menu e as perguntas para carregar o que depende de clique
  for (const sel of ['.elementor-menu-toggle', '.elementskit-accordion .elementskit-btn-link', '[data-bs-toggle="collapse"]']) {
    for (const el of await page.$$(sel)) { try { await el.click({ timeout: 1000 }); await page.waitForTimeout(150); } catch (e) {} }
  }
  await page.waitForTimeout(2000);
  await ctx.close();
}

(async () => {
  const browser = await chromium.launch();
  await visitar(browser, { width: 1440, height: 900 }, false);
  await visitar(browser, { width: 1024, height: 768 }, false);
  await visitar(browser, { width: 390, height: 844 }, true);
  await browser.close();
  console.log(`Arquivos salvos: ${salvos.size}`);
  for (const [p, n] of [...salvos].sort()) console.log(`${n}\t${p}`);
  if (!salvos.has('/index.html')) { console.error('A página principal não foi salva.'); process.exit(1); }
})();
