'use strict';

const http = require('node:http');
const { timingSafeEqual } = require('node:crypto');
const { WebSocket, WebSocketServer } = require('ws');

// Gateway for this deployment. Only server configuration can select the upstream.
async function deviceCommand(payload) {
  const url = process.env.DEVICE_COMMAND_URL ||
    'https://cloud1-d5gncnkxj2606d114-1487403371.ap-shanghai.app.tcloudbase.com/deviceCommand';
  const response = await fetch(url, {method:'POST', redirect:'error', signal:AbortSignal.timeout(8000),
    headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
  if (!response.ok) throw Error('deviceCommand HTTP failure');
  const result = await response.json();
  if (result.ok !== true) throw Error('deviceCommand rejected request');
  return result;
}

function createService({ deviceId, deviceKey, notifyKey, upstream = deviceCommand }) {
  if (!/^[\w-]{1,64}$/.test(deviceId || '') ||
      ![deviceKey, notifyKey].every(key => /^[a-f0-9]{64}$/i.test(key || '')) ||
      deviceKey === notifyKey) {
    throw new Error('Configure DEVICE_ID and two distinct 64-hex-character keys');
  }

  function authorized(req, key) {
    const expected = Buffer.from('Bearer ' + key);
    const actual = Buffer.from(req.headers.authorization || '');
    return actual.length === expected.length && timingSafeEqual(actual, expected);
  }

  let device;
  const ws = new WebSocketServer({ noServer: true, maxPayload: 1024 });
  const server = http.createServer((req, res) => {
    req.resume();
    if (req.method === 'GET' && req.url === '/health') return res.writeHead(200).end('ok');
    if (req.method !== 'POST' || req.url !== '/notify') return res.writeHead(404).end();
    if (!authorized(req, notifyKey)) return res.writeHead(401).end();
    if (req.headers['x-device-id'] !== deviceId || device?.readyState !== WebSocket.OPEN) {
      return res.writeHead(404).end();
    }
    if (device.controlV2) {
      device.dispatch();
      return res.writeHead(204).end();
    }
    const command = req.headers['x-mode-command'];
    if (command && !/^mode_(press|rub|slide) [a-f0-9]{24,32} [0-9]{13}$/.test(command))
      return res.writeHead(400).end();
    device.send(device.modePush && command ? command : 'wake', err => res.writeHead(err ? 503 : 204).end());
  });

  server.on('upgrade', (req, socket, head) => {
    socket.on('error', () => socket.destroy());
    if (req.url !== '/device' || req.headers['x-device-id'] !== deviceId ||
        !authorized(req, deviceKey)) {
      socket.end('HTTP/1.1 401 Unauthorized\r\nConnection: close\r\n\r\n');
      return;
    }
    ws.handleUpgrade(req, socket, head, client => {
      device?.terminate();
      device = client;
      client.modePush = req.headers['x-mode-push'] === '1';
      client.on('error', () => client.terminate());
      client.on('close', () => { if (device === client) device = undefined; });
      client.controlV2 = req.headers['x-control-version'] === '2';
      let latestStatus, writingStatus = false;
      let token, running = false, requested = false, inFlight = 0;
      const open = () => device === client && client.readyState === WebSocket.OPEN;
      const call = fields => upstream({...fields, deviceId, token});
      client.dispatch = async () => {
        requested = true;
        if (running || !token) return;
        running = true;
        try {
          while (requested && open()) {
            requested = false;
            const {commands} = await call({action:'dispatch'});
            if (!open()) break;
            for (const {cmd,id,ts} of commands) client.send(cmd + ' ' + id + ' ' + (ts + 60000));
            if (commands.length) requested = true; // drain backlog after reconnect
          }
        } catch { client.terminate(); } finally { running = false; }
      };
      client.on('message', async (data, binary) => {
        if (!client.controlV2 || binary || !open() || inFlight >= 4) return client.close(1008);
        ++inFlight;
        try {
          const msg = JSON.parse(data);
          if (msg.action === 'ready' && !token && typeof msg.token === 'string' && msg.token.length) {
            token = msg.token;
            await client.dispatch();
          } else if (token && msg.action === 'ack' && /^[a-f0-9]{24,32}$/.test(msg.id) &&
                     /^[a-z_]{1,32}$/.test(msg.result)) {
            await call({action:'ack', id:msg.id, result:msg.result});
            if (open()) client.send('stored ' + msg.id + ' ' + msg.result);
          } else if (token && msg.action === 'status' && msg.status && typeof msg.status === 'object') {
            latestStatus = msg.status;
            if (!writingStatus) {
              writingStatus = true;
              try {
                while (latestStatus && open()) {
                  const status = latestStatus;
                  latestStatus = undefined;
                  await call({action:'status',status});
                }
              } finally { writingStatus = false; }
            }
          } else client.close(1008);
        } catch { client.terminate(); } finally { --inFlight; }
      });
    });
  });
  return server;
}

if (require.main === module) {
  createService({
    deviceId: process.env.DEVICE_ID,
    deviceKey: process.env.DEVICE_WS_KEY,
    notifyKey: process.env.WAKE_NOTIFY_KEY
  }).listen(Number(process.env.PORT || 8080), '0.0.0.0');
}

module.exports = { createService };
