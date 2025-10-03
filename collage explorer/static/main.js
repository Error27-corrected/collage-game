const storyEl = document.getElementById('story');
const optionsEl = document.getElementById('options');
const achievementsEl = document.getElementById('achievements');

async function fetchState(){
  const res = await fetch('/state');
  return res.json();
}

function renderAchievements(list){
  achievementsEl.innerHTML = '';
  list.forEach(a => {
    const span = document.createElement('span');
    span.className = 'badge';
    span.textContent = a;
    achievementsEl.appendChild(span);
  })
}

function renderNode(data){
  storyEl.innerHTML = data.node.text;
  optionsEl.innerHTML = '';
  data.node.options.forEach(opt => {
    const btn = document.createElement('button');
    btn.className = 'choice';
    btn.textContent = opt.label;
    btn.addEventListener('click', () => sendChoice(opt.id));
    optionsEl.appendChild(btn);
  });
  renderAchievements(data.achievements || []);
}

function renderEnding(payload){
  const { ending } = payload;
  storyEl.innerHTML = `
    <div class="ending">
      <div style="font-weight:700; margin-bottom:6px;">${ending.title}</div>
      <div>${ending.text}</div>
    </div>
  `;
  optionsEl.innerHTML = '';
  const again = document.createElement('button');
  again.className = 'btn-action';
  again.textContent = 'Return to Campus Gate';
  again.addEventListener('click', async () => {
    await fetch('/restart', { method:'POST' });
    hydrate();
  });
  optionsEl.appendChild(again);
  renderAchievements(payload.achievements || []);
}

async function sendChoice(id){
  const res = await fetch('/choice', { method:'POST', headers:{ 'Content-Type':'application/json' }, body:JSON.stringify({ id }) });
  const data = await res.json();
  if(data.is_ending){ renderEnding(data); } else { renderNode(data); }
}

async function hydrate(){
  const data = await fetchState();
  if(data.is_ending){ renderEnding(data); } else { renderNode(data); }
}

hydrate();

