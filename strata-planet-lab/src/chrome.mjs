import {chromium} from 'playwright';
export const mode = process.env.RENDERER || 'swiftshader';
export function launch(options={}){
  const sw=(options.mode || mode)==='swiftshader';
  const exe=process.env.CHROME_PATH || undefined;
  return chromium.launch({
    executablePath:exe, headless:true, handleSIGINT:false,handleSIGTERM:false, timeout:25000,
    args:[...(sw?['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']:[]),
      '--disable-accelerated-2d-canvas','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']
  });
}
