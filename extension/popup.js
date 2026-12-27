const API = 'http://127.0.0.1:5000';
const $ = (id) => document.getElementById(id);
const KINDS = [[1, 'pos', 'Positive'], [0, 'neu', 'Neutral'], [-1, 'neg', 'Negative']];
let videoId = null;
let comments = [];

function add(parent, tag, text, className) {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  if (className) el.className = className;
  parent.appendChild(el);
  return el;
}

function drawSplit(parent, list) {
  parent.replaceChildren();
  for (const [value, cls, label] of KINDS) {
    const count = list.filter((c) => c.sentiment === value).length;
    const part = add(parent, 'div', undefined, cls);
    part.style.width = `${(count / list.length) * 100}%`;
    part.title = `${label}: ${count}`;
  }
}

async function getVideoId() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab.url) return null;
  const url = new URL(tab.url);
  if (url.hostname !== 'www.youtube.com') return null;
  if (url.pathname.startsWith('/shorts/')) return url.pathname.split('/')[2];
  return url.searchParams.get('v');
}

async function post(path) {
  const response = await fetch(`${API}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ video_id: videoId }),
  }).catch(() => { throw new Error('Cannot reach the backend. Check that Flask is running.'); });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error);
  return data;
}

function showOverview(data) {
  $('score').textContent = data.score;
  drawSplit($('split'), comments);

  $('legend').replaceChildren();
  for (const [value, , label] of KINDS) {
    const count = comments.filter((c) => c.sentiment === value).length;
    add($('legend'), 'span', `${label} ${Math.round((count / comments.length) * 100)}%`);
  }

  $('stats').replaceChildren();
  for (const [label, number] of [['comments', data.total], ['commenters', data.commenters], ['words per comment', data.avg_words]]) {
    const box = add($('stats'), 'div');
    add(box, 'strong', number);
    add(box, 'span', label);
  }

  $('trend').replaceChildren();
  const months = [...new Set(comments.map((c) => c.month))].sort().slice(-8);
  for (const month of months) {
    const inMonth = comments.filter((c) => c.month === month);
    const row = add($('trend'), 'div', undefined, 'row');
    add(row, 'small', month);
    drawSplit(add(row, 'div', undefined, 'split'), inMonth);
    add(row, 'small', inMonth.length);
  }

  $('words').replaceChildren();
  for (const [word, count] of data.words) add($('words'), 'span', `${word} ${count}`);
}

function showComments() {
  const filter = $('filter').value;
  const shown = comments.filter((c) => {
    if (filter === 'all') return true;
    if (filter === 'questions') return c.text.includes('?') && c.replies === 0;
    return c.sentiment === Number(filter);
  });
  $('list').replaceChildren();
  for (const c of shown.slice(0, 50)) {
    const item = add($('list'), 'li', undefined, `s${c.sentiment}`);
    add(item, 'div', c.text);
    add(item, 'small', `${c.likes} likes, ${c.replies} replies`);
  }
  if (!shown.length) add($('list'), 'li', 'No comments in this group.');
}

$('run').addEventListener('click', async () => {
  $('run').disabled = true;
  $('report').hidden = true;
  $('insights').replaceChildren();
  $('status').textContent = 'Reading comments…';
  try {
    videoId = await getVideoId();
    if (!videoId) throw new Error('This tab is not a YouTube video.');
    const data = await post('/analyze');
    comments = data.comments;
    showOverview(data);
    showComments();
    $('report').hidden = false;
    $('status').textContent = `${data.skipped} comments skipped as unreadable by the model.`;
  } catch (error) {
    $('status').textContent = error.message;
  } finally {
    $('run').disabled = false;
  }
});

$('generate').addEventListener('click', async () => {
  const box = $('insights');
  $('generate').disabled = true;
  box.replaceChildren();
  add(box, 'p', 'Writing the report…');
  try {
    const data = await post('/insights');
    box.replaceChildren();
    const titles = { liked: 'What viewers liked', disliked: 'What to fix', questions: 'What they are asking', ideas: 'Video ideas', actions: 'Next steps' };
    for (const [key, title] of Object.entries(titles)) {
      add(box, 'h2', title);
      const list = add(box, 'ul');
      const items = Array.isArray(data[key]) && data[key].length ? data[key] : ['Nothing clear in the comments.'];
      items.forEach((text) => add(list, 'li', String(text)));
    }
  } catch (error) {
    box.replaceChildren();
    add(box, 'p', error.message);
  } finally {
    $('generate').disabled = false;
  }
});

$('filter').addEventListener('change', showComments);

document.querySelectorAll('nav button').forEach((tab) => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('nav button').forEach((b) => b.classList.toggle('active', b === tab));
    for (const id of ['overview', 'comments', 'ai']) $(id).hidden = id !== tab.dataset.tab;
  });
});