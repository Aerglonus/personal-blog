const menu = document.querySelector('#menu')
const nav = document.querySelector('#nav')
function setMenu(open) {
  nav.classList.toggle('open', open)
  menu.setAttribute('aria-expanded', String(open))
}
menu.onclick = () => setMenu(!nav.classList.contains('open'))
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') setMenu(false)
})
const theme = document.querySelector('#theme')
const root = document.documentElement
const labels = root.lang === 'ko'
  ? { code: '코드', copy: '복사', copied: '복사됨', selected: '선택됨' }
  : { code: 'Code', copy: 'Copy', copied: 'Copied!', selected: 'Selected' }
function showTheme() {
  theme.textContent = root.dataset.theme === 'light' ? '☾' : '☼'
}
showTheme()
theme.onclick = () => {
  root.dataset.theme = root.dataset.theme === 'light' ? 'dark' : 'light'
  showTheme()
  try { localStorage.setItem('theme', root.dataset.theme) } catch {}
}
for (const pre of document.querySelectorAll('.prose pre')) {
  const box = document.createElement('div')
  box.className = 'snippet'
  const tools = document.createElement('div')
  tools.className = 'toolbar'
  const copy = document.createElement('button')
  copy.textContent = labels.copy
  copy.onclick = async () => {
    try {
      await navigator.clipboard.writeText(pre.textContent)
      copy.textContent = labels.copied
    } catch {
      window.getSelection().selectAllChildren(pre)
      copy.textContent = labels.selected
    }
    setTimeout(() => copy.textContent = labels.copy, 2000)
  }
  tools.append(pre.querySelector('code')?.dataset.lang || labels.code, copy)
  pre.before(box)
  box.append(tools, pre)
}
const query = document.querySelector('#query')
if (query) {
  const rows = [...document.querySelectorAll('.row')]
  const index = new Map()
  function filter() {
    const term = query.value.trim().toLowerCase()
    for (const row of rows) {
      const path = row.querySelector('h3 a').pathname
      row.hidden = !(row.textContent + (index.get(path) || '')).toLowerCase().includes(term)
    }
    document.querySelector('#empty').hidden = rows.some(row => !row.hidden)
  }
  query.oninput = filter
  fetch('index.json').then(r => r.json()).then(posts => {
    for (const post of posts) index.set(post.permalink, post.content + ' ' + post.tags)
    filter()
  }).catch(filter)
}
