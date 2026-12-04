// Prints an HTML book to PDF with page numbers in the footer (the cover has none).
import { chromium } from 'playwright';
import { pathToFileURL } from 'node:url';
const [html, out] = process.argv.slice(2);
const b = await chromium.launch(), p = await b.newPage();
await p.goto(pathToFileURL(html).href, { waitUntil: 'networkidle' });
await p.evaluate(() => document.fonts.ready);
await p.pdf({
  path: out, format: 'A5', printBackground: true, preferCSSPageSize: true, displayHeaderFooter: true,
  headerTemplate: '<span></span>',
  footerTemplate: '<div style="width:100%;text-align:center;font:8px Georgia,serif;color:#8a8070"><span class="pageNumber"></span></div>',
});
await b.close();
