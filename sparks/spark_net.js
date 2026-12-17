#!/usr/bin/env node
const http = require('http');
const https = require('https');
const { URL } = require('url');
const endpoint = process.env.LLM_ENDPOINT || 'http://127.0.0';

const start = process.hrtime.bigint();
let parsed;
try { parsed = new URL(endpoint); } catch (e) {
  console.log(JSON.stringify({ spark: 'spark_net_node', reachable: false, error: e.message }));
  process.exit(0);
}
const client = parsed.protocol === 'https:' ? https : http;
const req = client.get(parsed, { timeout: 4000 }, (res) => {
  let body = '';
  res.on('data', (c) => body += c);
  res.on('end', () => {
    const ms = Number(process.hrtime.bigint() - start) / 1e6;
    let models = [];
    try { models = (JSON.parse(body).data || []).map((m) => m.id); } catch (_) {}
    console.log(JSON.stringify({
      spark: 'spark_net_node', reachable: res.statusCode < 400,
      status_code: res.statusCode, latency_ms: Math.round(ms * 100) / 100, discovered_models: models
    }));
  });
});
req.on('timeout', () => { req.destroy(); console.log(JSON.stringify({ spark: 'spark_net_node', reachable: false, error: 'timeout' })); });
req.on('error', (e) => console.log(JSON.stringify({ spark: 'spark_net_node', reachable: false, error: e.message })));
