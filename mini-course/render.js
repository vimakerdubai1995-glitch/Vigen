// Делает PDF (и при желании PNG-превью страниц) из output/kino-na-iphone.html
// Запуск:  node render.js            -> output/kino-na-iphone.pdf
//          node render.js --png DIR  -> ещё и PNG каждой страницы в папку DIR
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

(async () => {
  const html = path.join(__dirname, 'output', 'kino-na-iphone.html');
  const pdf = path.join(__dirname, 'output', 'kino-na-iphone.pdf');
  const pngIdx = process.argv.indexOf('--png');
  const pngDir = pngIdx > -1 ? process.argv[pngIdx + 1] : null;
  const scale = Number(process.env.SCALE || 1);

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 450, height: 800 }, deviceScaleFactor: scale });
  await page.goto('file://' + html, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: pdf, width: '450px', height: '800px', printBackground: true, preferCSSPageSize: true });
  console.log('PDF:', pdf);

  // Бесплатная шпаргалка (лид-магнит для кодового слова): страница с чек-листом в PNG высокого качества
  const hi = await browser.newPage({ viewport: { width: 450, height: 800 }, deviceScaleFactor: 3 });
  await hi.goto('file://' + html, { waitUntil: 'load' });
  await hi.evaluate(() => document.fonts.ready);
  const all = await hi.$$('section.page');
  for (const s of all) {
    if ((await s.innerText()).includes('Чек-лист перед съёмкой')) {
      const out = path.join(__dirname, 'output', 'besplatno-chek-list.png');
      await s.screenshot({ path: out });
      console.log('Шпаргалка:', out);
      break;
    }
  }

  if (pngDir) {
    fs.mkdirSync(pngDir, { recursive: true });
    const pages = await page.$$('section.page');
    for (let i = 0; i < pages.length; i++) {
      await pages[i].screenshot({ path: path.join(pngDir, `p${String(i + 1).padStart(2, '0')}.png`) });
    }
    console.log('PNG:', pages.length, 'страниц в', pngDir);
  }
  await browser.close();
})();
