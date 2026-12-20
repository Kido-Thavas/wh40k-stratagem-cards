import { nextTick, onMounted } from 'vue'
// Grows the text as large as the card allows (readable in Tabletop Simulator), shrinks it when needed,
// and reports { overflow: true } when even the smallest size does not fit.
export function useFit(fitRef, innerRef, emit, { min = 0.82, max = 1.35 } = {}) {
  onMounted(async () => {
    await document.fonts.ready; await nextTick()
    const f = fitRef.value, i = innerRef.value
    const cs = getComputedStyle(f), room = () => f.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom)
    const fits = (s) => { i.style.setProperty('--s', s); return i.scrollHeight <= room() }
    let lo = min, hi = max, overflow = false
    if (!fits(min)) overflow = true
    else { for (let k = 0; k < 14; k++) { const m = (lo + hi) / 2; if (fits(m)) lo = m; else hi = m } i.style.setProperty('--s', lo) }
    emit('fit', { overflow })
  })
}
