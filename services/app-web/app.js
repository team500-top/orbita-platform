const DATA = {
  open: {t:'OPEN / Большой эфир', d:'Каждую среду в 19:00 МСК, 90 минут. Теория, разборы проектов, «Маршрут» первого шага. Бесплатно.',
         api:'/v1/open', action:'Зарегистрироваться на эфир', fields:['name','telegram_id','stage','niche']},
  club: {t:'Орбита Клаб · $50/мес', d:'Малая группа 8–10 человек, «Сейф знаний», менторская гостиная, питч-студия и «Барометр» с приватностью метрик.',
         api:'/v1/club', action:'Онбординг участника', fields:['user_id']},
  tracking: {t:'«Траектория» / Tracking', d:'3 бесплатные сессии под публикацию кейса → Traction $400, Unicorn $1 500, Individual $3 000+/мес. 50/50 с трекерами.',
         api:'/v1/tracking', action:'Заявка на 3 сессии', fields:['user_id','consent']},
  pulse: {t:'«Пульс» — витрина проектов', d:'Карточки проектов, динамика метрик, открытый уровень для инвесторов. Коммерческие данные и «Барометр» скрываются настройками основателя.',
         api:'/v1/pulse', action:'Добавить проект', fields:['user_id','name','slug','revenue_month_usd']},
  pitching: {t:'Питчинг', d:'Регулярные питч-сессии на площадках МТПП, Терры и Фонда Рыбакова; единая методология подготовки.',
         api:'/v1/pitching', action:'Подать проект на питч', fields:['project_id','venue','session_date']}
};
let CUR='open';
function render(){
  const x=DATA[CUR];
  document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('active',b.dataset.tab===CUR));
  document.getElementById('view').innerHTML = `<h1>${x.t}</h1><p>${x.d}</p>
    <div class="card"><h2>Данные сервиса</h2><pre id="info">загрузка...</pre></div>
    <div class="card"><h2>${x.action}</h2><div class="grid">${x.fields.map(f=>`<div><label>${f}</label><input id="f_${f}" placeholder="${f}"></div>`).join('')}</div>
    <p style="margin-top:14px"><button class="cta" onclick="send()">${x.action}</button></p><div id="msg"></div></div>`;
  fetch(x.api).then(r=>r.json()).then(d=>document.getElementById('info').textContent=JSON.stringify(d,null,2)).catch(()=>document.getElementById('info').textContent='недоступно');
}
async function send(){
  const x=DATA[CUR], body={};
  x.fields.forEach(f=>{let v=document.getElementById('f_'+f).value;
    if(f==='consent') v=(v.toLowerCase()==='true'||v==='1'||v==='да');
    else if(['user_id','telegram_id','project_id'].includes(f)) v=Number(v);
    else if(f==='revenue_month_usd') v=Number(v);
    if(v!=='' && v!==undefined) body[f]=v;});
  let url=x.api, method='POST';
  if(CUR==='club') url=`/v1/club/${body.user_id||1}/onboarding`;
  if(CUR==='tracking') url='/v1/tracking/lead';
  if(CUR==='pulse') url='/v1/pulse/project';
  if(CUR==='pitching') url='/v1/pitching/submit';
  const r=await fetch(url,{method,headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  document.getElementById('msg').textContent=JSON.stringify(await r.json());
}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{CUR=b.dataset.tab;render();});
render();
