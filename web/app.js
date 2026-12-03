const english = document.documentElement.lang === 'en';
const input = document.querySelector('#subscription');
const copy = document.querySelector('#copy-link');
const status = document.querySelector('#copy-status');
input.value = new URL(input.value, document.baseURI).href;
copy.hidden = false;
copy.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(input.value);
    status.textContent = english ? 'Playlist URL copied' : '已复制订阅地址';
  } catch {
    input.focus();
    input.select();
    status.textContent = english ? 'Press ⌘/Ctrl+C to copy' : '按 ⌘/Ctrl+C 复制地址';
  }
});

const filters = document.querySelector('#filters');
const buttons = [...filters.querySelectorAll('[data-filter]')];
const search = document.querySelector('#search');
const section = document.querySelector('#section');
const topic = document.querySelector('#topic');
const m3u = document.querySelector('#playlist-only');
const onsite = document.querySelector('#onsite-only');
const count = document.querySelector('#count');
const empty = document.querySelector('#empty');
const reset = document.querySelector('#reset');

function compact(value) {
  return value.toLocaleLowerCase().replace(/[\s\-·–—]/g, '');
}

const rows = [...document.querySelectorAll('#channels .channel')].map(row => ({
  element: row,
  text: compact(row.textContent)
}));

function filterChannels() {
  const region = buttons.find(button => button.getAttribute('aria-pressed') === 'true').dataset.filter;
  const query = search.value.trim().split(/\s+/).map(compact);
  let visible = 0;
  for (const { element, text } of rows) {
    const inRegion = region === 'all' || element.dataset.region === region;
    const inSection = section.value === 'all' || element.dataset.section === section.value;
    const inTopic = topic.value === 'all' || element.dataset.topic === topic.value;
    element.hidden = !inRegion || !inSection || !inTopic || (m3u.checked && element.dataset.kind !== 'm3u')
      || (onsite.checked && !element.querySelector('[data-player]')) || !query.every(term => text.includes(term));
    if (!element.hidden) visible += 1;
  }
  count.textContent = `${visible} ${english ? 'channels' : '个频道'}`;
  empty.hidden = visible > 0;
}

filters.hidden = false;
for (const button of buttons) {
  button.addEventListener('click', () => {
    for (const item of buttons) item.setAttribute('aria-pressed', String(item === button));
    filterChannels();
  });
}
search.addEventListener('input', filterChannels);
section.addEventListener('change', filterChannels);
topic.addEventListener('change', filterChannels);
onsite.addEventListener('change', filterChannels);
m3u.addEventListener('change', filterChannels);
reset.addEventListener('click', () => {
  search.value = '';
  section.value = 'all';
  topic.value = 'all';
  m3u.checked = false;
  onsite.checked = false;
  buttons[0].click();
  search.focus();
});
