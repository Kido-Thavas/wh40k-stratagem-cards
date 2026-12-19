// Helpers that turn the Wahapedia export HTML into something the card templates can style.
const parse = (html) => new DOMParser().parseFromString(`<body>${html}</body>`, 'text/html').body

export function tidy(root) {
  root.innerHTML = root.innerHTML.replace(/\$[A-Z]+\$/g, '')                         // leftover placeholders such as $FAQ$
  root.querySelectorAll('span.hi_custom').forEach((s) => {                          // section headings become bold block headings
    const b = document.createElement('b'); b.className = 'h'; b.innerHTML = s.innerHTML; s.replaceWith(b)
    if (b.previousSibling) b.before(document.createElement('br'), document.createElement('br'))
  })
  for (let d; (d = root.querySelector('div.Columns2, div.BreakInsideAvoid:not(.frameBright)'));) d.replaceWith(...d.childNodes)   // layout wrappers
  root.querySelectorAll('a').forEach((a) => {
    if (!a.getAttribute('href')) { a.remove(); return }            // anchors such as <a id="CONSERVAI">
    const s = document.createElement('span'); s.className = 'lnk'; s.innerHTML = a.innerHTML; a.replaceWith(s)
  })
  root.querySelectorAll('span.tooltip00016, [data-tooltip-content]').forEach((s) => s.replaceWith(...s.childNodes))
  root.querySelectorAll('.tt').forEach((s) => s.classList.add('kwbu'))
  return root
}

// Group the flat export HTML (text, <br><br>, <ul>, <div> ...) into paragraph blocks.
export function blocks(html) {
  const root = tidy(parse(html)), out = []
  let cur = [], br = 0
  const flush = () => { const t = cur.map((n) => n.outerHTML ?? n.textContent).join('').trim(); if (t.replace(/<[^>]+>/g, '').trim()) out.push(`<p>${t}</p>`); cur = []; br = 0 }
  for (const n of [...root.childNodes]) {
    if (n.nodeName === 'BR') { br++; if (br >= 2) flush(); continue }
    if (n.nodeType === 1 && ['UL', 'OL', 'DIV', 'TABLE', 'P'].includes(n.nodeName)) { flush(); out.push(n.outerHTML); continue }
    if (br === 1) cur.push(document.createElement('br'))
    br = 0; cur.push(n.nodeType === 3 ? Object.assign(document.createElement('span'), { textContent: n.textContent }) : n)
  }
  flush(); return out
}
export const textOf = (html) => parse(html).textContent.replace(/\s+/g, ' ').trim()

// Turn one exported ".str11Wrap" box into { name, number, bar, rows, icon }.
export function box(el) {
  tidy(el)
  const name = el.querySelector('.str11Name'); const num = name?.querySelector('.h_number'); const number = num?.textContent.trim() || ''
  num?.remove()
  const text = el.querySelector('.str11Text'); const rows = []; let bar = ''; let cur = []
  const push = () => { const h = cur.map((n) => n.outerHTML ?? n.textContent).join('').trim(); if (h.replace(/<[^>]+>/g, '').trim()) rows.push(h); cur = [] }
  for (const n of [...(text?.childNodes ?? [])]) {
    if (n.nodeType === 1 && n.classList.contains('str11Line')) { push(); continue }
    if (n.nodeType === 1 && (n.classList.contains('strBg') || n.classList.contains('strGreyBg'))) { push(); bar = n.innerHTML; continue }
    cur.push(n)
  }
  push()
  const icon = (el.querySelector('.str11Icon')?.className.match(/str11A(\w+)/) || [])[1] || ''     // only boxes with a real icon (e.g. Shock Disembark) get one
  return { name: name?.textContent.trim() || '', number, bar, rows: rows.map((r) => r.replace(/^(<br>)+|(<br>)+$/g, '')), icon: icon.toLowerCase() }
}

export function ability(html) {
  const root = parse(html)
  const boxes = [...root.querySelectorAll('.str11Wrap')].map((e) => box(e))
  const favEl = root.querySelector('.frameBright'); let fav = null
  if (favEl) { tidy(favEl); const t = favEl.querySelector('b.h, .hi_custom'); const lg = favEl.querySelector('.legend2'); const ex = favEl.querySelector('.redExample')
    fav = { title: t?.textContent.trim() || '', legend: lg?.textContent.trim() || '', example: ex?.innerHTML || '' }
    t?.remove(); lg?.remove(); ex?.remove(); fav.html = favEl.innerHTML.replace(/^(\s|<br>)+|(\s|<br>)+$/g, '') }
  root.querySelectorAll('.str11Wrap, .frameBright').forEach((e) => e.remove())
  return { boxes, fav, intro: root.innerHTML.replace(/<div class="(Columns2|BreakInsideAvoid)[^"]*">\s*<\/div>/g, '').replace(/(<br>|\s)+$/g, '') }
}
