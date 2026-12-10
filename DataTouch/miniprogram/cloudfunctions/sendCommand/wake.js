'use strict';

const https = require('https');

// Delivery is optional: commands already exist in the durable poll queue.
async function notifyDevice(deviceId, cmd, id, expiresAt) {
  const url = process.env.WAKE_NOTIFY_URL;
  const key = process.env.WAKE_NOTIFY_KEY;
  if (!url || !key) return;
  try {
    await new Promise((resolve, reject) => {
      const headers = { Authorization: 'Bearer ' + key, 'X-Device-Id': deviceId };
      if (['mode_press','mode_rub','mode_slide'].includes(cmd)) {
        headers['X-Mode-Command'] = [cmd, id, expiresAt].join(' ');
      }
      const request = https.request(url, {
        method: 'POST',
        headers
      }, res => {
        res.resume();
        if (res.statusCode === 204) resolve();
        else reject(new Error('HTTP ' + res.statusCode));
      });
      const timeout = setTimeout(() => request.destroy(new Error('timeout')), 1000);
      request.on('close', () => clearTimeout(timeout));
      request.on('error', reject);
      request.end();
    });
  } catch (err) {
    console.warn('[sendCommand] Wake unavailable; command remains queued:', err.code || err.message);
  }
}

module.exports = { notifyDevice };
