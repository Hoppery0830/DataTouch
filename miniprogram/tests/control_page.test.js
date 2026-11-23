const fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('assert');
let page,calls=[],response={ok:true,status:{alive:true,state:1,mode:2,stage:0,online:7,fault:0,updatedAt:new Date()}};
const wx={cloud:{callFunction:q=>{calls.push(q);return Promise.resolve({result:response});}},showToast(){},stopPullDownRefresh(){}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../miniprogram/pages/control/control.js'),'utf8'),{
 require:()=>require('../miniprogram/utils/fmt.js'),wx,Page:p=>page=p,setTimeout:()=>1,clearTimeout(){},setInterval:()=>1,clearInterval(){},getApp:()=>({globalData:{}})
});
page.setData=function(p){Object.assign(this.data,p)};page.data.deviceId='dev';page._visible=true;
page.refresh=()=>{};
page._commandWatch={close(){}};
(async()=>{
 await page.loadStatus();await new Promise(r=>setImmediate(r));
 assert.equal(page.data.currentModeCmd,'mode_slide');assert.equal(page.data.motorState,1);
 const event=cmd=>({currentTarget:{dataset:{cmd}}});
 page.onSendCommand(event('start'));assert.equal(calls[calls.length-1].data.cmd,'start');
 await new Promise(r=>setImmediate(r));page.data.motorState=0;let n=calls.length;page.onSendCommand(event('start'));assert.equal(calls.length,n);
 page.data.motorState=7;page.data.motorAlive=true;page.data.sendingCmd='';
 n=calls.length;for(const cmd of ['start','arm','mode_press'])page.onSendCommand(event(cmd));assert.equal(calls.length,n);
 assert(page.formatItem({state:'failed',result:'capture_timeout'}).auxText.includes('采集超时'));
 page.onSendCommand(event('stop'));assert.equal(calls[calls.length-1].data.cmd,'stop');
 await new Promise(r=>setImmediate(r));
 page.data.motorAlive=false;page.data.sendingCmd='arm';page.onSendCommand(event('stop'));assert.equal(calls[calls.length-1].data.cmd,'stop');
 response={ok:true,status:{alive:false,state:1,mode:2,stage:0,updatedAt:new Date()}};
 await page.loadStatus();await new Promise(r=>setImmediate(r));assert.equal(page.data.currentModeCmd,'');assert(!page.data.motorAlive);
 assert.equal(page.formatItem({state:'failed',result:'busy'}).stateText,'失败');
 assert.equal(page.data.gatewayText,'在线');assert.equal(page.data.motorConnectionText,'离线');
 response.status.updatedAt=new Date(Date.now()-16000);
 await page.loadStatus();assert.equal(page.data.gatewayText,'离线（上报超时）');assert.equal(page.data.motorConnectionText,'待确认');
 // The watch can deliver before sendCommand returns the assigned ID.
 const baseline=Date.now();
 response={ok:true,status:{alive:true,state:0,mode:2,stage:0,updatedAt:baseline}};
 await page.loadStatus();
 response={ok:true,id:'my-press'};
 const before=calls.length;
 page.onSendCommand(event('mode_press'));
 const receipt={_id:'my-press',cmd:'mode_press',state:'done',result:'ok',doneAt:baseline+100};
 page.showCommands([receipt]);
 assert.equal(page.data.currentModeCmd,'mode_slide');
 await new Promise(r=>setImmediate(r));
 assert.equal(page.data.currentModeCmd,'mode_press');
 assert.equal(calls.length,before+1); // only sendCommand, no status round trip
 response={ok:true,status:{alive:true,state:0,mode:2,stage:0,updatedAt:baseline}};
 await page.loadStatus();
 assert.equal(page.data.currentModeCmd,'mode_press');
 response={ok:true,id:'my-rub'};
 page.onSendCommand(event('mode_rub'));
 await new Promise(r=>setImmediate(r));
 page.showCommands([receipt,{...receipt,_id:'other',cmd:'mode_rub'}]);
 assert.equal(page.data.currentModeCmd,'mode_press');
 page.showCommands([{...receipt,_id:'my-rub',cmd:'mode_rub',state:'failed',result:'busy'}]);
 assert.equal(page.data.currentModeCmd,'mode_press');
 response={ok:true,status:{alive:true,state:0,mode:2,stage:0,updatedAt:baseline+200}};
 await page.loadStatus();
 assert.equal(page.data.currentModeCmd,'mode_slide');
 response.status.alive=false;
 await page.loadStatus();
 assert.equal(page.data.currentModeCmd,'');
 console.log('PASS mini program: authoritative mode, ARMED gate, STOP bypasses busy/offline UI, stale mode cleared, failure label');
})().catch(e=>{console.error(e);process.exitCode=1;});
