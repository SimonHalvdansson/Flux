// All artwork is in a 120-unit square. Definitions get a fresh prefix for
// each instance, so a saved SVG has no dependencies on the gallery.
const path = (d, fill, attrs = '') => `<path d="${d}" fill="${fill}" ${attrs}/>`
const line = (d, c, w) => path(d, 'none', `stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"`)
const rect = (x,y,w,h,r,c) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${c}"/>`
const dot = (x,y,r,c) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`
const repeat = (count, fn) => Array.from({length:count}, (_,i) => fn(i)).join('')
const turn = (angle, body) => `<g transform="rotate(${angle} 60 60)">${body}</g>`
const white = '#fff', milk = '#fffbec', ink = '#121623'
const designs = [
  ['Fold', 'Two cuts in a ribbon make a lightning bolt and a lowercase f. A warmer relative of the existing mark.',
    ['#ff9653','#ff4839','#e11c46'], g =>
    path('M40 57 55 31Q58 25 66 25H93L72 46H63L56 57Z',white) +
    path('M29 49H83L62 70H52L35 99 41 70H22Z',g('#fff4e2','#fff')) +
    path('M41 70H52L35 99Z',g('#ff9892','#fff5cf'))],
  ['First light', 'A sun over the mountains and a winding river. The horizon doubles as a price curve.',
    ['#596acc','#ffa785','#ffdc77'], g =>
    dot(69,49,24,'#ffe6a9') + dot(69,49,18,'#fff4ce') +
    path('M0 69 24 43 46 64 74 56 107 45 120 57V120H0Z','#cf667b') +
    path('M0 57 20 65 45 39 75 72 100 59 120 64V120H0Z',g('#68488d','#ec7185')) +
    path('M35 51 45 39 59 54 47 49 44 54 43 49Z','#ffe2c0') +
    path('M0 64Q12 57 44 71T120 59V120H0Z',g('#3c3680','#241c5d')) +
    path('M74 72C39 81 106 78 71 90Q23 107 71 122H29C3 99 67 90 74 86S34 79 74 72','#ffbf87')],
  ['Resonance', 'A luminous sine wave on midnight blue. The colours separate as the current builds.',
    ['#222653','#070c23'], g => repeat(7, i =>
      line(`M18 ${71-i*3} C38 ${71-i*3} 34 ${12+i*6} 51 ${43+i*3} S78 ${110-i*6} 102 ${47+i*3}`,
        g('#5cecff',i<3?'#7881ff':'#b172ff','#ff81d4'), 1.8))],
  ['Interval', 'A four-bar price chart with frosted edges. The amber bar marks the current interval.',
    ['#f8fffa','#ccece2'], g => [38,61,25,49].map((h,i) =>
      rect(22+20*i,88-h,16,h,8,g(...[['#56e1b6','#008275'],['#00baaf','#0a5666'],['#ffcd49','#ff6b38'],['#7adcd3','#157b98']][i]))).join('')],
  ['Rotor', 'A turbine seen from directly below. Three curved vanes turn into a single white pinwheel.',
    ['#4cbbff','#246aff','#202bbf'], g =>
      repeat(3,i=>turn(120*i,path('M60 60Q43 40 73 13C78 33 75 46 60 60Z',g(white,'#b9dfff'))+
        path('M60 60Q68 45 73 13C78 33 75 46 60 60Z','#ffffff88'))) + dot(60,60,8,'#184fdb')+dot(60,60,5,white)],
  ['After hours', 'An apartment block becomes a tiny electricity meter as windows switch on at dusk.',
    ['#191344','#6945a5','#fe825c'], g =>
      dot(76,36,14,'#ffe3a3')+dot(81,31,13,'#372269')+
      dot(29,29,1.5,milk)+dot(52,20,1.2,milk)+dot(99,45,1.2,milk)+
      [[0,72,31],[21,51,24],[43,67,19],[58,56,29],[84,74,17],[100,63,22]].map(([x,y,w],i)=>
        rect(x,y,w,120-y,1,i%2?'#171637':'#302156')+
        repeat(8,k=>rect(x+4+k%2*8,y+6+Math.floor(k/2)*9,4,5,1,(k*7+i)%5<3?'#ffc579':'#665588'))).join('')+
      path('M0 94Q65 103 120 83V120H0Z','#101231')],
  ['Relay', 'A plug with a smile. The loose cord makes the silhouette feel like a little character.',
    ['#fcea66','#ffb620'], g =>
      line('M60 75V86Q60 96 72 96H81',ink,7)+
      line('M43 46V27M77 46V27',ink,9)+path('M30 42H90V55C90 96 30 96 30 55Z',milk)+
      rect(25,40,70,12,6,milk)+dot(47,59,3.5,ink)+dot(73,59,3.5,ink)+line('M54 67Q60 72 66 67',ink,3.5)],
  ['Fjord', 'A Scandinavian landscape in four flat shapes. A sharp slice of light runs down the water.',
    ['#e5faed','#73dcd5'], g =>
      dot(62,46,21,'#ff6543')+path('M0 40 60 64 120 30V120H0Z','#00868a')+
      path('M0 56 36 65 120 45V120H0Z','#034960')+
      path('M0 84H120V120H0Z','#062f4b')+
      path('M34 71H84L57 78H83L35 108 54 86H29L63 75Z','#94ffe3')],
  ['Fluxline', 'A one-stroke monogram. The left edge bends into the stem of an italic F.',
    ['#20211f','#0d100f'], g =>
      path('M23 91 39 39Q42 29 54 29H99L86 48H57L54 58H83L70 76H48L43 91Z','#d5ff52')+
      path('M43 91 48 76H70L54 91Z','#64942c')],
  ['Sun dial', 'The day split into coloured intervals. A single pointer marks the best time to use energy.',
    ['#fff8ed','#f0dfd4'], g => repeat(24,i=>turn(i*15,
      rect(57,17,6,i%3===0?16:10,3,['#f55440','#ff8b32','#ffc348','#0db68f','#008d9e','#345ed4','#9055c1','#db4582'][Math.floor(i/3)])))+
      line('M60 60 77 43M60 60 46 55','#382238',6)+dot(60,60,5,'#382238')],
  ['Switchback', 'Stacked paper contours trace a mountain pass. The two peaks hide an M-shaped market graph.',
    ['#420d60','#931493'], g =>
      repeat(5,i=>line(`M19 ${71+i*7} 42 ${31+i*7} 61 ${50+i*7} 75 ${32+i*7} 101 ${65+i*7}`,
        ['#ffdca5','#ff958a','#f95787','#e63196','#bd34ab'][i],5.1))],
  ['Photovoltaic', 'The familiar grid of a solar panel, tilted toward a bright yellow sun.',
    ['#ffe661','#ff9135'], g => dot(69,42,22,'#fff6c5')+
      '<g transform="matrix(1 0 -.36 .8 25 13)">'+rect(21,50,78,52,3,'#def5ff')+
        repeat(12,i=>rect(24+i%4*18.7,53+Math.floor(i/4)*16,16,13.5,1,g('#36407c','#121c58')))+
        path('M23 99 84 51H98L98 72 62 99Z','#9edfff55')+'</g>'],
  ['Drift', 'Overlapping ribbons of glass suggest an aurora. Their silhouette reads as a lower-case f.',
    ['#12194a','#051134'], g =>
      path('M25 93C52 88 24 17 98 25L87 42C57 36 72 103 25 93',g('#82f4ee','#397afe','#a964fd'))+
      path('M27 73Q26 53 46 53H94Q89 72 70 72Z',g('#bbff9c','#3bf1d7','#24a6ef'),'opacity=".93"')+
      path('M25 93Q47 95 58 73H39Z','#7967f6')],
  ['Day rate', 'A single coral price tag cut into a bolt. The counter is also the hole for the string.',
    ['#ffefe0','#ffd5c8'], g =>
      turn(35,path('M34 43 51 24Q60 16 69 24L86 43V89Q86 96 79 96H41Q34 96 34 89Z',g('#ff6646','#db1645'))+
        dot(60,35,5,'#fff0dc')+path('M61 49 45 71H58L55 87 75 62H62L67 49Z',milk))],
  ['Kinetic', 'A mechanical iris in motion. The open centre leaves room for the background colour.',
    ['#eafff3','#93f5b6'], g => repeat(8,i=>turn(45*i,
      path('M60 18Q74 18 82 24L63 49Q56 46 50 52Z',g('#00776c','#052e33'))))],
  ['Night shift', 'A crescent and an electric spark. The shape stays legible with a single colour.',
    ['#2f3272','#171932'], g =>
      path('M76 25A37 37 0 1 0 95 74A33 33 0 0 1 76 25',g('#fff6bb','#ffbd71'))+
      path('M78 32Q79 48 94 50Q79 52 77 68Q75 52 60 50Q75 48 78 32',white)+
      dot(95,32,2.4,white)+dot(54,42,2,white)],
  ['Conduit', 'Twin pipes join two opposing flows. The lettering takes its cues from transit maps.',
    ['#ff623c','#fc352e'], g => line('M31 86V54Q31 31 54 31H89M31 62H82',milk,11)+
      line('M48 91V54Q48 47 55 47H83M48 79H69',ink,7)],
  ['Waterwheel', 'The sea and a rising sun share a disc, like a small enamel badge for hydropower.',
    ['#1e92bf','#004c78'], g =>
      dot(60,60,40,'#e1f7ed')+dot(60,60,35,'#ffcf5a')+
      path('M23 60Q39 44 61 59T97 59A37 37 0 0 1 23 60','#087f9c')+
      line('M25 60Q39 44 61 59T95 59M31 75Q42 64 60 76T88 76','#e1f7ed',5)],
  ['Pulse', 'A single market peak cut from a violet tile. A mint dot marks the live quote.',
    ['#aa6fff','#5234ef'], g =>
      path('M21 70H39L55 35Q59 26 64 37L78 70H100V81H75Q70 81 68 76L59 54 49 76Q47 81 41 81H21Z',white)+
      dot(92,75.5,12,'#6540ef')+dot(92,75.5,7.5,'#88ffd5')],
  ['Seed', 'A green shoot that becomes a bolt. An organic alternative to the geometric marks.',
    ['#094736','#022b2d'], g =>
      path('M29 83Q11 32 93 22Q96 99 43 92L77 49 51 63 60 43Z',g('#dcff67','#26ed86'))+
      path('M29 83 60 43 51 63 77 49 30 104 42 76Z','#fff9cd')]
]

const $ = id => document.getElementById(id)
const root = document.documentElement
const dialog = document.querySelector('dialog')
let sequence = 0
function artwork(index, size) {
  const [, , sky, paint] = designs[index]
  const prefix = 'i' + sequence++ + '-'
  const defs = []
  function gradient(...colors) {
    const id = prefix + defs.length
    const stops = colors.map((c,i) => `<stop offset="${i/(colors.length-1)}" stop-color="${c}"/>`).join('')
    defs.push(`<linearGradient id="${id}" x1="25%" x2="70%" y1="0%" y2="100%">${stops}</linearGradient>`)
    return `url(#${id})`
  }
  const body = rect(0,0,120,120,0,gradient(...sky)) + paint(gradient)
  return `<svg class="art" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" ${size ? 'width="'+size+'" height="'+size+'"' : ''}><defs>${defs.join('')}</defs>${body}</svg>`
}
const glyph = (d, cls='') => `<svg class="${cls}" width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="${d}"/></svg>`
const heart = glyph('M12 21 3.5 12.4C-2 6.4 6 0 12 6.6 18 0 26 6.4 20.5 12.4Z','heart')
const number = i => String(i+1).padStart(2,'0')
let favorites = new Set()
try { favorites = new Set(JSON.parse(localStorage.getItem('flux.shortlist') || '[]')) } catch {}
let onlySaved = false, current = 0
const cards = designs.map(([name],i) => {
  const card = document.createElement('article')
  card.innerHTML = `<button class="preview" aria-label="Inspect ${name}">${artwork(i)}</button>
    <div class="info"><span>${number(i)}</span><button class="title">${name}</button>
    <button class="like" aria-label="Shortlist ${name}">${heart}</button></div>`
  card.querySelector('.like').onclick = () => toggle(i)
  card.querySelector('.title').onclick = card.firstChild.onclick = () => inspect(i)
  $('grid').append(card)
  return card
})
function refresh() {
  cards.forEach((card,i) => {
    card.hidden = onlySaved && !favorites.has(i)
    card.querySelector('.like').setAttribute('aria-pressed',favorites.has(i))
  })
  $('saved').querySelector('b').textContent = favorites.size
  $('all').setAttribute('aria-pressed',!onlySaved)
  $('saved').setAttribute('aria-pressed',onlySaved)
  $('like').setAttribute('aria-pressed',favorites.has(current))
  $('empty').hidden = !onlySaved || favorites.size > 0
}
function toggle(i) {
  if (favorites.has(i)) favorites.delete(i)
  else favorites.add(i)
  try { localStorage.setItem('flux.shortlist', JSON.stringify([...favorites])) } catch {}
  refresh()
}
function inspect(i) {
  current = i
  const [name,description] = designs[i]
  $('stage').innerHTML = artwork(i)
  $('number').textContent = number(i) + ' / 20'
  $('name').textContent = name
  $('idea').textContent = description
  $('sizes').innerHTML = [64,48,32,20].map(s=>`<span>${artwork(i,s)}${s}</span>`).join('')
  $('download').href = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(artwork(i,1024))
  $('download').download = 'Flux-'+number(i)+'-'+name.replaceAll(' ','-')+'.svg'
  refresh()
  if (!dialog.open) dialog.showModal()
}
function step(delta) {
  for(let n=1; n<=cards.length; n++) {
    const i = (current + delta*n + cards.length) % cards.length
    if(!cards[i].hidden) return inspect(i)
  }
  dismiss()
}
async function dismiss() {
  if (dialog.classList.contains('leaving')) return
  dialog.classList.add('leaving')
  await Promise.allSettled(dialog.getAnimations().map(a=>a.finished))
  dialog.close()
  dialog.classList.remove('leaving')
}
$('all').onclick = () => {onlySaved=false;refresh()}
$('saved').onclick = () => {onlySaved=true;refresh()}
$('size').oninput = e => root.style.setProperty('--size',e.target.value+'px')
document.querySelectorAll('button[data-mask]').forEach(button => {
  button.onclick = () => {
    root.dataset.mask = button.dataset.mask
    for (const b of button.parentElement.children) b.setAttribute('aria-pressed',b===button)
  }
})
function theme(dark) {
  root.classList.toggle('dark',dark)
  $('theme').innerHTML = dark ? glyph('M12 2V4M12 20V22M2 12H4M20 12H22M5 5L6.5 6.5M17.5 17.5L19 19M5 19L6.5 17.5M17.5 6.5L19 5M17 12A5 5 0 1 1 7 12A5 5 0 1 1 17 12') : glyph('M21 14A9.4 9.4 0 0 1 10 3A9.2 9.2 0 1 0 21 14Z')
  $('theme').setAttribute('aria-label','Switch to '+ (dark?'light':'dark') +' background')
}
$('theme').onclick = () => theme(!root.classList.contains('dark'))
$('like').innerHTML = heart
$('like').onclick = () => {
  toggle(current)
  if (onlySaved && cards[current].hidden) step(1)
}
$('prev').innerHTML = glyph('M14 5 7 12 14 19')
$('next').innerHTML = glyph('M10 5 17 12 10 19')
$('prev').onclick = () => step(-1)
$('next').onclick = () => step(1)
$('close').innerHTML = glyph('M6 6 18 18M18 6 6 18')
$('close').onclick = dismiss
dialog.oncancel = e => {e.preventDefault(); dismiss()}
dialog.onclick = e => {if(e.target===dialog) dismiss()}
dialog.onkeydown = e => {
  if(e.key==='ArrowLeft') step(-1)
  if(e.key==='ArrowRight') step(1)
}
theme(false)
refresh()
