import { chromium } from 'playwright';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await chromium.launch(); const errs = [];
for (const [tag, vp, mob] of [['d', { width: 1280, height: 800 }, false], ['p', { width: 390, height: 844 }, true]]) {
  const p = await (await b.newContext({ viewport: vp, isMobile: mob, hasTouch: mob })).newPage();
  p.on('pageerror', e => errs.push(e.message));
  await p.addInitScript(() => { try { localStorage.clear(); localStorage.setItem('siboot.tips', '{"off":true}'); } catch {} });
  await p.goto('http://localhost:8766/play.html?lang=ru'); await sleep(2500);
  await p.click('.seg[data-k="level"] button[data-v="5"]'); await sleep(300);
  await p.screenshot({ path: `shots_ux/rr_${tag}_title.png` });
  await p.click('[data-start]'); await sleep(2500);
  await p.screenshot({ path: `shots_ux/rr_${tag}_intro.png` });
  await p.click('.modal [data-lib="remake"]'); await sleep(1200);
  await p.screenshot({ path: `shots_ux/rr_${tag}_book.png` });
  await p.click('.library [data-close]'); await sleep(500);
  const back = await p.$('.modal [data-ok]'); console.log(tag, 'modal back after library:', !!back);
  if (back) { await back.click(); await sleep(800); }
  console.log(tag, 'clock:', await p.$eval('#clock', e => e.textContent));
}
console.log('errors', errs); await b.close();
