import { chromium } from 'playwright';
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1440, height: 900 } });
await p.goto('http://localhost:8766/remake/editor.html#story-30'); await p.waitForSelector('main h1', { timeout: 30000 }); await p.waitForTimeout(1500);
await p.click('main .block .askbtn'); await p.fill('main .block .ask textarea', 'пример запроса');
await p.screenshot({ path: 'shots_ux/editor.png' });
await b.close();
