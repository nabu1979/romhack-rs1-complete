// Run with Playwright installed. Optional argument: original SRM path.
const { chromium } = require('playwright');
const path = require('node:path');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
(async () => {
 const browser = await chromium.launch({headless:true,args:['--no-sandbox']});
 const page = await browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(path.resolve(__dirname,'../index.html')).href);
 await page.waitForFunction(()=>[...document.querySelectorAll('.sprite-strip')].every(i=>i.complete&&i.naturalWidth===32&&i.naturalHeight===25));
 assert.equal(await page.locator('#musicSelect option').count(),42);
 assert.equal(await page.locator('#musicPrev').count(),1);
 assert.equal(await page.locator('#musicPlay').count(),1);
 assert.equal(await page.locator('#musicNext').count(),1);
 assert.equal(await page.locator('#wsrPrev').count(),1);
 assert.equal(await page.locator('#wsrNext').count(),1);
 assert.equal(await page.locator('#musicStatus').count(),0);
 assert.equal(await page.locator('#wsrStatus').count(),0);
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 const sizes=await page.locator('.sprite').evaluateAll(xs=>xs.map(x=>[x.clientWidth,x.clientHeight]));
 assert(sizes.every(([w,h])=>w===32&&h===50));
 await page.selectOption('#musicSelect','2');
 await page.click('#musicPlay');
 await page.waitForFunction(()=>document.getElementById('spc-player-interface').classList.contains('shown'));
 await page.click('#musicNext');
 assert.equal(await page.locator('#musicSelect').inputValue(),'3');
 await page.click('#musicPrev');
 assert.equal(await page.locator('#musicSelect').inputValue(),'2');
 await page.click('#spc-player-controls .pause');
 await page.click('#musicPlay');
 await page.selectOption('#musicSelect','1');
 await page.waitForFunction(()=>document.querySelector('#spc-player-interface .track-info .title').textContent.includes('Aisha'));
 await page.click('#musicStop');
 await page.waitForFunction(()=>!document.getElementById('spc-player-interface').classList.contains('shown'));
 if(process.argv[2]){
  await page.setInputFiles('#fileInput',path.resolve(process.argv[2]));
  await page.locator('#slotList button:not(:disabled)').first().click();
  await page.waitForSelector('#detailView:not([hidden])');
  const size=await page.locator('#detailCharacter .sprite').evaluate(x=>[x.clientWidth,x.clientHeight]);
  assert.deepEqual(size,[48,75]);
  await page.click('#backBtn');
 }
 await page.screenshot({path:path.resolve(__dirname,'mobile-preview.png'),fullPage:true});
 assert.deepEqual(errors,[]);
 await browser.close();console.log('PASS: Chromium file URL; 390px layout; 25px sprites; SPC prev/next/load/play/switch/pause/stop; WSR prev/next controls; SRM/detail; no JS errors.');
})().catch(e=>{console.error(e);process.exit(1)});
