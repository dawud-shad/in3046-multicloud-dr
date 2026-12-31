// Failover probe: calls GET /info at a constant rate and logs every request
// (time, status, response time, provider) so recovery time, throughput drop and recovery latency can be calculated after a provider is taken down.
// Run: k6 run --log-format json -e BASE_URL=https://<domain> scripts/load/failover-probe.js 2> results.jsonl
import http from 'k6/http';
import { check } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:5173';
const RATE = Number(__ENV.RATE || 10);    //Requests per second
const DURATION = __ENV.DURATION || '2m';  //How long to run

export const options = {
  scenarios: {
    probe: {
      executor: 'constant-arrival-rate',
      rate: RATE,
      timeUnit: '1s',
      duration: DURATION,
      preAllocatedVUs: 50, //Enough to keep the rate up while requests hang until the timeout
      maxVUs: 100,
    },
  },
};

export default function () {
  const sentAt = new Date().toISOString();
  const res = http.get(`${BASE_URL}/info`, { timeout: '5s' });

  //Read which cloud answered. Only a successful response has a provider.
  let provider = null;
  if (res.status === 200) {
    try {
      provider = res.json('provider');
    } catch (e) {
      provider = null;
    }
  }

  check(res, { 'status is 200': (r) => r.status === 200 });

  //One line per request, saved to the results file.
  console.log(JSON.stringify({
    t: sentAt,                             //When the request was sent
    status: res.status,                    //0 means no response: refused or timed out
    ms: Math.round(res.timings.duration),  //Response time in milliseconds
    provider,                              //"aws", "gcp", or null if it failed
    error: res.error || null,
  }));
}
