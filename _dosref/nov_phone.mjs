// Novella reader on phones: shelf, chapter with illustration, mid-chapter, end of chapter.
import { chromium } from 'playwright';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await chromium.launch();
for (const [tag, vp] of [['p', { width: 390, height: 844 }], ['s', { width: 360, height: 740 }], ['l', { width: 844, height: 390 }]]) {
  const p = await (await b.newContext({ viewport: vp, isMobile: true, hasTouch: true, deviceScaleFactor: 2 })).newPage();
  await p.addInitScript(() => { try { localStorage.clear(); } catch {} });
  await p.goto('http://localhost:8766/play.html?lang=ru'); await sleep(2500);
  await p.click('[data-lib="novella"]'); await sleep(1500);
  await p.screenshot({ path: `shots_ux/nov_${tag}_1.png` });
  const sc = await p.$('.library .page, .library .reader, .library');
  await p.evaluate(() => { const el = [...document.querySelectorAll('.library *')].find(e => e.scrollHeight > e.clientHeight + 50 && getComputedStyle(e).overflowY !== 'visible'); (el || document.scrollingElement).scrollTop = 900; });
  await sleep(600); await p.screenshot({ path: `shots_ux/nov_${tag}_2.png` });
  await p.evaluate(() => { const el = [...document.querySelectorAll('.library *')].find(e => e.scrollHeight > e.clientHeight + 50 && getComputedStyle(e).overflowY !== 'visible'); (el || document.scrollingElement).scrollTop = 1e6; });
  await sleep(600); await p.screenshot({ path: `shots_ux/nov_${tag}_3.png` });
  console.log(tag, await p.evaluate(() => [document.documentElement.scrollWidth, innerWidth]));
}
await b.close();
