import { chromium } from 'playwright';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const b = await chromium.launch();
for (const [tag, vp] of [['p', { width: 390, height: 844 }], ['l', { width: 844, height: 390 }]]) {
  const p = await (await b.newContext({ viewport: vp, isMobile: true, hasTouch: true, deviceScaleFactor: 2 })).newPage();
  await p.addInitScript(() => { try { localStorage.clear(); } catch {} });
  await p.goto('http://localhost:8766/play.html?lang=ru'); await sleep(2500);
  await p.click('[data-lib="novella"]'); await sleep(1500);
  await p.screenshot({ path: `shots_ux/n2_${tag}_1.png` });
  await p.evaluate(() => { document.querySelector('.lib-page').scrollTop = 1400; }); await sleep(500);
  await p.screenshot({ path: `shots_ux/n2_${tag}_2.png` });
  await p.tap('[data-toc]'); await sleep(600); await p.screenshot({ path: `shots_ux/n2_${tag}_3.png` });
  await p.tap('.lib-toc a[data-ch="7"]'); await sleep(800);
  await p.evaluate(() => { const pg = document.querySelector('.lib-page'); pg.scrollTop = pg.scrollHeight; }); await sleep(500);
  await p.screenshot({ path: `shots_ux/n2_${tag}_4.png` });
  console.log(tag, await p.evaluate(() => [document.documentElement.scrollWidth, innerWidth, document.querySelector('.lib-page h2').textContent]));
}
await b.close();
