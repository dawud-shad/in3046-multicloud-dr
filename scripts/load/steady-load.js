// Steady load test: sends a fixed number of requests per second,
// so any drop in successful requests during a failure is measurable.
import http from 'k6/http';
import { check } from 'k6';

// Where to send requests. Override when running, e.g.
//   k6 run -e BASE_URL=https://our-domain -e TARGET_PATH=/info scripts/load/steady-load.js
const BASE_URL = __ENV.BASE_URL || 'http://localhost:5173';
const TARGET_PATH = __ENV.TARGET_PATH || '/';

export const options = {
  scenarios: {
    steady: {
      executor: 'constant-arrival-rate', // same rate no matter how slow responses get
      rate: 5,                           // 5 requests...
      timeUnit: '1s',                    // ...per second
      duration: '30s',
      preAllocatedVUs: 10,               // virtual users available to send them
    },
  },
};

export default function () {
  const res = http.get(`${BASE_URL}${TARGET_PATH}`, { timeout: '5s' });
  check(res, { 'status is 200': (r) => r.status === 200 });
}
