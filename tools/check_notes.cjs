// Run with Node and Playwright. Set CHROME_PATH for a system Chromium.
const { chromium } = require("playwright");
const { readdirSync } = require("node:fs");
const { resolve } = require("node:path");
const { pathToFileURL } = require("node:url");
const assert = require("node:assert/strict");
const dir = resolve(__dirname, "../notes");
const files = readdirSync(dir).filter(f => /^m\d+-.*\.html$/.test(f));
const errors = [];

async function check(page, i) {
  const file = files.find(f => f.startsWith("m"+i+"-"));
  await page.goto(pathToFileURL(resolve(dir,file)).href);
  const read = selector => page.locator(selector).first().textContent({timeout:1500});
  const click = selector => page.locator(selector).first().click({timeout:2000});
  const input = (id,value) => page.locator(id).evaluate((el,v) => {
    el.value = v;
    el.dispatchEvent(new Event("input",{bubbles:true}));
  },value);
  const key = (id,k) => page.locator(id).press(k);
  const controls = await page.evaluate(() => [...document.querySelectorAll("canvas")].every(c =>
    c.getAttribute("aria-label") && c.getAttribute("aria-describedby").split(" ").every(id => document.getElementById(id))));
  assert(controls,"Missing plot description");
  if(i!==1 && i!==14) {
    await click('[data-ok="true"]');
    assert(await page.locator("#betReveal").isVisible());
  }
  await click(".apply-skill summary");
  assert(await page.locator(".apply-skill blockquote").isVisible());
  if (i===0) {
    await click("#btnRevealAll"); assert.match(await read("#extrapPill"),/235%/);
  } else if (i===1) {
    await click('[data-preset="onebox"]');
    await click(".plot-card summary");
    await page.selectOption("#wireFrom","X"); await page.selectOption("#wireTarget","v_out");
    await click("#keyTrace"); assert.match(await read("#wireFeedback"), /10\.00/);
    const before = await read("#matrixWrap");
    await click("#keyInfluence"); await click("#keyTrace");
    assert.match(await read("#wireFeedback"),/3\.333/);
    assert.equal(await read("#matrixWrap"),before);
    await click("#keyBox"); await click("#keyFlux");
    assert.match(await read("#wireFeedback"),/Added/);
  } else if (i===2) {
    await click("#btnLogAxis"); assert.match(await read("#timeNote"), /1 mg/);
    await click("#motion"); await click("#motion");
  } else if (i===3) {
    await input("#alphaSlider",1); assert.match(await read("#stabPill"),/u²/);
  } else if (i===4) {
    await click('[data-block="idr1"]'); assert.match(await read("#loopNote"),/· clockwise/);
    await click('[data-block="effect"]'); assert.match(await read("#loopNote"),/counterclockwise/);
  } else if (i===5) {
    assert.match(await read("#caseRead"),/378/);
    for (const b of await page.locator("[data-case]").all()) await b.click();
  } else if (i===6) {
    const rows = await page.locator("#repeatRows tr").allTextContents();
    assert.equal(rows.length,3);
    const means = await page.locator("#repeatRows td:nth-child(2)").allTextContents();
    assert(+means[1] < +means[0] && Math.abs(+means[2]-.25)<.01);
    await click("#repeatBLQ"); assert.notEqual(await read("#repeatRows"),rows.join(""));
    await click("#blqDrop"); assert.match(await read("#blqPill"),/0\.251/);
  } else if (i===7) {
    const pin = await read("#mPin"); await key("#surfCanvas","ArrowRight");
    assert.notEqual(await read("#mPin"),pin);
    const mle=await read("#mMLE"); await input("#sigSlider",.25); assert.equal(await read("#mMLE"),mle);
  } else if (i===8) {
    const plot = () => page.locator("#qrCanvas").evaluate(c=>c.toDataURL());
    const first=await plot(); await click("#btnRedraw"); assert.equal(await plot(), first);
  } else if (i===9) {
    await click("#btnBurst"); await click("#btnPriorBias");
    assert.equal(await read("#iterPill"),"iter: 0");
    assert.match(await read("#mKa"),/warming/);
    await click("#btnBurst"); await input("#priorSdSlider",1);
    assert.equal(await read("#iterPill"),"iter: 0");
    await click("#btnBurst"); const x=await read("#mKa");
    await click("#btnReset"); await click("#btnBurst"); assert.equal(await read("#mKa"),x);
  } else if (i===10) {
    await input("#nSlider",120); assert.match(await read("#uqPill"),/120/);
  } else if (i===11) {
    await input("#doseSlider",2); assert.match(await read("#sensRead"),/0\.135/);
    await input("#doseSlider",60); assert.match(await read("#sensRead"),/0\.001/);
    await click("#mLocal"); await click("#mTornado"); await click("#oNadir");
  } else if (i===12) {
    const initial = await read("#pkNote"); await key("#planeCanvas","ArrowRight");
    assert.notEqual(initial,await read("#pkNote")); await click("#btnResetMirror");
    assert.match(await read("#mGamma"),/8\.0/);
    assert.match(await read("#profileStatusPill"), /refined/);
    await click("#btnTwoDose");
    assert.match(await read("#mGamma"), /2\.5/);
    assert.match(await read("#profileStatusPill"), /refined/);
    await click("#btnEarly"); await click("#btnNewNoise");
  } else if (i===13) {
    const obs=await read("#vpcRows"); await click("#bRedraw"); assert.notEqual(await read("#vpcRows"),obs);
    await click("#bSparse"); assert.equal(await page.locator("#vpcRows tr").count(),3);
    const sparse=await read("#vpcRows"); await click("#bVpcBad"); assert.notEqual(await read("#vpcRows"),sparse);
  } else if (i===14) {
    assert.match(await read("#auditPill"),/5 \/ 5/);
    for(const b of ["bDt","bMass","bNeg","bPlacebo"]) {
      await click("#"+b); assert.match(await read("#auditPill"),/STOP/); await click("#"+b);
    }
    assert.deepEqual(await page.locator(".rcell").allTextContents(),
      ["MED","HIGH","HIGH","LOW","MED","HIGH","LOW","LOW","MED"]);
  }
  for(const width of [390,1280]) {
    await page.setViewportSize({width,height:900});
    await page.waitForTimeout(100);
    const extra=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
    assert(extra<=1, "page overflow by "+extra+"px at "+width);
  }
  console.log("M"+i+" passed");
}

(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH});
  try {
    const page=await browser.newPage({reducedMotion:"reduce"});
    page.setDefaultTimeout(2500);
    await page.route(/^https?:/,r=>r.abort());
    page.on("pageerror",e=>errors.push(page.url()+" "+e.stack));
    for(let i=0;i<15;i++){
      try { await check(page,i); } catch(e){errors.push("M"+i+" "+e.message);}
    }
  } finally {await browser.close();}
  if(errors.length) throw Error(errors.join("\n"));
})();
