import http from 'k6/http';
import { check, fail, sleep } from 'k6';

// A deliberately small workload on the isolated local practice service only.
const base = __ENV.BASE_URL || 'http://127.0.0.1:8765';
if (!/^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/.test(base)) throw new Error('Only local practice targets are supported');
export const options = {
  scenarios: {
    health: {executor:'constant-vus',vus:1,duration:'10s',exec:'health',startTime:'0s'},
    catalog: {executor:'constant-vus',vus:2,duration:'10s',exec:'catalog',startTime:'11s'},
    cart: {executor:'constant-vus',vus:2,duration:'10s',exec:'cart',startTime:'22s'},
    tasks: {executor:'constant-vus',vus:2,duration:'10s',exec:'tasks',startTime:'33s'},
    search: {executor:'constant-vus',vus:2,duration:'10s',exec:'search',startTime:'44s'},
  },
  thresholds: {
    http_req_failed:['rate<0.01'], checks:['rate>0.99'],
    'http_req_duration{scenario:health}':['p(95)<500'],
    'http_req_duration{scenario:catalog}':['p(95)<750'],
    'http_req_duration{scenario:cart}':['p(95)<750'],
    'http_req_duration{scenario:tasks}':['p(95)<750'],
    'http_req_duration{scenario:search}':['p(95)<750'],
  },
};
export function setup(){
  const creds={username:'load_'+Date.now(),password:'local-performance-test'};
  const params={headers:{'Content-Type':'application/json'}};
  const register=http.post(base+'/api/auth/register',JSON.stringify(creds),params);if(register.status!==201) fail('Registration failed');
  const login=http.post(base+'/api/auth/login',JSON.stringify(creds),params);if(login.status!==200) fail('Login failed');
  return {token:login.json('token')};
}
function get(path,data){return http.get(base+path,{headers:{Authorization:'Bearer '+data.token}});}
export function health(){const r=http.get(base+'/health');check(r,{'health: 200':x=>x.status===200,'health: ok':x=>x.json('status')==='ok'});sleep(0.25);}
export function catalog(d){const r=get('/api/products',d);check(r,{'catalog: 200':x=>x.status===200,'catalog: 5 products':x=>x.json().length===5});sleep(0.25);}
export function cart(d){const r=get('/api/cart',d);check(r,{'cart: 200':x=>x.status===200,'cart: empty':x=>x.json('count')===0});sleep(0.25);}
export function tasks(d){const r=get('/api/tasks',d);check(r,{'tasks: 200':x=>x.status===200,'tasks: array':x=>Array.isArray(x.json())});sleep(0.25);}
export function search(d){const r=get('/api/products?q=MUG',d);check(r,{'search: 200':x=>x.status===200,'search: exact match':x=>x.json().length===1&&x.json()[0].name==='Travel Mug'});sleep(0.25);}
