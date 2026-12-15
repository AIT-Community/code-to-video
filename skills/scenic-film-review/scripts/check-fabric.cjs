const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");
const path = require("node:path");

async function main() {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || chromium.executablePath()
  });
  try {
    // Use the held section of the wide shot, keeping camera projection constant.
    const page = await browser.newPage({ viewport: { width: 960, height: 768 } });
    await page.context().setOffline(true);
    await page.goto(pathToFileURL(path.resolve(process.argv[2])).href + "?frame=0");
    await page.waitForFunction(() => window.livingPage);
    const samples = await page.evaluate(() => {
      const end = livingPage.grow + livingPage.period;
      const from = livingPage.grow + livingPage.period * .8125;
      return Array.from({ length: 25 }, (_, i) => {
        const time = from + (end - from - .001) * i / 24;
        livingPage.frame(time);
        const fabric = livingPage.audit()?.harbor?.fabric;
        if (!fabric?.hem.length || !fabric?.waist.length) throw Error("Fabric points unavailable");
        return { time, hem: fabric.hem[0], waist: fabric.waist[0] };
      });
    });
    const anchor = samples[0].waist;
    for (const sample of samples) {
      assert(Math.hypot(...sample.waist.world.map((c, i) => c - anchor.world[i])) < 1e-5,
        "Waist anchor drifts");
      assert(Math.hypot(...sample.waist.screen.map((c, i) => c - anchor.screen[i])) < 1e-5,
        "Camera moved during hold");
    }
    const width = Number(process.argv[3] || 2560), height = width / 1.25;
    const delta = (a, b) => Math.hypot(width * (a.hem.screen[0] - b.hem.screen[0]) / 2,
      height * (a.hem.screen[1] - b.hem.screen[1]) / 2);
    let maximum = { range: 0 };
    for (const [i, a] of samples.entries()) {
      for (const b of samples.slice(i + 1)) {
        const range = delta(a, b);
        if (range > maximum.range) maximum = { range, a: a.time, b: b.time };
      }
    }
    assert(maximum.range >= 20, "Hem movement is not legible in the wide frame");
    const largestStep = Math.max(...samples.slice(1).map((b, i) => delta(samples[i], b)));
    assert(largestStep < maximum.range * .44, "Hem jumps between adjacent samples");
    console.log(JSON.stringify({ width, ...maximum, largestStep, waistAnchored: true }));
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
