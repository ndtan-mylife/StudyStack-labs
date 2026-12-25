// 20 virtual users for 20 seconds; k6 reports an error when a threshold fails
import http from 'k6/http';
import { check } from 'k6';
export const options = { vus: 20, duration: '20s', thresholds: { http_req_failed: ['rate<0.01'], http_req_duration: ['p(95)<300', 'p(99)<600'] } };
export default () => check(http.get(`http://127.0.0.1:8000/balance/${1 + Math.floor(Math.random() * 50)}`), { 'has a balance': r => r.status === 200 });
