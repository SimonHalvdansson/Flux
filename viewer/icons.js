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

// Keep the original positions stable. Shortlists store zero-based indices.
// Each direction below holds four studies, with its references listed separately.
const originals = designs.length
const counter = (d, fill) => path(d, fill, 'fill-rule="evenodd"')
const glint = (x,y,r,c) => `<g transform="translate(${x} ${y}) scale(${r/10})">`+
  path('M0-10Q1-1 10 0Q1 1 0 10Q-1 1-10 0Q-1-1 0-10',c)+'</g>'
const ellipse = (x,y,rx,ry,c) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${c}"/>`
designs.push(
  // Negative space
  ['Fault', 'A split sun. The lightning flash is the part of the orange disc that is missing.',
    ['#ff572d'], () =>
      path('M68 20A41 41 0 0 0 34 92L56 67H31Z',ink)+
      path('M52 100A41 41 0 0 0 86 28L64 53H89Z',ink)],
  ['Notch', 'Take two bites out of a sloping block and a fast, forward-leaning F appears.',
    ['#27204f'], () =>
      path('M23 94 42 26H102L88 44H58L56 52H82L69 69H51L44 94Z','#c1fb6b')+
      path('M17 63 28 26H38L27 63Z','#c1fb6b')],
  ['Meridian', 'A narrow opening separates two peaks. At small sizes the valley becomes a rising price arrow.',
    ['#f8f3db'], () =>
      path('M17 85 51 24H68L34 85ZM46 85 75 33 103 85H84L74 66 64 85Z','#113a35')+
      dot(30,34,8,'#ff5429')],
  ['Breaker', 'A round circuit opens into a square switch. The stem and the gap together suggest a lowercase f.',
    ['#2970ff'], () =>
      path('M24 60A36 36 0 0 1 60 24H93V42H60Q44 42 44 60V94H24Z',white)+
      path('M52 51H94V60Q94 96 58 96H52V78H59Q73 78 74 69H52Z',white)],

  // Letterforms
  ['Folio', 'A heavy book serif with a swept foot and a round ink drop. The thinner crossbar keeps it open.',
    ['#f9efd4'], () =>
      path('M26 51H42V48C42 29 54 18 75 18 90 18 97 25 97 34A10 10 0 0 1 77 34C77 30 79 29 80 27 75 21 64 25 64 42V51H84L81 58H64V82C64 90 68 91 79 91V97H28V91C39 91 42 89 42 82V58H26Z','#452132')],
  ['Zing', 'The cross stroke of a handwritten f shoots out to the right like a gust.',
    ['#134941'], () =>
      path('M26 88C40 101 47 72 52 47 57 20 77 12 95 27L83 44C78 32 72 33 67 51 59 82 49 114 18 99Z','#ffed89')+
      path('M25 54Q64 57 99 46L86 62Q58 72 21 66Z','#ffed89')],
  ['Fuse', 'A stencil F is assembled from three modules. The little square stands in for the active interval.',
    ['#eeefed'], () =>
      path('M33 26H90V43H33ZM33 49H52V94H33Z',ink)+rect(58,49,18,17,1,'#f84019')],
  ['Exchange', 'The lower arm of the F forms the centre of an x. A compact ligature for Flux.',
    ['#960831','#df2139'], () =>
      path('M16 91 28 45Q32 28 50 28H71L66 42H53Q47 42 46 47L44 54H65L71 65 84 51H103L79 76 88 92H70L64 82 54 92H39L59 68H40L34 91Z',milk)],

  // Data and rhythm
  ['Meter', 'Equal intervals with unequal prices. The curve appears only in the gaps between the bars.',
    ['#101b1b'], () => [20,31,44,55,40,24,32,56,69].map((h,i)=>
      rect(20+i*9,94-h,6.2,h,1.4,i===3?'#ffc55b':i===8?'#ddffb0':'#70edc0')).join('')],
  ['Dot matrix', 'A live quote jumps up one row on a small, backlit display.',
    ['#e4ff54'], () => ['0000111','0000011','0010101','0101000','1000000','0000000','1111111'].map((row,y)=>
      repeat(7,x=>dot(27+11*x,27+11*y,row[x]==='1'?4.85:1.32,'#12180b'))).join('')],
  ['Cut vinyl', 'A low evening sun in shrinking bands. The foreground stripe rises like an hourly tariff.',
    ['#471f42'], () =>
      path('M26 45A37 37 0 0 1 94 45Z M24 50H96L97 57H23Z M23 62H97L96 68H24Z','#ffa084')+
      path('M19 85 96 65 94 74 24 92Z M37 94 88 81A37 37 0 0 1 37 94Z','#ffda8b')],
  ['Downstream', 'A stack of tilted fins makes a stepped wave. The colour travels from the sea to the shore.',
    ['#fff8e9'], () => repeat(6,i=>
      path(`M${21+13*i} ${29+[9,2,0,7,17,11][i]}l11 -6v47l-11 6Z`,
        ['#073d55','#00758c','#18aaac','#f4c63e','#ff8147','#f45035'][i]))],

  // Single strokes
  ['Loop', 'One continuous wire makes a coil at the centre and leaves a terminal at each end.',
    ['#1750ee'], () => line('M25 90 49 38C62 10 102 28 88 54L75 79C65 98 36 77 53 61L67 49',white,10)],
  ['Filament', 'An incandescent filament bows between two terminals in a single arch.',
    ['#340e4a','#7e2965'], g =>
      line('M26 84V58C26 13 94 13 94 58V84',g('#fdeab9','#ff7858'),10)+
      line('M42 86 66 59C82 40 38 40 54 59L78 86','#fff69c',6.5)],
  ['Tideway', 'The bends in a passing wave also trace the sides of a letter F.',
    ['#ffdfb3'], () => line('M23 93C46 93 26 27 58 27H94Q104 27 98 37L90 49Q87 54 82 54H55C38 54 38 76 53 76H80','#8e2439',10)],
  ['Harmonic', 'One smooth current enters from the left and leaves at exactly the same height on the right.',
    ['#0c393b'], () =>
      line('M20 60H29C43 60 37 28 50 28S57 92 70 92 77 60 91 60H100','#3ff4ba',10)+
      dot(100,60,10,'#0c393b')+dot(100,60,6,'#ffdf51')],

  // Power and signals
  ['Off-peak', 'The needle points to the green end of a cut-down electricity meter.',
    ['#16241e'], () =>
      path('M18 70A42 42 0 0 1 43 32L49 46A26 26 0 0 0 34 70Z','#8eff88')+
      path('M48 30A42 42 0 0 1 77 32L71 46A26 26 0 0 0 52 45Z','#f5de68')+
      path('M82 34A42 42 0 0 1 102 70H86A26 26 0 0 0 74 48Z','#fa7351')+
      path('M37 48 65 66A8 8 0 1 1 54 77Z',milk)+dot(60,71,3,'#16241e')+
      rect(38,85,44,5,2.5,milk)],
  ['Snap', 'A familiar switch, tilted into the on position. A tiny sun catches the thumb.',
    ['#bfefd6'], () =>
      turn(-37,rect(18,36,84,48,24,'#123a35')+dot(77,60,19,'#fffddd')+
        line('M77 52V68M69 60H85M71 54 83 66M71 66 83 54','#f67826',3.3)+rect(32,57,15,6,3,'#74d9ac'))],
  ['Socket', 'The face of a wall socket is cut straight through the tail of a bolt.',
    ['#ffe238'], () =>
      counter('M35 26H96L75 51H98L45 102 53 72H35Q21 72 21 58V40Q21 26 35 26ZM35 40V57H43V40ZM55 40V57H63V40Z','#161619')],
  ['Substation', 'The spare geometry of a pylon, drawn with just three crossarms and two sloping legs.',
    ['#125fdf','#0637b5'], () =>
      path('M56 24H64L80 94H70L60 46 50 94H40Z',milk)+
      path('M34 36H86L78 45H42ZM25 54H95L87 63H33ZM21 72H99L91 81H29Z',milk)+
      dot(60,22,6,'#ffbd40')],

  // Miniature landscapes
  ['Last ferry', 'The beam from the lighthouse crosses a midnight channel. A single orange stripe picks out the tower.',
    ['#172555','#1a5384'], () =>
      path('M52 45 0 33V66Z M57 45 120 13V58Z','#ffcf6d')+
      dot(80,28,2,milk)+dot(27,24,1.8,milk)+dot(97,62,1.8,milk)+
      path('M0 75Q28 61 60 75T120 69V120H0Z','#28769b')+
      path('M41 82 48 45H61L68 82Z',milk)+
      path('M45 59H64L66 69H43Z M40 38 54 26 69 38Z','#ff633b')+
      rect(43,38,23,12,1,'#141b38')+rect(48,39,13,9,1,'#fff5b4')+
      path('M0 99Q48 61 81 86L120 78V120H0Z','#091e41')+
      path('M26 98 68 91 62 97 86 96 47 105 51 99Z','#52d6e3')],
  ['Spillway', 'Three bands of white water fall into a pool. The warm circle above them is the last sun over the dam.',
    ['#f9edc9'], () =>
      dot(66,43,25,'#ff6d43')+
      path('M0 44 33 33 53 56 73 55 118 26 120 29V120H0Z','#07645e')+
      path('M0 58 18 45 48 65 114 44 120 48V120H0Z','#003842')+
      path('M0 91Q24 80 79 82L120 88V120H0Z','#32bec2')+
      repeat(3,i=>path(`M${37+i*18} 55h12q-1 16-8 30h-13q9-12 9-30Z`,milk))+
      rect(26,50,69,6,2,milk)+ellipse(50,84,29,5,milk)+rect(52,94,34,4,2,milk)],
  ['High pasture', 'A cut-paper Alpine peak and a stripe of yellow morning light, tucked into a postage stamp.',
    ['#155343'], () =>
      rect(25,20,70,80,4,'#e7edb4')+
      repeat(7,i=>dot(30+i*10,20,2.5,'#155343')+dot(30+i*10,100,2.5,'#155343'))+
      repeat(8,i=>dot(25,25+i*10,2.5,'#155343')+dot(95,25+i*10,2.5,'#155343'))+
      rect(32,28,56,64,1,'#ffcd50')+dot(73,44,9,milk)+
      path('M32 68 53 39 75 69 88 58V92H32Z','#155343')+
      path('M41 56 53 39 68 60 57 55 52 61 50 52Z',milk)+
      path('M32 67 88 82V92H32Z','#87b976')+
      path('M32 85 88 72V92H32Z','#266956')],
  ['Sea breeze', 'A lone white turbine on the headland. The three blades leave room for a low coral sun.',
    ['#94dbea','#fff4c6'], () =>
      dot(81,64,20,'#ff6746')+
      path('M0 67Q45 78 120 65V120H0Z','#358daa')+
      path('M45 85 48 42H51L55 85Z','#14516c')+
      repeat(3,i=>`<g transform="rotate(${i*120+19} 50 44)">`+
        path('M50 44Q40 34 52 11Q58 30 50 44Z',white)+'</g>')+
      dot(50,44,4,'#14516c')+
      path('M0 73Q60 68 120 106V120H0Z','#0a6b65')+
      path('M0 104Q44 77 120 80V120H0Z','#103c4d')+
      path('M67 75H98L82 78Z','#ffd577')],

  // Radial marks
  ['Clover', 'Four heart-shaped leaves meet around a square opening, like blades viewed from below.',
    ['#daf532'], () =>
      repeat(4,i=>turn(i*90,path('M60 51 43 35C31 23 50 9 60 23C70 9 89 23 77 35Z','#143e22')))],
  ['Sparks', 'One missing ray turns a regular many-pointed star into the last reading on a dial.',
    ['#241628'], () =>
      repeat(16,i=>turn(i*22.5, i===2?dot(60,24,6.7,'#ffdd76'):
        rect(56.6,i%2?26:17,6.8,i%2?21:30,3.4,i<2?'#ffb78d':'#ff704b')))],
  ['Iris', 'A pair of offset petals repeats six times to make a flower with a bright, glassy centre.',
    ['#270071','#5d1abb'], g =>
      repeat(6,i=>turn(i*60,path('M60 54Q43 34 56 16Q83 27 60 54',g('#c6caff','#857cff'))+
        path('M69 45Q71 26 86 25Q87 42 69 45','#ff9dce')))+
      dot(60,60,6,'#fff6b0')],
  ['Dyno', 'Six interlocking wedges accelerate around a small orange axle.',
    ['#f5f3ef'], () =>
      repeat(6,i=>turn(60*i,path('M44 22 63 21 69 43 56 44Z','#242329')))+
      dot(60,60,10,'#ff582b')],

  // Colour and depth
  ['Chromia', 'A polished steel ribbon folds over a deep blue edge. The reflected white stripe follows the bend.',
    ['#0c1539','#070b20'], g =>
      path('M34 96 59 35H100L94 52H72L68 62H85L77 78H58L51 96Z',g('#3294f7','#002190','#186bf1'))+
      path('M94 25 100 35 94 52 87 42Z M79 52 85 62 77 78 71 68Z M42 86 51 96 58 78 49 68Z','#1634a0')+
      path('M21 86 46 25H94L87 42H60L56 52H79L71 68H49L42 86Z',g('#74bcff','#efffff','#b19dff','#3e5dca','#dbfffe'))+
      path('M21 86 42 86 51 96H34Z M49 68H71L77 78H58Z M60 42H87L94 52H56Z',g('#769ede','#1a43b3'))+
      path('M47 25H94L93 27H47L25 80Z',white)+glint(89,28,10,white)],
  ['Helix', 'Three translucent blades curve into a shell. Warm and cool light meet along the inside edge.',
    ['#171637','#06061b'], g =>
      [g('#fff08d','#ff965a','#f2347c'),g('#ff8ee7','#8d4be7','#481cc0'),g('#6bffff','#1ec7ff','#1966ff')].map((c,i)=>turn(i*120,
        path('M58 60C29 63 9 37 44 22Q81 8 97 41Q66 32 58 60Z',c)+
        path('M58 60C37 49 59 16 97 41Q73 38 58 60','#ffffff42'))).join('')+
      dot(60,60,6,milk)],
  ['Bubble', 'An electric blue current is suspended inside a crystal bead.',
    ['#edfff6','#cae4ff','#b19ffd'], g =>
      ellipse(60,93,31,6,'#573bbe38')+dot(60,58,41,g('#ffffff','#648ff7','#3e36bf','#ab8bfc'))+
      dot(60,59,37,g('#1b51e5','#36bdff','#7d5eff','#ecd5ff'))+
      path('M26 57Q36 31 58 52T95 49Q77 84 58 66T26 57Z',white)+
      ellipse(56,34,23,9,g('#ffffffeb','#ffffff00'))+glint(82,34,8,white)+
      path('M31 76Q45 98 76 90Q47 104 31 76Z','#effcffcc')],
  ['Refraction', 'The light passing through a triangular prism splits into three narrow ribbons.',
    ['#17292d','#080d21'], g =>
      path('M60 18 103 91H17Z',g('#fffaff','#92ecfa','#788efe','#d7a7fe'))+
      path('M60 18 72 73 17 91Z',g('#2c91ad','#202c90','#6344bb'))+
      path('M60 18 103 91 72 73Z',g('#fffdfb','#f8bcca','#895ff7'))+
      line('M12 61H49L75 56','#ecffff',4)+
      ['#ff647f','#ffd457','#71ffe1'].map((c,i)=>path(`M68 56 104 ${38+i*13}v9L68 59Z`,c)).join('')+
      glint(68,57,10,white)],

  // Soft geometry
  ['Balance', 'Two rounded weights lean against each other. Their meeting edge looks like a small price step.',
    ['#fff2dc'], () =>
      path('M23 69V41Q23 25 39 25H55V49Q55 64 40 65Z','#ed4d31')+
      path('M97 51V79Q97 95 81 95H65V71Q65 56 80 55Z','#093c3c')+
      dot(80,36,12,'#ffb506')+dot(40,84,12,'#19bfa7')],
  ['Kite', 'A soft diamond opens into two rounded wings on either side of a falling spark.',
    ['#442780'], () =>
      path('M58 22C84 22 68 48 46 63S14 60 24 44Q36 22 58 22Z','#ae96ff')+
      path('M91 37Q110 58 85 77C61 95 50 71 65 53Q80 32 91 37Z','#ff93c7')+
      path('M48 71C66 75 62 96 47 96 30 96 25 85 30 76Q34 68 48 71Z','#ffdb67')],
  ['Joule', 'Four soft cells fill from the bottom up. The last cell is still gaining charge.',
    ['#132b2b'], () =>
      rect(25,63,32,32,12,'#bfff4e')+rect(63,63,32,32,12,'#48e6a1')+
      rect(25,25,32,32,12,'#38bdbc')+dot(79,41,12,'#faffdf')+
      path('M60 53 67 60 60 67 53 60Z','#132b2b')],
  ['Swoop', 'A round seed crosses the lip of a wave that curls back into the valley.',
    ['#f3acdb'], () =>
      dot(39,39,15,'#ff4421')+
      path('M18 64C23 55 37 67 54 51S77 18 94 30C110 43 91 68 75 81 51 101 25 90 18 72Z','#402849')+
      path('M31 81Q76 86 98 53C107 77 65 118 31 81Z','#ff5423')],

  // Characters
  ['Pip', 'A little house sparrow sits on the wire. Its bright tail has the outline of a spark.',
    ['#ffda5f'], () =>
      line('M19 81Q60 94 101 81','#272536',4)+
      line('M54 73 51 85M68 73 65 85','#272536',4)+
      path('M67 36 96 45 69 51Z','#fd5934')+
      path('M41 50C45 14 83 20 81 46L77 62Q72 86 50 78L27 69Z','#222139')+
      path('M41 50 15 42 26 57 17 61 48 74Z','#fc5828')+
      path('M75 56C59 54 49 65 50 78Q75 89 79 54Z',milk)+
      path('M35 55Q44 76 65 51Q57 44 35 55Z','#6658b2')+
      dot(68,40,4.7,milk)+dot(69,40,2,ink)],
  ['Nimbus', 'A drowsy raincloud with a yellow lightning tail. Two small arcs are enough for a face.',
    ['#3769f3','#7da6ff'], () =>
      path('M57 57H82L67 76H78L47 103 53 84H40Z','#ffe44b')+
      path('M34 72A16 16 0 0 1 33 40C37 13 77 11 82 39Q102 40 102 56Q102 72 84 72Z',milk)+
      line('M37 52Q42 60 48 52M70 52Q76 60 81 52','#202952',4.2)+
      ellipse(59,62,4,3.4,'#202952')+ellipse(33,63,6,3,'#ffaf9f')+ellipse(86,63,6,3,'#ffaf9f')],
  ['Fennec', 'A fox with tall listening ears. Two bright cheeks flash like the low and high points on a chart.',
    ['#173735'], () =>
      path('M22 24Q21 14 32 22L52 38Q60 36 68 38L88 22Q99 14 98 24L91 69 60 98 29 69Z','#f9902e')+
      path('M28 29 46 43 34 52Z M92 29 74 43 86 52Z','#d44722')+
      path('M22 63Q33 50 45 57Q55 62 60 74Q67 60 76 57Q89 51 98 63L60 98Z',milk)+
      path('M51 75H69Q68 87 60 87T51 75Z',ink)+
      dot(43,64,4,ink)+dot(77,64,4,ink)],
  ['Watt', 'A polished spark in a hurry. Its two eyes look ahead to the next price change.',
    ['#e84930','#fe8145'], g =>
      path('M40 94 47 73H30Q22 72 27 63L57 23Q60 19 66 19H84Q92 19 87 27L70 47H91Q99 47 93 56L49 100Q36 108 40 94Z',
        g('#ffffff','#fff1a4','#ffcb44'))+
      ellipse(51,58,5,9,'#401729')+ellipse(68,58,5,9,'#401729')+
      dot(53,55,1.8,white)+dot(70,55,1.8,white)+glint(35,37,8,milk)+glint(86,77,7,milk)]
)

// Public YC directory entries. Images are requested only in the reference view.
const directions = [
  {
    key: "cuts", title: "Negative space",
    note: "A bolt can fit inside a disc, a block or a letter. The gap has to hold its shape even when the whole icon is only 20 pixels wide.",
    sources: [
      ["Terranox AI", "terranox-ai", "5f32ec888cb2d0eee4fa5e89a1e14a8af2c2f61f.png"],
      ["Enode", "enode", "33a09f2968d286df3329cfea5f712f8f08f22dae.png"],
      ["Plume", "plume", "848a0a716b3d688b2054184d78580f9988c075be.png"],
      ["a0.dev", "a0-dev", "eed1f4cfbc94ee7934ad288bea413225964237fe.png"],
      ["Marker", "marker", "93931f5e81e962ad8d0a22dae5ec988c5226fb07.png"],
      ["Vetnio", "vetnio", "a5005981ef0d73a35ad3b8810eead978401e6e5e.png"],
      ["Two Dots", "two-dots", "06c738449ceac7bc3068c3a0510a285b6078503d.png"],
      ["Yotta", "yotta", "7f0e63b701c1b644240ae4f4412abf09d9554a71.png"],
    ]
  },
  {
    key: "type", title: "Letterforms",
    note: "The crossbar carries most of the personality of an F. Try reading it as a serif, a brush stroke, a stencil and a ligature.",
    sources: [
      ["Prometheus", "prometheus", "a1439ba0d08371919c2c6e45e334b24fd8d43892.png"],
      ["Nuvola", "nuvola", "a69a38d3f5dd1a9919eee8cbd6aa2fcb4dc31a4c.png"],
      ["Webflow", "webflow", "c2275979b46d95062b78be0329b056f2290e3143.png"],
      ["Plover Labs", "plover-labs", "74cd872d92ad3c57edd1900866eaac06f0b31419.png"],
      ["Hilstart", "hilstart", "51bcabfa16bc955e9ce96986bcffa07d33aea4b7.png"],
      ["hardware intelligence", "hardware-intelligence", "3c2193e7412febe2e812491e1a73617bb09eb897.png"],
      ["Den", "den", "b76569fbe505e2260c81baabe36a7512daf19506.png"],
      ["Whatnot", "whatnot", "448fec72747426b9340a6c62d2889b4cc976d888.png"],
    ]
  },
  {
    key: "units", title: "Data and rhythm",
    note: "Countable units give these marks their rhythm. Stripes, steps and dots echo the intervals in a day of electricity prices.",
    sources: [
      ["Oklo", "oklo", "7296c0e632938afdac098d754da89730bfc674b7.png"],
      ["Radius", "radiusbrowser", "d11338a776cf1f1ae3c4d2b3992f4c81149ee901.png"],
      ["Interfere", "interfere", "c788f853f55de9b0ed57c42d5dd9b8c7388fc49f.png"],
      ["Aesthetic", "aesthetic", "af963059fbdc3975392ff966a4a4103c25893ce8.png"],
      ["Cloudfield", "cloudfield", "691965070a90e3af1d70b98225e18e4fe8f0abb4.png"],
      ["Caveman", "caveman", "255bbf73f87bb02fde740dd7da4814d8d2b5f4e1.png"],
      ["Hue", "hue", "1c5e6f96d14890d7f03f32c22ceed76e4fc923f2.png"],
      ["Trace", "trace-so", "4c08d892e148caaaf2ce4e85ef39beddd97353a8.png"],
    ]
  },
  {
    key: "path", title: "Single strokes",
    note: "The eye follows one line through a bend. A loop suggests circulation. A kink or change of direction suggests a sudden change in price.",
    sources: [
      ["Invertix", "invertix", "c2332aa776f979c1ef83d3026fd24932b6576eea.png"],
      ["Reach", "reach", "2996d2661354e506266f6122ea522379aa429590.png"],
      ["Voltic", "voltic", "10ff722eceb550e5d2356209069344867f3e3b39.png"],
      ["Algolia", "algolia", "3957efb32806e40351fb432ce3c38ae6d22865b3.png"],
      ["Egoist Machines", "egoist-machines", "cfd986a9205506ed6e96b2903d048ce2aa98626d.png"],
      ["OpenWork", "openwork", "79f117b2c0a8e5660f929ae9a8070ce8dd61d0ff.png"],
      ["OrgOrg", "orgorg", "3fb29e15efef66c7b44bb861d2b14c2d4cc13ca4.png"],
      ["Alinea", "alinea", "309f21a43676330a7d4946870c8eaef1865fe8b0.png"],
    ]
  },
  {
    key: "signal", title: "Power and signals",
    note: "Recognisable hardware makes the subject clear before the name appears. A dial, a socket and a switch each have a different silhouette.",
    sources: [
      ["Talos", "talos-us", "adf2f2d3e67de554b1df8a77cdc1d6dd943928ec.png"],
      ["HeyCharge", "heycharge", "febcfa2ac5368d848d9d33996b7ca8c6c4a7cfd1.png"],
      ["Helion Energy", "helion-energy", "b5119e7d1a685052ca06d144fde031fb2c13baf4.png"],
      ["BuyPower", "buypower", "eac7b923ec7d52d878292676beccb378a716a3fe.png"],
      ["Aerones", "aerones", "1241b6cc5bfd1f7f45f48f472f34dd754b9383e2.png"],
      ["Airthium", "airthium", "47e0ce3ee1f7f3701c2f7f883ff961f703c2fc5e.png"],
      ["GBatteries", "gbatteries", "79847364e215c69a3ff37ac2ae702dfa827a647b.png"],
      ["Amplitude", "amplitude", "fa98c8a53255b3fd2e9d4a65dbb47eec293729f1.png"],
    ]
  },
  {
    key: "scenes", title: "Miniature landscapes",
    note: "A small horizon can carry a whole view. These four take a landmark from a Flux scene and give it a distinctive patch of light.",
    sources: [
      ["Maingen", "maingen", "2eb59fa1eb6f59fafb938607c641276931a20aef.png"],
      ["Bright", "bright", "4f860d42183017f025fa2a44238b098217f8b456.png"],
      ["Nira Energy", "nira-energy", "e59de748140c2abe4901df495b402acb929dfbf0.png"],
      ["Birch Biosciences", "birch-biosciences", "6d5ede074951640a2e67e11927c78affb1e31b81.png"],
      ["Seabound", "seabound", "d1528dd1b7f462a6ecd64d04d3bd29abcce12563.png"],
      ["Glow Energy", "glow-energy", "80599cf5bcd63aeaa1e1a40441b37a2b1c3b4839.png"],
      ["Wakeshift", "wakeshift", "2a5226c21889607f955fa818e06531d04bc44b82.png"],
      ["Raven", "ravenphone", "754de4c0d947ee0ffec143a04381c7d7cdcc0667.png"],
    ]
  },
  {
    key: "radial", title: "Radial marks",
    note: "Repeating a simple shape around a centre suggests a flower, a rotor or a sun. The opening at the centre controls how heavy the mark feels.",
    sources: [
      ["Evardi", "evardi", "a85f77006a403a25551aac949ce21876d2c6b48f.png"],
      ["Liquid Energy", "liquid-energy", "0cd0771f97af67208bd0d5a30aaee3a43988fec3.png"],
      ["Micora", "micora", "a0a97fca2be3106359f418115639c47c692f9199.png"],
      ["Maritime Fusion", "maritime-fusion", "2af0192d25e843e5333e635fa35115413fbca155.png"],
      ["Advano", "advano", "4c9f0cc21efb3dce2d12550da90985af17c152cc.png"],
      ["Pachama", "pachama", "2e55b15f7dfd0751a774fd43cb72476048b30df9.png"],
      ["RouterPlus", "routerplus", "6bb3c1b091b775faf5b88bf2fdc28cd10b50bb08.png"],
      ["Ziina", "ziina", "01b2f0671dab79d7886540ec7fe445dda414f192.png"],
    ]
  },
  {
    key: "light", title: "Colour and depth",
    note: "A highlight can turn a flat shape into a solid. These studies try translucent overlaps, polished metal, glass and reflected colour.",
    sources: [
      ["Ferveret", "ferveret-inc", "5df9957e26e62bd0ce5370986cca3a22a7822646.png"],
      ["Carbic", "carbic", "21c3986cf5375618111e8e0dd2fe8e1f0a784f09.png"],
      ["Voyager", "voyager", "4c6a49b867492868c7c12a9622e59839c26e0b5a.png"],
      ["Mirrors", "mirrors", "e98a564b21ba044528e16126406d35b7464044b7.png"],
      ["Jcode", "jcode", "0d863d3cf6091c132bb3f8d22d57b3597bc971de.png"],
      ["Versine", "versine", "586c3fb683e34649e1401cfc1d48117092317176.png"],
      ["Rainbow", "rainbow", "28f27645fc5edf8589ed512ab974bba4e165bad1.png"],
      ["Atlas", "atlas-3", "d1d6e97a0d48cc1bfded5bad063e126e190952e7.png"],
    ]
  },
  {
    key: "soft", title: "Soft geometry",
    note: "A rounded edge makes even an angular chart feel softer. A gap or overlap shows which way the shapes are moving.",
    sources: [
      ["Squid", "squid", "93fe1704e4703d232c51eb59b83175a7dcf288f7.png"],
      ["MaverickX", "maverickx", "863f997124ddcf68b9b2129609f950b6485be63f.png"],
      ["Stewdio", "stewdio", "76c1ddcd6e0758f1c6b54dc35abad2f336a3c4a2.png"],
      ["Letter", "letter-dev", "985a805d4eb99117d692168d6f76176f317eafbd.png"],
      ["Unisson", "unisson", "dd03bcedbbd9356a9f36c34083e541508201f3c6.png"],
      ["Pally", "pally", "849f2561c7a883d8d5d6523f27f8404ee02820ed.png"],
      ["Pinch", "pinch", "c2b1286659e2efa47062a920134725070dce12f1.png"],
      ["Instacart", "instacart", "9750fca21baaee75e035f1baaf58df8e2f5dcc67.png"],
    ]
  },
  {
    key: "faces", title: "Characters",
    note: "Two eyes or a beak can give a silhouette a character. A single small gesture still has to read at launcher size.",
    sources: [
      ["Nectar", "nectar", "7411f4ecb5153ac85174724f663e8e21142f624a.png"],
      ["Wren", "wren", "1fc2ae0450bfff6d78cec8f427ebdd55a1dbbbac.png"],
      ["Spacesheep", "spacesheep", "2cb23e26aad8ff71438bd185c90588109bbf3d5f.png"],
      ["Reason", "reason", "80ac9348b9d9b90ddf5f16dfc542f3dd101c2985.png"],
      ["Vespper", "vespper", "8071a4dd821b17c48fe53b21be58c8dd37534c31.png"],
      ["Bree", "bree", "e2b8508bb1fae945934f1e926c40a84cd261322b.png"],
      ["Mochi", "mochi", "5a4ff579d9f8641bf83c3972b8109496f901b4ac.png"],
      ["Wondering", "wondering", "188e05122015c2a6e85c91c5145eeef637482a9b.png"],
    ]
  },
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
    if (colors.length === 1) return colors[0]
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
// A URL can focus one direction, e.g. #sources/scenes or #new/scenes.
// Designs themselves stay local. External images are only created on request.
const directionOf = index => directions[Math.floor((index - originals) / 4)]
const tabs = new Map(Array.from(document.querySelectorAll('.filters button'),
  button => [button.id.slice('filter-'.length), button]))
let page, direction, current = 0
let favorites = new Set()
try {
  const saved = JSON.parse(localStorage.getItem('flux.shortlist') || '[]')
  favorites = new Set(saved.filter(i => Number.isInteger(i) && designs[i]))
} catch {}

function card(index) {
  const [name] = designs[index]
  const entry = document.createElement('article')
  entry.innerHTML = `<button class="preview" aria-label="Inspect ${name}">${artwork(index)}</button>
    <div class="info"><span>${number(index)}</span><button class="title">${name}</button>
    <button class="like" aria-label="Shortlist ${name}">${heart}</button></div>`
  entry.querySelector('.like').onclick = () => toggle(index)
  entry.querySelector('.title').onclick = entry.querySelector('.preview').onclick = () => inspect(index)
  return entry
}
const cards = designs.map((_,i)=>card(i))
const references = new Map()
function logos(group) {
  if (references.has(group)) return references.get(group)
  const list = document.createElement('div')
  list.className = 'logos'
  for (const [name,slug,file] of group.sources) {
    const link = document.createElement('a')
    link.href = 'https://www.ycombinator.com/companies/' + slug
    link.target = '_blank'
    link.rel = 'noopener noreferrer'
    link.title = name + ' on Y Combinator'
    const box = document.createElement('span')
    const img = new Image()
    img.loading = 'lazy'
    img.referrerPolicy = 'no-referrer'
    img.alt = ''
    img.onerror = () => {
      box.classList.add('offline')
      box.textContent = name.slice(0,1)
      box.setAttribute('aria-hidden','true')
    }
    img.src = 'https://bookface-images.s3.amazonaws.com/small_logos/' + file
    box.append(img)
    link.append(box, name)
    list.append(link)
  }
  references.set(group,list)
  return list
}

const nextArrow = glyph('M5 12H19M13 6 19 12 13 18')
function sectionHeading(group) {
  const sources = page==='sources'
  const heading = document.createElement('div')
  heading.className = 'heading'
  heading.innerHTML = `<h2>${group.title}</h2>
    <a href="#${sources ? 'new' : 'sources'}/${group.key}">${sources ? '4 designs' : '8 references'}${nextArrow}</a>`
  return heading
}
function render() {
  const [tab,filter] = location.hash.slice(1).split('/')
  page = tabs.has(tab) ? tab : 'all'
  const grouped = page==='new' || page==='sources'
  direction = grouped ? directions.find(group=>group.key===filter) : null
  root.dataset.page = page
  tabs.forEach((button,key)=>button.setAttribute('aria-pressed',key===page))
  $('direction').value = direction?.key || ''
  $('picker').hidden = !grouped
  $('previewTools').hidden = page==='sources'
  $('credits').hidden = page!=='sources'
  $('grid').replaceChildren()
  if (grouped) {
    directions.forEach((group,n) => {
      if (direction && direction!==group) return
      const section = document.createElement('section')
      section.className = 'collection'
      section.append(sectionHeading(group))
      if (page==='sources') {
        const note = document.createElement('p')
        note.textContent = group.note
        section.append(note, logos(group))
      } else {
        const start = originals + n*4
        const list = document.createElement('div')
        list.className = 'quartet'
        list.append(...cards.slice(start,start+4))
        section.append(list)
      }
      $('grid').append(section)
    })
  } else {
    $('grid').append(...cards)
  }
  refresh()
}
function refresh() {
  cards.forEach((card,i) => {
    card.hidden = page==='saved' && !favorites.has(i)
    card.querySelector('.like').setAttribute('aria-pressed',favorites.has(i))
  })
  tabs.get('saved').querySelector('b').textContent = favorites.size
  $('like').setAttribute('aria-pressed',favorites.has(current))
  $('empty').hidden = page!=='saved' || favorites.size > 0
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
  const group = directionOf(i)
  $('stage').innerHTML = artwork(i)
  $('number').textContent = number(i) + ' / ' + designs.length
  $('name').textContent = name
  $('idea').textContent = description
  $('inspiration').hidden = !group
  if (group) {
    $('inspiration').href = '#sources/' + group.key
    $('inspiration').innerHTML = 'See 8 references' + nextArrow
    $('inspiration').setAttribute('aria-label', 'See references for ' + group.title)
  }
  $('sizes').innerHTML = [64,48,32,20].map(s=>`<span>${artwork(i,s)}${s}</span>`).join('')
  $('download').href = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(artwork(i,1024))
  $('download').download = 'Flux-'+number(i)+'-'+name.replaceAll(' ','-')+'.svg'
  refresh()
  if (!dialog.open) dialog.showModal()
}
function step(delta) {
  for(let n=1; n<=cards.length; n++) {
    const i = (current + delta*n + cards.length) % cards.length
    if(cards[i].isConnected && !cards[i].hidden) return inspect(i)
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

for (const group of directions) $('direction').add(new Option(group.title,group.key))
tabs.get('all').querySelector('b').textContent = designs.length
tabs.get('new').querySelector('b').textContent = designs.length - originals
tabs.get('sources').querySelector('b').textContent = directions.reduce((count,g)=>count+g.sources.length,0)
tabs.forEach((button,key)=>button.onclick = () => { location.hash=key })
$('direction').onchange = e => { location.hash = page + (e.target.value ? '/'+e.target.value : '') }
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)')
window.addEventListener('hashchange', async () => {
  if (dialog.open) await dismiss()
  function update() {
    render()
    window.scrollTo({top:0,behavior:'instant'})
  }
  if (document.startViewTransition && !reducedMotion.matches) document.startViewTransition(update)
  else update()
})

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
  if (page==='saved' && cards[current].hidden) step(1)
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
render()
