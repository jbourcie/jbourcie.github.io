/** Test all eight static pages in three viewport sizes and save review captures. */
import { chromium } from 'playwright';
import AxeBuilder from '@axe-core/playwright';
import { mkdir, writeFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = fileURLToPath(new URL('../', import.meta.url));
const output = path.join(root, 'test-results');
await mkdir(output, { recursive: true });
const server = spawn('python3', ['-m', 'http.server', '8765', '--bind', '127.0.0.1'], { cwd: root, stdio: 'ignore' });
let browser;
const report = [];
try {
  const url = 'http://127.0.0.1:8765';
  let ready = false;
  for (let attempt = 0; attempt < 50; attempt++) {
    if (server.exitCode !== null) throw new Error('Preview server could not start');
    try { ready = (await fetch(url)).ok; } catch {}
    if (ready) break;
    await new Promise(resolve => setTimeout(resolve, 100));
  }
  assert(ready, 'Preview server ready');
  browser = await chromium.launch({ headless: true, ...(process.env.PLAYWRIGHT_CHROME_EXECUTABLE ? { executablePath: process.env.PLAYWRIGHT_CHROME_EXECUTABLE } : {}) });
  for (const [device, viewport] of Object.entries({ desktop: { width: 1440, height: 1000 }, tablet: { width: 820, height: 1180 }, mobile: { width: 390, height: 844 } })) {
    const context = await browser.newContext({ viewport, deviceScaleFactor: 1, isMobile: device === 'mobile', hasTouch: device !== 'desktop', reducedMotion: 'reduce' });
    const page = await context.newPage();
    let errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('response', response => { if (response.status() >= 400) errors.push(`${response.status()} ${response.url()}`); });
    for (const slug of ['', 'research', 'phd', 'publications', 'teaching', 'leadership', 'service', 'about']) {
      errors = [];
      const response = await page.goto(`${url}/${slug ? slug + '/' : ''}`, { waitUntil: 'networkidle' });
      assert.equal(response.status(), 200);
      assert.equal(await page.locator('h1').count(), 1);
      assert.equal(await page.locator('.main-nav a').count(), 8);
      assert.equal(await page.locator('.main-nav [aria-current="page"]').count(), 1);
      assert.equal(await page.locator('.main-nav [aria-current="page"]').getAttribute('href'), `/${slug ? slug + '/' : ''}`);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
      // Scroll once to load the footer logos before checking their decoded state.
      await page.locator('footer').scrollIntoViewIfNeeded();
      await page.locator('footer img').evaluateAll(imgs => Promise.all(imgs.map(img => img.decode())));
      assert.equal(overflow, false, `${device}/${slug}: horizontal overflow`);
      assert.deepEqual(await page.locator('img').evaluateAll(imgs => imgs.filter(img => !img.naturalWidth).map(img => img.src)), [], 'Images loaded');
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.keyboard.press('Tab');
      assert.equal(await page.locator('.skip').evaluate(el => el === document.activeElement), true, 'Keyboard skip link');
      await page.keyboard.press('Enter');
      assert.equal(await page.locator('main').evaluate(el => el === document.activeElement), true, 'Skip link moves focus to main');
      const audit = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']).analyze();
      assert.deepEqual(audit.violations.map(v => ({ id: v.id, nodes: v.nodes.map(n => n.target) })), [], `${device}/${slug}: accessibility`);
      await page.evaluate(() => { document.activeElement?.blur(); window.scrollTo(0, 0); });
      const screenshot = `${device}-${slug || 'home'}.png`;
      await page.screenshot({ path: path.join(output, screenshot), fullPage: true });
      assert.deepEqual(errors, [], 'Browser errors');
      report.push({ device, viewport, page: `/${slug ? slug + '/' : ''}`, screenshot, accessibilityViolations: 0, horizontalOverflow: false, browserErrors: [] });
      console.log(`PASS ${device}/${slug || 'home'}`);
    }
    // Exercise the common navigation through real clicks, with JS disabled below too.
    await page.locator('.main-nav a[href="/research/"]').click();
    assert.equal(new URL(page.url()).pathname, '/research/');
    await page.locator('.page-nav a').first().click();
    assert(new URL(page.url()).hash);
    await page.locator('.brand').click();
    assert.equal(new URL(page.url()).pathname, '/');
    await context.close();
  }
  const small = await browser.newContext({ viewport: { width: 320, height: 740 }, javaScriptEnabled: false });
  const smallPage = await small.newPage();
  await smallPage.goto(url);
  assert.equal(await smallPage.locator('.main-nav a').count(), 8);
  await smallPage.locator('.main-nav a[href="/about/"]').click();
  assert.equal(new URL(smallPage.url()).pathname, '/about/');
  await smallPage.locator('html').evaluate(el => { el.style.fontSize = '200%'; });
  assert.equal(await smallPage.evaluate(() => document.documentElement.scrollWidth > window.innerWidth), false, '320px / 200% text');
  await small.close();
  await writeFile(path.join(output, 'report.json'), JSON.stringify({ browser: await browser.version(), results: report, extraChecks: ['Navigation by clicks', 'In-page anchors', 'Keyboard skip link', '320px width and 200% text', 'Navigation without JavaScript'] }, null, 2) + '\n');
  await writeFile(path.join(output, 'index.html'), '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Academic site — visual review</title><style>body{font:16px/1.6 system-ui;margin:32px;color:#142d45}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:24px}figure{margin:0;border:1px solid #dce5e8;padding:16px}img{width:100%;height:300px;object-fit:cover;object-position:top}a{color:#126970}</style><h1>Academic site — visual review</h1><p>Eight pages, three viewports. Open an image to inspect the full page. <a href="report.json">Test report</a>.</p><main>' + report.map(r => `<figure><a href="${r.screenshot}"><img loading="lazy" src="${r.screenshot}" alt="${r.device} capture: ${r.page}"></a><figcaption>${r.device} · ${r.page} · ${r.viewport.width} × ${r.viewport.height}</figcaption></figure>`).join('') + '</main></html>');
  console.log(`Saved ${report.length} captures and report.json in test-results/`);
} finally {
  await browser?.close();
  server.kill();
  if (server.exitCode === null) await once(server, 'exit');
}
