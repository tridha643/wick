// Exercise the packed file in an isolated profile. Read WRAM from the real wasm core.
const { chromium } = require('playwright-core');
const { pathToFileURL } = require('node:url');
const fs = require('node:fs');
const symbols = Object.fromEntries(fs.readFileSync('build/wick-knight.sym','utf8').trim().split('\n').map(line => {
  const [addr, name] = line.split(' ');
  return [name, parseInt(addr.slice(3),16)];
}));

function check(label, actual, expected) {
  console.log(label, actual);
  if (actual !== expected) {
    console.error('Expected', expected);
    process.exitCode = 1;
  }
}

async function test(browser) {
  const page = await browser.newPage({hasTouch:true, viewport:{width:390,height:844}});
  page.on('pageerror', e => check('page error', e.message, null));
  await page.addInitScript(sym => {
    let bin;
    Object.defineProperty(window, 'Binjgb', {
      set: f => bin = f, get: () => async options => window.core = await bin(options)
    });
    window.shelfReady = api => window.game = api;
    window.read = name => core._emulator_read_mem(game.state().e, sym[name]);
    window.keys = () => read('keys');
    window.chunks = [];
    const start = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function(t) {
      chunks.push([this.buffer.duration, t - this.context.currentTime, this.context.currentTime]);
      return start.call(this,t);
    };
    if (location.search === '?live') return;
    // Drive only the arcade's clock. Let the browser paint normally.
    const raf = requestAnimationFrame.bind(window), queue = new Map();
    const cancel = cancelAnimationFrame.bind(window);
    let id=0, time=0;
    performance.now = () => time;
    window.elapse = ms => time += ms;
    window.requestAnimationFrame = f => {
      if (f.name !== 'tick') return raf(f);
      queue.set(--id,f);
      return id;
    };
    window.cancelAnimationFrame = i => i<0 ? queue.delete(i) : cancel(i);
    window.framesAt = (n=3,hz=60) => {
      for(let i=0;i<n;i++) {
        const jobs=[...queue.values()];
        queue.clear();
        time+=1000/hz;
        jobs.forEach(f=>f(time));
      }
      return {keys:keys(), ticks:game.state().ticks, loops:queue.size};
    };
  }, symbols);
  const url = pathToFileURL(process.argv[2] || 'build/arcade.html').href;
  await page.goto(url);
  const run = expr => page.evaluate(expr);
  await page.waitForFunction('!!window.game');
  await page.locator('.cart').first().click();
  await page.waitForFunction('!!game.state()');
  await run('framesAt(32)');
  const {keyboard:k}=page;
  for(const key of ['ArrowRight','x','z']) await k.down(key);
  check('chord', await run('framesAt().keys'), 49);
  await run("dispatchEvent(new Event('blur'))");
  for(const key of ['ArrowRight','x','z']) await k.up(key);
  check('loops after blur', await run('framesAt().loops'), 0);
  await run('go.click()');
  check('resume', await run('framesAt().keys'), 0);
  await k.down('z'); await k.down('Space'); await k.up('z');
  check('space held', await run('framesAt().keys'), 32);
  await k.up('Space');
  await k.down('Enter');
  await run("framesAt(); mute.click(); mute.focus()");
  await k.up('Enter');
  check('release over mute', await run('framesAt().keys'), 0);
  await run("document.getElementById('screen').focus()");
  await k.down('Enter'); await run('framesAt()'); await k.up('Enter');
  await run("framesAt(); if(read('page_up')) { game.press('start',true);framesAt(5);game.press('start',false);framesAt(5); }");
  const cdp = await page.context().newCDPSession(page);
  const points = await run(`['#cross','[data-k=A]','[data-k=B]'].map((sel,id)=>{
    const r=document.querySelector(sel).getBoundingClientRect();
    return {id,x:r.left+r.width*(id ? .5 : .85),y:r.top+r.height/2};
  })`);
  const touch = (type, touchPoints) => cdp.send('Input.dispatchTouchEvent',{type,touchPoints});
  await touch('touchStart',points);
  check('three touches', await run('framesAt().keys'), 49);
  await touch('touchCancel',[]);
  check('cancel', await run('framesAt().keys'), 0);
  await touch('touchStart', points);
  await run("dispatchEvent(new Event('blur'))");
  check('stuck touch highlights', await run("document.querySelectorAll('[data-k].down').length"), 0);
  await touch('touchCancel', []);
  await run('go.click(); framesAt(30)');
  await k.down('Enter');
  await run("elapse(50)");
  await k.up('Enter');
  check('50 ms Start between refreshes', await run("framesAt(2,15); read('page_up')"), 1);
  if (await run("read('page_up')")){
    await k.down('Enter');await run('framesAt()');await k.up('Enter');await run('framesAt()');
  }
  await k.down('ArrowRight');
  await run('framesAt(15); keep.click()');
  await page.waitForFunction("note.textContent==='Spot saved.'");
  const at=await run("read('px')");
  await k.up('ArrowRight');
  await run('framesAt(40)');
  for(let i=0;i<3;i++){
    await run("note.textContent=''; back.click()");
    await page.waitForFunction('note.textContent.length>0');
    check('restored x', await run("read('px')"), at);
    check('animation loops', await run('framesAt().loops'), 1);
    check('released Right', await run('keys()'), 0);
  }
  for(const hz of [60,120,30,15]) check(hz + ' Hz, simulated ms', await page.evaluate(hz => {
    const a=framesAt(0);
    return Math.round((framesAt(hz,hz).ticks-a.ticks)*1000/4194304);
  },hz), 1000);
  // Reopen the cartridge, then simulate rebuilding it under the same shelf id.
  await page.reload();
  await page.waitForFunction('!!window.game');
  await page.locator('.cart').first().click();
  await page.waitForFunction('!!game.state()');
  await run('framesAt(32); back.click()');
  await page.waitForFunction('note.textContent.length>0');
  check('restored x after reload', await run("read('px')"), at);
  for(const action of ['change ROM','bad state header']) {
    await page.evaluate(async action=>{
      const rom = game.games[0].rom;
      rom[rom.length-1] ^= 1;
      if (action==='bad state header') await new Promise((resolve,reject)=>{
        const db=indexedDB.open('pocket-shelf');
        db.onsuccess=()=>{
          const tx=db.result.transaction('kv','readwrite'), store=tx.objectStore('kv');
          const key='spot:wick-knight', get=store.get(key);
          get.onsuccess=()=>{
            const state=get.result;
            (state.bytes ?? state)[0]^=1;
            store.put(state,key);
          };
          tx.oncomplete=resolve;tx.onabort=reject;
        };
      });
      note.textContent=''; back.click();
    },action);
    await page.waitForFunction('note.textContent.length>0');
    check(action + ' accepted', await run("note.textContent==='Back at your saved spot.'"), false);
  }
  // Real animation frames and AudioContext. Don't infer physical speaker delay.
  await page.goto(url + '?live');
  await page.waitForFunction('!!window.game');
  await page.locator('.cart').first().click();
  await page.waitForFunction('!!game.state()');
  await page.waitForTimeout(450);
  await page.click('#mute');
  await k.press('Enter', {delay:80});
  check('still muted after Enter', await run("mute.getAttribute('aria-pressed')"), 'true');
  if (await run("read('page_up')")) await k.press('Enter',{delay:80});
  await k.down('ArrowRight');
  for (let i=0; i<10; i++) {
    await k.press('z', {delay:100});
    await page.waitForTimeout(120);
  }
  await k.up('ArrowRight');
  await page.click('#pause');
  const count = await run('chunks.length');
  await page.waitForTimeout(150);
  check('new chunks while paused', await run('chunks.length') - count, 0);
  const audio = await page.evaluate(() => {
    const [duration,lead] = chunks[0];
    const gaps = chunks.filter(([d,l,t],i) => {
      if (!i) return false;
      const [prev, ahead, now] = chunks[i-1];
      return t+l-now-ahead-prev > .001;
    }).length;
    return {duration,lead,gaps};
  });
  console.log('seconds per audio buffer, initial lead and schedule gaps', audio);
  check('under 75 ms buffer plus lead', audio.duration + audio.lead < .075, true);
  await page.close();
}
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME});
  try { await test(browser); } finally { await browser.close(); }
})();
