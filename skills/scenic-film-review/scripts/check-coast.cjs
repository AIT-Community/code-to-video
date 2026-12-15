const assert = require('node:assert/strict');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright-core');

async function main() {
  const file = process.argv[2];
  assert(file, 'Usage: node scripts/check-coast.cjs preview.html');
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || chromium.executablePath()
  });
  try {
    const page = await browser.newPage({viewport:{width:960,height:768}});
    await page.context().setOffline(true);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', message => {
      if (message.type() === 'error') errors.push(message.text());
    });
    await page.goto(pathToFileURL(path.resolve(file)).href + '?frame=0');
    await page.waitForFunction(() => window.livingPage);
    const frames = await page.evaluate(() => {
      const {grow,span} = livingPage;
      return [.46*grow,.55*grow,.65*grow,.8*grow,.96*grow,grow,grow+span*.28,grow+span*.81,grow+span-.02].map(t => {
        livingPage.frame(t);
        const {harbor:{bay}} = livingPage.audit();
        const result = {t,grow,view:livingPage.cameraAudit(),bay};
        if (t >= grow) result.masks = livingPage.visibility(true);
        return result;
      });
    });

    for (const {t,grow,view,bay,masks} of frames) {
      assert(view.margin > .023, 'Book clips the frame at ' + t);
      const {town,cliff,inlandTown,inlandCliff,mill,dome,sail} = bay.regions;
      for (const bounds of [town,cliff,mill,dome]) {
        assert(bounds.min[0] >= -1e-6 && bounds.max[0] < 1.5, 'Right shore crosses its page footprint at ' + t);
        assert(bounds.min[2] > -1.64 && bounds.max[2] < -.24, 'Right shore has left the rear section at ' + t);
      }
      assert(sail.min[0] > cliff.max[0]+.4, 'Sail lies too close to the hillside at ' + t);
      if (t < grow) continue;
      assert(Math.abs(inlandCliff.max[0]-cliff.min[0]) < .004, 'Open coast has a gap at the spine');
      assert(inlandTown.max[0] < -.05 && inlandTown.min[0] > -2.7, 'Left rooftops cross the gutter or page edge');
      assert(bay.supports.every(({footGap}) => Math.abs(footGap) < .004), 'A building has separated from its stone base');
      const {portrait, town:houses, mill:wheel, dome:cupola, sail:boat} = masks;
      assert([portrait, houses, wheel, cupola, boat].every(({count}) => count > 120), 'A landmark is hidden');
      assert(portrait.x < houses.x && houses.x-portrait.x < .19, 'Village has moved away from the subject');
      assert(wheel.x < cupola.x && cupola.x < boat.x-.12, 'Landmarks no longer follow the source photograph');
      console.log(t.toFixed(2), {
        reservedWater: +(sail.min[0]-cliff.max[0]).toFixed(3),
        portrait: +portrait.x.toFixed(3),
        village: +houses.x.toFixed(3),
        windmill: +wheel.x.toFixed(3),
        dome: +cupola.x.toFixed(3),
        sail: +boat.x.toFixed(3)
      });
    }

    assert.deepEqual(errors,[]);
    console.log('Rear shore passed at', frames.length, 'sampled times');
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
