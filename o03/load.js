// 20 người dùng ảo trong 20 giây; trượt ngưỡng thì k6 báo lỗi
import http from 'k6/http';
import { check } from 'k6';
export const options = { vus: 20, duration: '20s', thresholds: { http_req_failed: ['rate<0.01'], http_req_duration: ['p(95)<300', 'p(99)<600'] } };
export default () => check(http.get(`http://127.0.0.1:8000/balance/${1 + Math.floor(Math.random() * 50)}`), { 'có số dư': r => r.status === 200 });
