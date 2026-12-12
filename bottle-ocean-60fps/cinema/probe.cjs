// Launch a local Playwright Chromium for the offline, deterministic render.
const {chromium} = require('playwright');
async function launch(){
  return chromium.launch({
    headless:true,
    executablePath:process.env.BIN || undefined,
    args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-webgl','--disable-dev-shm-usage','--disable-background-timer-throttling']
  });
}
module.exports={launch};
