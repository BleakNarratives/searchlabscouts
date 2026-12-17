#!/usr/bin/env node
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const https = require('https');
const { URL } = require('url');

const vaultFile = path.join(os.homedir(), '.concierge', 'vault.json');
let target = 'http://127.0.0';
let activeCount = 0;

try {
  const vault = JSON.parse(fs.readFileSync(vaultFile, 'utf8'));
  const ready = (vault.providers || []).filter(
    (p) => p.no_key_required || (p.api_key && !p.api_key.startsWith('PASTE_'))
  );
  activeCount = ready.length;
  if (ready.length > 0) target = ready[0].base_url.replace(/\/$/, '') + '/models';
} catch (_) {}

const start = process.hrtime.bigint();
const parsed = new URL(target);
const client = parsed.protocol === 'https:' ? https : http;
const req = client.get(parsed, { timeout: 4000 }, (res) => {
  res.resume();
  const ms = Number(process.hrtime.bigint() - start) / 1e6;
  console.log(JSON.stringify({
    spark: 'spark_net_node', active_vault_slots: activeCount,
    primary_target: target, reachable: res.statusCode < 500,
    status_code: res.statusCode, latency_ms: Math.round(ms * 100) / 100
  }));
});
req.on('timeout', () => { req.destroy(); console.log(JSON.stringify({ spark: 'spark_net_node', active_vault_slots: activeCount, reachable: false, error: 'timeout' })); });
req.on('error', (e) => console.log(JSON.stringify({ spark: 'spark_net_node', active_vault_slots: activeCount, reachable: false, error: e.message })));
