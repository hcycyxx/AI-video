import chromium from '@sparticuz/chromium';
import {spawnSync} from 'node:child_process';
const bin=await chromium.executablePath();
const result=spawnSync(process.execPath, ['node_modules/@remotion/cli/remotion-cli.js','render','index.jsx','LostSock',process.argv[2]??'lost-sock.mp4','--browser-executable='+bin,'--codec=h264','--concurrency=2','--log=warn'],{stdio:'inherit'});
process.exit(result.status??1);
