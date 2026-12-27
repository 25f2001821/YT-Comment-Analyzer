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

function drawPie() {
  let start = 0;
  const slices = [];
  $('legend').replaceChildren();
  $('pie').replaceChildren();
  for (const [value, cls, label] of KINDS) {
    const count = comments.filter((c) => c.sentiment === value).length;
    const end = start + (count / comments.length) * 100;
    slices.push(`var(--${cls}) ${start}% ${end}%`);
    const row = add($('legend'), 'div');
    add(row, 'i', undefined, cls);
    add(row, 'span', `${label} ${Math.round(end - start)}% (${count})`);
    if (end - start >= 4) {
      // Label at the middle of the slice; 0% is at 12 o'clock.
      const angle = ((start + end) / 2 / 100) * 2 * Math.PI;
      const text = add($('pie'), 'span', `${Math.round(end - start)}%`);
      text.style.left = `${50 + 32 * Math.sin(angle)}%`;
      text.style.top = `${50 - 32 * Math.cos(angle)}%`;
    }
    start = end;
  }
  $('pie').style.background = `conic-gradient(${slices.join(', ')})`;
}

// Places each word on a spiral from the centre until it overlaps nothing.
function drawCloud(words) {
  const canvas = $('cloud');
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  if (!words.length) return;
  const colors = ['#4c7ee8', '#1c8c5e', '#c9791a', '#9b5fc7', '#cc4438', '#178f9e'];
  const max = words[0][1];
  const min = words[words.length - 1][1];
  const placed = [];
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  words.forEach(([word, count], i) => {
    const size = 22 + 58 * Math.sqrt((count - min) / (max - min || 1));
    ctx.font = `600 ${size}px "Segoe UI", sans-serif`;
    const w = ctx.measureText(word).width + 8;
    const h = size * 1.1;
    for (let t = 0; t < 600; t += 1) {
      const angle = t * 0.35;
      const x = canvas.width / 2 + angle * 4 * Math.cos(angle) - w / 2;
      const y = canvas.height / 2 + angle * 2.4 * Math.sin(angle) - h / 2;
      const inside = x >= 0 && y >= 0 && x + w <= canvas.width && y + h <= canvas.height;
      const free = placed.every((p) => x + w < p.x || x > p.x + p.w || y + h < p.y || y > p.y + p.h);
      if (inside && free) {
        ctx.fillStyle = colors[i % colors.length];
        ctx.fillText(word, x + w / 2, y + h / 2);
        placed.push({ x, y, w, h });
        break;
      }
    }
  });
}

function svg(parent, tag, attrs, text) {
  const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [name, value] of Object.entries(attrs)) el.setAttribute(name, value);
  if (text !== undefined) el.textContent = text;
  parent.appendChild(el);
  return el;
}

function drawTrend() {
  $('trend').replaceChildren();
  const oneMonth = new Set(comments.map((c) => c.date.slice(0, 7))).size === 1;
  const period = (c) => (oneMonth ? c.date.slice(5) : c.date.slice(0, 7));
  const keys = [...new Set(comments.map(period))].sort().slice(-8);
  const chart = svg($('trend'), 'svg', { viewBox: '0 0 370 170', role: 'img', 'aria-label': 'Sentiment over time' });
  const x = (i) => (keys.length === 1 ? 200 : 45 + (i * 300) / (keys.length - 1));
  const y = (percent) => 140 - percent * 1.3;

  for (const percent of [0, 25, 50, 75, 100]) {
    svg(chart, 'line', { x1: 36, x2: 362, y1: y(percent), y2: y(percent), class: 'grid' });
    svg(chart, 'text', { x: 30, y: y(percent) + 3, 'text-anchor': 'end' }, `${percent}%`);
  }
  keys.forEach((key, i) => svg(chart, 'text', { x: x(i), y: 158, 'text-anchor': 'middle' }, key));

  for (const [value, cls, label] of KINDS) {
    const points = keys.map((key, i) => {
      const group = comments.filter((c) => period(c) === key);
      const count = group.filter((c) => c.sentiment === value).length;
      return { x: x(i), y: y((count / group.length) * 100), info: `${key} ${label}: ${count} of ${group.length}` };
    });
    svg(chart, 'polyline', { points: points.map((p) => `${p.x},${p.y}`).join(' '), class: `line ${cls}` });
    for (const p of points) {
      const dot = svg(chart, 'circle', { cx: p.x, cy: p.y, r: 3.5, class: `dot ${cls}` });
      svg(dot, 'title', {}, p.info);
    }
  }
}

function showOverview(data) {
  $('score').textContent = data.score;
  drawPie();

  $('stats').replaceChildren();
  for (const [label, number] of [['comments', data.total], ['commenters', data.commenters], ['words per comment', data.avg_words]]) {
    const box = add($('stats'), 'div');
    add(box, 'strong', number);
    add(box, 'span', label);
  }

  $('highlights').replaceChildren();
  const picks = [
    ['Top praise', comments.find((c) => c.sentiment === 1)],
    ['Top criticism', comments.find((c) => c.sentiment === -1)],
    ['Top unanswered question', comments.find((c) => c.text.includes('?') && c.replies === 0)],
  ];
  for (const [title, c] of picks) {
    if (!c) continue;
    add($('highlights'), 'h2', title);
    add($('highlights'), 'div', `${c.text.slice(0, 160)} (${c.likes} likes)`);
  }

  drawTrend();
  drawCloud(data.words);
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
    add(box, 'small', `Based on the ${data.read} most-liked detailed comments.`);
    const titles = { actions: 'Do next', fix: 'What to fix', liked: 'What worked', requests: 'What viewers want', discussion: 'What they think about the topic' };
    for (const [key, title] of Object.entries(titles)) {
      add(box, 'h2', title);
      const list = add(box, 'ul');
      if (!data[key].length) add(list, 'li', 'Nothing clear in the comments.');
      for (const item of data[key]) {
        const row = add(list, 'li', item.point);
        add(add(row, 'div'), 'small', `${item.count} cited, e.g. "${item.quote}"`);
      }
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