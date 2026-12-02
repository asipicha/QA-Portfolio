'use strict';
const view = document.querySelector('#view');
const nav = document.querySelector('#nav');
const error = document.querySelector('#error');
const status = document.querySelector('#status');
let page = 'login';
let sort = 'name', search = '', taskFilter = 'all';
const money = cents => '$' + (cents / 100).toFixed(2);
const el = (tag, text, attrs = {}) => {
  const node = document.createElement(tag);
  if (text !== null) node.textContent = text;
  for (const [k,v] of Object.entries(attrs)) node.setAttribute(k,v);
  return node;
};
const button = (text, fn, attrs={}) => {
  const node = el('button',text,{type:'button',...attrs});
  node.addEventListener('click', () => act(fn)); return node;
};
function notice(text='') { status.textContent=text; error.hidden=true; error.textContent=''; }
function fail(text) { error.textContent=text; error.hidden=false; status.textContent=''; }
async function api(path, method='GET', body) {
  const res = await fetch('/api'+path,{method,headers:{'Content-Type':'application/json'},...(body === undefined ? {} : {body:JSON.stringify(body)})});
  const result = await res.json(); if (!res.ok) throw new Error(result.error || 'Request failed'); return result;
}
async function act(fn) { document.body.dataset.ready='false'; notice(); try { await fn(); } catch(e) { fail(e.message); } finally { document.body.dataset.ready='true'; } }
function field(form,label,name,type='text',value='') {
  const id='field-'+name; const input=el('input',null,{id,name,type,value});
  form.append(el('label',label,{for:id}),input); return input;
}
function choice(parent,label,id,options,value,onChange) {
  const select=el('select',null,{id});
  for (const [v,t] of options) select.append(el('option',t,{value:v}));
  select.value=value; if(onChange) select.addEventListener('change',()=>act(()=>onChange(select.value)));
  parent.append(el('label',label,{for:id}),select); return select;
}
function heading(text) { view.replaceChildren(el('h2',text)); }
async function updateCart() { document.querySelector('#cart-count').textContent=(await api('/cart')).count; }
function login() {
  page='login'; nav.hidden=true; heading('Sign in'); const form=el('form');
  const user=field(form,'Username','username'); const pass=field(form,'Password','password','password');
  form.append(el('button','Sign in',{type:'submit'}));
  form.addEventListener('submit',e=>{ e.preventDefault(); act(async()=>{ await api('/auth/login','POST',{username:user.value,password:pass.value}); nav.hidden=false; await updateCart(); await render('shop'); notice('Signed in'); }); });
  view.append(form);
}
async function render(next) {
  page=next;
  if (next==='shop') {
    heading('Product catalog'); const controls=el('div',null,{class:'controls'});
    const sortBox=el('div'); choice(sortBox,'Sort products','sort',[['name','Name A–Z'],['name_desc','Name Z–A'],['price','Price low to high'],['price_desc','Price high to low']],sort,async v=>{sort=v;await render('shop');});
    const searchForm=el('form'); const q=field(searchForm,'Search products','search','search',search); searchForm.append(el('button','Search',{type:'submit'})); searchForm.addEventListener('submit',e=>{e.preventDefault();act(async()=>{search=q.value;await render('shop');});}); controls.append(sortBox,searchForm); view.append(controls);
    const products=await api('/products?'+new URLSearchParams({sort,q:search})); const grid=el('div',null,{class:'cards','data-testid':'products'});
    if(!products.length) grid.append(el('p','No products found'));
    for (const p of products) { const card=el('article',null,{'data-product':p.id}); card.append(el('h3',p.name),el('p',money(p.price_cents),{'data-testid':'price'}),el('p',`Stock: ${p.stock}`),button('Add to cart',async()=>{const c=await api('/cart'); const old=c.items.find(x=>x.id===p.id);await api('/cart/'+p.id,'PUT',{quantity:(old?.quantity||0)+1});await updateCart();notice(p.name+' added to cart');},{'aria-label':'Add '+p.name+' to cart'})); grid.append(card); } view.append(grid);
  } else if (next==='cart') {
    heading('Shopping cart'); const c=await api('/cart');
    if(!c.items.length) view.append(el('p','Your cart is empty'));
    for(const i of c.items){const row=el('article',null,{'data-cart':i.id});row.append(el('h3',i.name));const input=field(row,'Quantity for '+i.name,'quantity-'+i.id,'number',i.quantity);input.min=1;input.max=10;row.append(button('Update',async()=>{await api('/cart/'+i.id,'PUT',{quantity:Number(input.value)});await updateCart();await render('cart');notice('Cart updated');},{'aria-label':'Update '+i.name}),button('Remove',async()=>{await api('/cart/'+i.id,'DELETE');await updateCart();await render('cart');notice('Item removed');},{'aria-label':'Remove '+i.name,class:'secondary'}));view.append(row);}
    view.append(el('p','Total: '+money(c.total_cents),{'data-testid':'total'}));
    if(c.items.length) view.append(button('Checkout',()=>render('checkout')));
  } else if (next==='checkout') {
    heading('Checkout');const form=el('form');const customer=field(form,'Customer name','customer');const postal=field(form,'Postal code','postal_code');form.append(el('button','Place order',{type:'submit'}),button('Cancel',()=>render('cart'),{class:'secondary'}));form.addEventListener('submit',e=>{e.preventDefault();act(async()=>{const o=await api('/orders','POST',{customer:customer.value,postal_code:postal.value});await updateCart();heading('Order confirmed');view.append(el('p','Order #'+o.id),el('p','Paid '+money(o.total_cents)));notice('Order placed');});});view.append(form);
  } else if (next==='orders') {
    heading('Order history');const orders=await api('/orders');if(!orders.length)view.append(el('p','No orders yet'));for(const o of orders){const row=el('article',null,{'data-order':o.id});row.append(el('h3','Order #'+o.id),el('p',o.customer),el('p',money(o.total_cents)));view.append(row);}
  } else if (next==='tasks') {
    heading('Task board');const form=el('form');const title=field(form,'Task title','title');const desc=field(form,'Description','description');const priority=choice(form,'Priority','priority',[['low','Low'],['normal','Normal'],['high','High']],'normal');form.append(el('button','Add task',{type:'submit'}));form.addEventListener('submit',e=>{e.preventDefault();act(async()=>{await api('/tasks','POST',{title:title.value,description:desc.value,priority:priority.value});await render('tasks');notice('Task created');});});view.append(form);
    choice(view,'Filter tasks','task-filter',[['all','All'],['open','Open'],['done','Done']],taskFilter,async v=>{taskFilter=v;await render('tasks');});
    const tasks=await api('/tasks?status='+taskFilter);const grid=el('div',null,{class:'cards','data-testid':'tasks'});if(!tasks.length)grid.append(el('p','No tasks found'));
    for(const t of tasks){const row=el('article',null,{'data-task':t.id});row.append(el('h3',t.title),el('p',t.description),el('p','Priority: '+t.priority),el('p','Status: '+t.status));const controls=el('div',null,{class:'task-actions'});controls.append(button(t.status==='open'?'Complete':'Reopen',async()=>{await api('/tasks/'+t.id,'PUT',{status:t.status==='open'?'done':'open'});await render('tasks');},{'aria-label':(t.status==='open'?'Complete ':'Reopen ')+t.title}),button('Edit',async()=>{heading('Edit task');const edit=el('form');const val=field(edit,'Task title','title','text',t.title);const d=field(edit,'Description','description','text',t.description);const pri=choice(edit,'Priority','priority',[['low','Low'],['normal','Normal'],['high','High']],t.priority);edit.append(el('button','Save task',{type:'submit'}),button('Cancel',()=>render('tasks'),{class:'secondary'}));edit.addEventListener('submit',e=>{e.preventDefault();act(async()=>{await api('/tasks/'+t.id,'PUT',{title:val.value,description:d.value,priority:pri.value});await render('tasks');notice('Task updated');});});view.append(edit);},{'aria-label':'Edit '+t.title,class:'secondary'}),button('Delete',async()=>{await api('/tasks/'+t.id,'DELETE');await render('tasks');notice('Task deleted');},{'aria-label':'Delete '+t.title,class:'secondary'}));row.append(controls);grid.append(row);}view.append(grid);
  }
}
nav.querySelectorAll('[data-page]').forEach(b=>b.addEventListener('click',()=>act(()=>render(b.dataset.page))));
document.querySelector('#logout').addEventListener('click',()=>act(async()=>{await api('/auth/logout','POST',{});sort='name';search='';taskFilter='all';login();notice('Signed out');}));
act(async()=>{try{await api('/me');nav.hidden=false;await updateCart();await render('shop');}catch(e){login();}});
