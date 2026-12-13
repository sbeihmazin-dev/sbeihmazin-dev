// Renders each [data-export] section of site/index.html to assets/<name>.png for the README.
// The page is the source of truth; these images are how GitHub shows it.
//
// Run from the repo root:  node tools/export.cjs
// Needs Playwright with Chromium (npm i -D playwright && npx playwright install chromium).
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const PAGE = 'file://' + path.join(ROOT, 'site', 'index.html');
const OUT = path.join(ROOT, 'assets');

(async () => {
  const browser = await chromium.launch();
  // 920 CSS px fits GitHub's README column; 2x keeps text sharp on retina screens.
  const page = await browser.newPage({ viewport: { width: 920, height: 900 }, deviceScaleFactor: 2, reducedMotion: 'reduce' });
  await page.goto(PAGE);
  await page.evaluate(() => document.documentElement.classList.add('export'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  for (const el of await page.$$('[data-export]')) {
    const name = await el.getAttribute('data-export');
    await el.screenshot({ path: path.join(OUT, name + '.png'), omitBackground: true, animations: 'disabled' });
    console.log('wrote assets/' + name + '.png');
  }
  await browser.close();
})();
