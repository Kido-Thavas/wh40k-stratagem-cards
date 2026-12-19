// Renders rules-type cards for one or more factions from the Wahapedia export in ../data/source/wahapedia.
// Usage: npm run cards -- adeptus-custodes [other-slug ...] [--height 4096]
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { createServer } from 'vite'
import { chromium } from 'playwright'

const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '..')
const args = process.argv.slice(2)
const hIdx = args.indexOf('--height'), height = hIdx >= 0 ? Number(args.splice(hIdx, 2)[1]) : 4096
const slugs = args.filter((a) => !a.startsWith('--'))
if (!slugs.length) { console.error('Usage: npm run cards -- <faction-slug> [...] [--height 4096]'); process.exit(1) }

// Wahapedia CSVs use "|" and leave real line breaks inside long HTML fields unquoted, so a record is complete
// once it ends with "|" and has the header's column count.
function csv(name) {
  const lines = fs.readFileSync(path.join(root, 'data/source/wahapedia', name + '.csv'), 'utf8').replace(/^\uFEFF/, '').replace(/\r/g, '').split('\n')
  const hdr = lines[0].split('|'), rows = []; let cur = ''
  for (const ln of lines.slice(1)) {
    if (!cur && !ln.trim()) continue
    cur = cur ? cur + '\n' + ln : ln
    if (cur.endsWith('|') && cur.split('|').length - 1 >= hdr.length - 1) { const p = cur.split('|'); rows.push(Object.fromEntries(hdr.map((h, i) => [h, p[i]]))); cur = '' }
  }
  return rows
}
const slugify = (s) => s.toLowerCase().replace(/['’]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '')
const factionsJson = JSON.parse(fs.readFileSync(path.join(root, 'data/factions.json'), 'utf8')).factions
const [F, A, D, DA, E] = ['Factions', 'Abilities', 'Detachments', 'Detachment_abilities', 'Enhancements'].map(csv)

function dataFor(slug) {
  const f = factionsJson.find((x) => x.slug === slug); if (!f) throw new Error('unknown faction slug: ' + slug)
  const norm = (s) => s.replace(/’/g, "'").toLowerCase()
  const wf = F.find((x) => norm(x.name) === norm(f.wahapedia_name || f.name)); if (!wf) throw new Error('no Wahapedia faction for ' + slug)
  const dets = f.detachments.map((fd) => {
    const wd = D.find((d) => d.faction_id === wf.id && slugify(d.name) === fd.slug)
    return { slug: fd.slug, name: wd?.name || fd.name,
      rules: wd ? DA.filter((r) => r.detachment_id === wd.id).map(({ name, legend, description }) => ({ name, legend, description })) : [],
      enhancements: wd ? E.filter((r) => r.detachment_id === wd.id).map(({ name, cost, legend, description }) => ({ name, cost, legend, description })) : [] }
  })
  return { faction: { slug, name: f.name, color: f.color || '#555555' },
    abilities: A.filter((a) => a.faction_id === wf.id).map(({ name, legend, description }) => ({ name, legend, description })), detachments: dets }
}

const server = await createServer({ root: here, logLevel: 'error', server: { port: 0 } })
await server.listen()
const url = server.resolvedUrls.local[0]
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined, args: process.env.CHROMIUM_NO_SANDBOX ? ['--no-sandbox'] : [] })
const scale = height / 1050

for (const slug of slugs) {
  const data = dataFor(slug)
  fs.writeFileSync(path.join(here, 'public/data.json'), JSON.stringify(data))
  const page = await browser.newPage({ viewport: { width: 860, height: 1100 }, deviceScaleFactor: scale })
  page.on('pageerror', (e) => console.error('page error:', e.message))
  await page.goto(url)
  await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 })
  const cards = await page.evaluate(() => window.__cards), warnings = await page.evaluate(() => window.__warnings)
  const outRoot = path.join(root, 'cards', slug)
  // Generated folders are rebuilt each run so old Pillow cards are not left next to the new ones.
  for (const folder of new Set(cards.map((c) => c.folder))) { const d = path.join(outRoot, folder); fs.mkdirSync(d, { recursive: true }); for (const f of fs.readdirSync(d)) if (f.endsWith('.png')) fs.rmSync(path.join(d, f)) }
  const counters = {}, index = []
  for (const c of cards) {
    const nn = String((counters[c.folder] = (counters[c.folder] || 0) + 1)).padStart(2, '0')
    const rel = `${c.folder}/${nn}_${c.file}.png`
    await page.locator(`[data-id="${c.id}"]`).screenshot({ path: path.join(outRoot, rel) })
    index.push({ file: rel, title: c.title })
  }
  fs.writeFileSync(path.join(outRoot, 'index-rules.json'), JSON.stringify(index, null, 1))
  console.log(`${slug}: ${cards.length} cards -> cards/${slug}`)
  for (const w of warnings) console.warn('! ' + w)
  await page.close()
}
await browser.close(); await server.close()
