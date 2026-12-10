'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { once } = require('node:events');
const { WebSocket } = require('ws');
const { createService } = require('./server');

test('only the matching device receives an authenticated wake; offline devices fall back to poll', async t => {
  const deviceKey = 'a'.repeat(64);
  const notifyKey = 'b'.repeat(64);
  const deviceId = 'esp32-dev01';
  const server = createService({ deviceId, deviceKey, notifyKey });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  t.after(() => server.close());
  const host = '127.0.0.1:' + server.address().port;
  const headers = (key, id) => ({ authorization: 'Bearer ' + key, 'x-device-id': id });
  const notify = async (key = notifyKey, id = deviceId) => (await fetch('http://' + host + '/notify', {
    method: 'POST', headers: headers(key, id)
  })).status;
  const connect = key => new WebSocket('ws://' + host + '/device', { headers: headers(key, deviceId) });
  assert.equal(await notify(), 404);
  const [err] = await once(connect(notifyKey), 'error');
  assert.match(err.message, /401/);
  const device = connect(deviceKey);
  t.after(() => device.terminate());
  await once(device, 'open');
  assert.equal(await notify(deviceKey), 401);
  assert.equal(await notify(notifyKey, 'other'), 404);
  const message = once(device, 'message');
  assert.equal(await notify(), 204);
  assert.equal((await message)[0].toString(), 'wake');
  const modern = new WebSocket('ws://' + host + '/device', {headers:{
    ...headers(deviceKey, deviceId), 'X-Mode-Push':'1'
  }});
  t.after(() => modern.terminate());
  await once(modern, 'open');
  const frame = 'mode_slide ' + 'a'.repeat(32) + ' ' + (Date.now()+60000);
  const pushed = once(modern, 'message');
  const postMode = value => fetch('http://' + host + '/notify', {method:'POST',
    headers:{...headers(notifyKey, deviceId),'X-Mode-Command':value}});
  assert.equal((await postMode(frame)).status,204);
  assert.equal((await pushed)[0].toString(),frame);
  assert.equal((await postMode(frame.replace('mode_slide','start'))).status,400);
  modern.close();
  await once(modern, 'close');
  assert.equal(await notify(), 404);
});

test('control socket dispatches all seven commands and confirms only persisted receipts', async t => {
  const deviceId = 'esp32-dev01', deviceKey = 'a'.repeat(64), notifyKey = 'b'.repeat(64);
  const names = ['mode_press','mode_rub','mode_slide','arm','start','stop','reset'];
  const batch = names.map((cmd,i) => ({cmd,id:String(i).padStart(32,'0'),ts:Date.now()}));
  let calls = 0, recorded;
  const server = createService({deviceId,deviceKey,notifyKey,upstream: async msg => {
    assert.equal(msg.deviceId,deviceId);
    assert.equal(msg.token,'device-test-token');
    if (msg.action === 'dispatch') return {commands:calls++ === 0 ? batch : []};
    recorded = msg;
    return {ok:true};
  }});
  server.listen(0,'127.0.0.1');
  await once(server,'listening');
  t.after(()=>server.close());
  const ws = new WebSocket('ws://127.0.0.1:'+server.address().port+'/device',{headers:{
    authorization:'Bearer '+deviceKey,'x-device-id':deviceId,'x-control-version':'2'}});
  t.after(()=>ws.terminate());
  await once(ws,'open');
  const frames = [];
  const delivered = new Promise(resolve=>ws.on('message',data=>{
    frames.push(data.toString());
    if(frames.length===batch.length) resolve();
  }));
  ws.send(JSON.stringify({action:'ready',token:'device-test-token'}));
  await delivered;
  assert.deepEqual(frames,batch.map(c=>[c.cmd,c.id,c.ts+60000].join(' ')));
  const stored = once(ws,'message');
  ws.send(JSON.stringify({action:'ack',deviceId:'other',id:batch[0].id,result:'ok'}));
  assert.equal((await stored)[0].toString(),'stored '+batch[0].id+' ok');
  assert.equal(recorded.action,'ack');
});
